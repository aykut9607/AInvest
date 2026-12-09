using System.Buffers.Binary;
using System.Linq.Expressions;
using System.Text.Json;
using FinancialIQ.Api.Application.Concrete;
using FinancialIQ.Api.Domain.Dtos;
using FinancialIQ.Api.Domain.Entities;
using FinancialIQ.Api.Domain.Events;
using FinancialIQ.Api.Infrastructure.Abstract;
using FinancialIQ.Api.Infrastructure.Messaging;
using Microsoft.Extensions.Logging.Abstractions;
using Microsoft.Extensions.Options;

namespace FinancialIQ.Tests;

// In-memory stand-in for the Faz 4 data access. It keeps the same rules as EfIqEventDal (a processed event id is never
// applied twice, every save gets a new row version, the saga decision is AiSaga.Decide), so the application code
// around it can be tested without SQL Server. The SQL itself is covered by KafkaIdempotencyIntegrationTests.
internal sealed class FakeIqEventDal : IIqEventDal
{
    public Dictionary<string, FinancialIqResult> Results { get; } = new();
    public List<FinancialIqResult> History { get; } = new();
    public HashSet<Guid> Processed { get; } = new();
    public List<OutboxMessage> Outbox { get; } = new();
    public Dictionary<string, IqAiStatus> AiStates { get; } = new();

    private long _rowVersion = 1000;

    public Task<FinancialIqResult?> SaveWithEventsAsync(
        FinancialIqResult entity, ProcessedEvent? processedEvent, Func<FinancialIqResult, OutboxMessage> buildEvent)
    {
        if (processedEvent != null && !Processed.Add(processedEvent.EventId))
            return Task.FromResult<FinancialIqResult?>(null);

        // like usp_SaveIqResult: one latest row per user (new row version on every write) + a history row
        var saved = new FinancialIqResult
        {
            Id = Results.TryGetValue(entity.UserId, out var existing) ? existing.Id : Guid.NewGuid(),
            UserId = entity.UserId,
            Score = entity.Score,
            Segment = entity.Segment,
            FactorBreakdown = entity.FactorBreakdown,
            ScoringVersion = entity.ScoringVersion,
            UpdatedAt = DateTime.UtcNow,
            RowVersion = NextRowVersion()
        };
        Results[entity.UserId] = saved;
        History.Add(saved);

        var message = buildEvent(saved);
        Outbox.Add(message);
        AiStates[saved.UserId] = new IqAiStatus
        {
            UserId = saved.UserId,
            ResultVersion = ResultVersion.FromRowVersion(saved.RowVersion),
            AiStatus = AiStatuses.PendingAi,
            IqEventId = message.EventId
        };
        return Task.FromResult<FinancialIqResult?>(saved);
    }

    public Task<SagaOutcome> ApplyAiInsightAsync(ProcessedEvent processedEvent, AiInsight insight, Func<OutboxMessage>? buildInvalidatedEvent)
    {
        if (!Processed.Add(processedEvent.EventId))
            return Task.FromResult(SagaOutcome.Duplicate);

        long? current = Results.TryGetValue(insight.UserId, out var result) ? ResultVersion.FromRowVersion(result.RowVersion) : null;
        var state = AiStates.GetValueOrDefault(insight.UserId);

        if (AiSaga.Decide(current, state, insight.ResultVersion) != AiSaga.Decision.Apply)
            return Task.FromResult(SagaOutcome.Ignored);

        state!.AiStatus = AiSaga.TargetStatus(insight.Succeeded);
        state.AiExplanation = insight.Succeeded ? insight.Explanation : null;
        if (!insight.Succeeded && buildInvalidatedEvent != null)
            Outbox.Add(buildInvalidatedEvent());
        return Task.FromResult(SagaOutcome.Applied);
    }

    public Task<List<OutboxMessage>> GetUnpublishedAsync(int take)
        => Task.FromResult(Outbox.Where(m => m.PublishedAt == null).Take(take).ToList());

    public Task MarkPublishedAsync(long id) => Task.CompletedTask;
    public Task MarkFailedAsync(long id, string error) => Task.CompletedTask;

    // a recalculation outside this fake's save (e.g. by another instance): only the row version moves on
    public void BumpRowVersion(string userId) => Results[userId].RowVersion = NextRowVersion();

    public long CurrentVersion(string userId) => ResultVersion.FromRowVersion(Results[userId].RowVersion);

    private byte[] NextRowVersion()
    {
        var bytes = new byte[8];
        BinaryPrimitives.WriteInt64BigEndian(bytes, ++_rowVersion);
        return bytes;
    }
}

