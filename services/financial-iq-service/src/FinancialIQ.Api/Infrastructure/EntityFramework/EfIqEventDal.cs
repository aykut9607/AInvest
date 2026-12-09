using System.Data;
using FinancialIQ.Api.Application.Concrete;
using FinancialIQ.Api.Domain.Dtos;
using FinancialIQ.Api.Domain.Entities;
using FinancialIQ.Api.Infrastructure.Abstract;
using Microsoft.EntityFrameworkCore;

namespace FinancialIQ.Api.Infrastructure.EntityFramework;

public class EfIqEventDal : IIqEventDal
{
    private readonly FinancialIqDbContext _context;

    public EfIqEventDal(FinancialIqDbContext context)
    {
        _context = context;
    }

    public async Task<FinancialIqResult?> SaveWithEventsAsync(
        FinancialIqResult entity, ProcessedEvent? processedEvent, Func<FinancialIqResult, OutboxMessage> buildEvent)
    {
        // one transaction around everything below. usp_SaveIqResult opens its own BEGIN TRANSACTION, which only nests
        // inside this one (its COMMIT just lowers @@TRANCOUNT); on an error it rolls everything back and re-throws
        await using var transaction = await _context.Database.BeginTransactionAsync(IsolationLevel.ReadCommitted);

        if (processedEvent != null && !await TryRecordProcessedAsync(processedEvent))
            return null;

        await EfFinancialIqResultDal.ExecuteSaveProcedureAsync(_context, entity);

        // read back in the same transaction: the new row_version (resultVersion) and id go into the event
        var saved = await _context.FinancialIqResults.AsNoTracking().SingleAsync(r => r.UserId == entity.UserId);
        var message = buildEvent(saved);
        _context.OutboxMessages.Add(message);

        // the saga of this result starts; a previous result's state (any status) is replaced
        var resultVersion = ResultVersion.FromRowVersion(saved.RowVersion);
        await _context.Database.ExecuteSqlInterpolatedAsync($@"
MERGE dbo.financial_iq_ai_status WITH (HOLDLOCK) AS target
USING (SELECT {saved.UserId} AS user_id) AS source
   ON target.user_id = source.user_id
WHEN MATCHED THEN
    UPDATE SET result_version = {resultVersion}, ai_status = {AiStatuses.PendingAi}, ai_explanation = NULL,
               iq_event_id = {message.EventId}, updated_at = SYSUTCDATETIME()
WHEN NOT MATCHED THEN
    INSERT (user_id, result_version, ai_status, ai_explanation, iq_event_id, updated_at)
    VALUES ({saved.UserId}, {resultVersion}, {AiStatuses.PendingAi}, NULL, {message.EventId}, SYSUTCDATETIME());");

        await _context.SaveChangesAsync();
        await transaction.CommitAsync();
        _context.ChangeTracker.Clear();
        return saved;
    }

    public async Task<SagaOutcome> ApplyAiInsightAsync(
        ProcessedEvent processedEvent, AiInsight insight, Func<OutboxMessage>? buildInvalidatedEvent)
    {
        await using var transaction = await _context.Database.BeginTransactionAsync(IsolationLevel.ReadCommitted);

        if (!await TryRecordProcessedAsync(processedEvent))
            return SagaOutcome.Duplicate;

        // the current result's version and the saga state, both locked until commit, so a calculation running at the
        // same moment either finishes before (and the answer is stale) or waits until this step is done
        var versions = await _context.Database
            .SqlQuery<long>($"SELECT CONVERT(bigint, row_version) AS Value FROM dbo.financial_iq_results WITH (UPDLOCK, HOLDLOCK) WHERE user_id = {insight.UserId}")
            .ToListAsync();
        long? currentVersion = versions.Count > 0 ? versions[0] : null;

        var state = await _context.IqAiStatuses
            .FromSqlInterpolated($"SELECT * FROM dbo.financial_iq_ai_status WITH (UPDLOCK, HOLDLOCK) WHERE user_id = {insight.UserId}")
            .SingleOrDefaultAsync();

        var decision = AiSaga.Decide(currentVersion, state, insight.ResultVersion);
        if (decision == AiSaga.Decision.Apply)
        {
            state!.AiStatus = AiSaga.TargetStatus(insight.Succeeded);
            state.AiExplanation = insight.Succeeded ? insight.Explanation : null;
            state.UpdatedAt = DateTime.UtcNow;

            if (!insight.Succeeded && buildInvalidatedEvent != null)
                _context.OutboxMessages.Add(buildInvalidatedEvent());
        }

        // the processed event row is committed in every case: an ignored answer is still "handled"
        await _context.SaveChangesAsync();
        await transaction.CommitAsync();
        _context.ChangeTracker.Clear();

        return decision == AiSaga.Decision.Apply ? SagaOutcome.Applied : SagaOutcome.Ignored;
    }

    public Task<List<OutboxMessage>> GetUnpublishedAsync(int take)
        => _context.OutboxMessages
            .AsNoTracking()
            .Where(m => m.PublishedAt == null)
            .OrderBy(m => m.Id)
            .Take(take)
            .ToListAsync();

    public Task MarkPublishedAsync(long id)
        => _context.OutboxMessages
            .Where(m => m.Id == id)
            .ExecuteUpdateAsync(s => s
                .SetProperty(m => m.PublishedAt, DateTime.UtcNow)
                .SetProperty(m => m.Attempts, m => m.Attempts + 1)
                .SetProperty(m => m.LastError, (string?)null));

    public Task MarkFailedAsync(long id, string error)
    {
        var trimmed = error.Length > OutboxMessage.LastErrorMaxLength ? error[..OutboxMessage.LastErrorMaxLength] : error;
        return _context.OutboxMessages
            .Where(m => m.Id == id)
            .ExecuteUpdateAsync(s => s
                .SetProperty(m => m.Attempts, m => m.Attempts + 1)
                .SetProperty(m => m.LastError, trimmed));
    }

    // inserts the event id unless it is already there. UPDLOCK + HOLDLOCK lock the key (or the empty key range), so two
    // consumers handling the same event at the same moment cannot both see "not there": the second one waits and then
    // inserts nothing. false = duplicate
    private async Task<bool> TryRecordProcessedAsync(ProcessedEvent processedEvent)
    {
        var inserted = await _context.Database.ExecuteSqlInterpolatedAsync($@"
INSERT INTO dbo.processed_events (event_id, event_type, processed_at)
SELECT {processedEvent.EventId}, {processedEvent.EventType}, SYSUTCDATETIME()
WHERE NOT EXISTS (SELECT 1 FROM dbo.processed_events WITH (UPDLOCK, HOLDLOCK) WHERE event_id = {processedEvent.EventId});");
        return inserted == 1;
    }
}