// the old (REST, Kafka off) save path. Reads also see what FakeIqEventDal saved: in the service both are one table
internal sealed class FakePlainResultDal : IFinancialIqResultDal
{
    private readonly FakeIqEventDal? _events;

    public FakePlainResultDal(FakeIqEventDal? events = null)
    {
        _events = events;
    }

    public List<FinancialIqResult> Stored { get; } = new();

    private IQueryable<FinancialIqResult> All
        => Stored.Concat(_events?.Results.Values ?? Enumerable.Empty<FinancialIqResult>()).AsQueryable();

    public Task SaveAsync(FinancialIqResult entity)
    {
        Stored.RemoveAll(r => r.UserId == entity.UserId);
        Stored.Add(entity);
        return Task.CompletedTask;
    }

    public Task<FinancialIqResult?> GetAsync(Expression<Func<FinancialIqResult, bool>> filter)
        => Task.FromResult(All.FirstOrDefault(filter));

    public Task<List<FinancialIqResult>> GetAllAsync(Expression<Func<FinancialIqResult, bool>>? filter = null)
        => Task.FromResult(filter == null ? All.ToList() : All.Where(filter).ToList());

    public Task AddAsync(FinancialIqResult entity) => throw new NotSupportedException();
    public Task UpdateAsync(FinancialIqResult entity) => throw new NotSupportedException();
    public Task DeleteAsync(FinancialIqResult entity) => throw new NotSupportedException();
}

// records what was cached, read and invalidated
internal sealed class FakeLatestResultCache : ILatestResultCache
{
    public Dictionary<string, FinancialIqResultResponse> Entries { get; } = new();
    public List<string> Invalidated { get; } = new();
    public int Reads { get; private set; }

    public Task<FinancialIqResultResponse?> GetAsync(string userId)
    {
        Reads++;
        return Task.FromResult(Entries.GetValueOrDefault(userId));
    }

    public Task SetAsync(string userId, FinancialIqResultResponse result)
    {
        Entries[userId] = result;
        return Task.CompletedTask;
    }

    public Task InvalidateAsync(string userId)
    {
        Invalidated.Add(userId);
        Entries.Remove(userId);
        return Task.CompletedTask;
    }
}

// the application wired the way Program.cs wires it, with the fakes above
internal sealed class EventTestRig
{
    public FakeIqEventDal Events { get; } = new();
    public FakePlainResultDal PlainDal { get; }

    public EventTestRig()
    {
        PlainDal = new FakePlainResultDal(Events);
    }

    public FakeLatestResultCache Cache { get; } = new();

    public FinancialIqCommandManager Commands(bool kafkaEnabled = true)
        => new(PlainDal, Events, Cache, Options.Create(new KafkaOptions { Enabled = kafkaEnabled }));

    public IqSagaManager Saga => new(Events, Cache);

    public IqEventHandler Handler => new(Commands(), Saga, Cache, NullLogger<IqEventHandler>.Instance);

    // a finance.profile.updated.v1 message as Finance would publish it (the full profile, camelCase payload)
    public static string ProfileEvent(Guid eventId, string userId, decimal monthlyIncome = 50000) => JsonSerializer.Serialize(new
    {
        event_id = eventId,
        event_type = EventTypes.ProfileUpdated,
        occurred_at = DateTime.UtcNow,
        user_id = userId,
        correlation_id = "corr-1",
        payload = new
        {
            id = Guid.NewGuid(),
            userId,
            monthlyIncome,
            monthlyExpenses = 30000m,
            monthlyDebtPayment = 8000m,
            totalDebt = 200000m,
            cashReserve = 60000m,
            investmentAmount = 0m,
            riskPreference = (string?)null,
            impatienceLevel = 4,
            billsOnTime = "ALWAYS",
            incomeDay = 15,
            monthlyPayments = Array.Empty<object>(),
            createdAt = DateTime.UtcNow,
            updatedAt = DateTime.UtcNow
        }
    });

    public static string InsightEvent(Guid eventId, string eventType, string userId, long resultVersion, string? explanation = "Your reserve is short.")
        => JsonSerializer.Serialize(new
        {
            event_id = eventId,
            event_type = eventType,
            occurred_at = DateTime.UtcNow,
            user_id = userId,
            correlation_id = "corr-2",
            payload = eventType == EventTypes.AiInsightGenerated
                ? (object)new { iqEventId = Guid.NewGuid(), resultVersion, explanation, model = "gemma3:4b", numbersVerified = true, fallbackUsed = false, fallbackReason = (string?)null }
                : new { iqEventId = Guid.NewGuid(), resultVersion, reason = "LLM_UNAVAILABLE" }
        });
}
