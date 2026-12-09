using System.Net;
using System.Net.Http.Json;
using System.Text;
using System.Text.Json;
using Confluent.Kafka;
using FinanceProfile.Api.Domain.Entities;
using FinanceProfile.Api.Infrastructure.EntityFramework;
using Microsoft.EntityFrameworkCore;

namespace FinanceProfile.Tests.Integration;

// end to end with real Postgres and Kafka: PUT /api/Profiles/{userId} -> outbox row (same transaction) -> worker ->
// exactly one finance.profile.updated.v1 message with the v1 envelope
[Trait("Category", "Integration")]
public class ProfileOutboxKafkaTests(PostgresKafkaFixture fixture) : IClassFixture<PostgresKafkaFixture>
{
    [IntegrationFact]
    public async Task ProfilePut_EndsUpAsOneMessageOnTheTopic_WithTheEnvelope()
    {
        var userId = "it-" + Guid.NewGuid().ToString("N");
        using var client = fixture.Factory.CreateClient();
        var put = new HttpRequestMessage(HttpMethod.Put, $"/api/Profiles/{userId}")
        {
            Content = JsonContent.Create(new
            {
                monthlyIncome = 30000,
                monthlyExpenses = 25000,
                monthlyDebtPayment = 7000,
                totalDebt = 90000,
                cashReserve = 3000,
                investmentAmount = 10000,
                impatienceLevel = 2,
                incomeDay = 15,
                monthlyPayments = new[]
                {
                    new { category = "RENT", name = "Kira", amount = 15000, dueDay = 1 },
                    new { category = "CREDIT", name = "Kredi", amount = 4000, dueDay = 5 }
                }
            })
        };
        put.Headers.Add("X-Correlation-ID", "it-corr-123");

        var response = await client.SendAsync(put);
        Assert.Equal(HttpStatusCode.OK, response.StatusCode);

        var messages = await ConsumeAsync(userId, firstWithin: TimeSpan.FromSeconds(30), thenWaitFor: TimeSpan.FromSeconds(3));

        var message = Assert.Single(messages);
        Assert.Equal(userId, message.Message.Key);
        using var envelope = JsonDocument.Parse(message.Message.Value);
        var root = envelope.RootElement;
        Assert.Equal(["event_id", "event_type", "occurred_at", "user_id", "correlation_id", "payload"],
            root.EnumerateObject().Select(p => p.Name).ToArray());
        Assert.Equal(PostgresKafkaFixture.Topic, root.GetProperty("event_type").GetString());
        Assert.Equal(userId, root.GetProperty("user_id").GetString());
        Assert.Equal("it-corr-123", root.GetProperty("correlation_id").GetString());
        Assert.EndsWith("Z", root.GetProperty("occurred_at").GetString());
        var eventId = root.GetProperty("event_id").GetGuid();
        Assert.Equal(eventId.ToString(), Header(message, "event_id"));

        var payload = root.GetProperty("payload");
        Assert.Equal(userId, payload.GetProperty("userId").GetString());
        Assert.Equal(30000m, payload.GetProperty("monthlyIncome").GetDecimal());
        // the totals follow the payment list (CREDIT -> installment, the rest -> expenses)
        Assert.Equal(15000m, payload.GetProperty("monthlyExpenses").GetDecimal());
        Assert.Equal(4000m, payload.GetProperty("monthlyDebtPayment").GetDecimal());
        Assert.Equal(2, payload.GetProperty("monthlyPayments").GetArrayLength());
        Assert.Equal(15, payload.GetProperty("incomeDay").GetInt32());

        // the row is marked published (right after the broker's ack)
        await using var db = fixture.NewDbContext();
        var row = await WaitForAsync(async () =>
            await db.OutboxMessages.AsNoTracking().SingleAsync(m => m.EventId == eventId) is { PublishedAt: not null } r ? r : null);
        Assert.Equal(0, row.Attempts);
        Assert.Null(row.DeadLetteredAt);
    }

    [IntegrationFact]
    public async Task WhenTheOutboxRowCannotBeWritten_TheProfileIsNotSavedEither()
    {
        var userId = "it-" + Guid.NewGuid().ToString("N");
        await using (var db = fixture.NewDbContext())
        {
            var dal = new EfFinancialProfileDal(db);
            var profile = new FinancialProfile { UserId = userId, MonthlyIncome = 30000, ImpatienceLevel = 3 };

            // "not json" is rejected by the jsonb column: the whole transaction has to roll back
            await Assert.ThrowsAsync<DbUpdateException>(() => dal.UpsertAsync(profile, _ => new OutboxMessage
            {
                EventId = Guid.NewGuid(),
                EventType = PostgresKafkaFixture.Topic,
                AggregateKey = userId,
                CorrelationId = "it",
                Payload = "not json",
                OccurredAt = DateTime.UtcNow
            }));
        }

        await using var check = fixture.NewDbContext();
        Assert.False(await check.FinancialProfiles.AnyAsync(p => p.UserId == userId));
        Assert.False(await check.OutboxMessages.AnyAsync(m => m.AggregateKey == userId));
    }

    private async Task<List<ConsumeResult<string, string>>> ConsumeAsync(string key, TimeSpan firstWithin, TimeSpan thenWaitFor)
    {
        using var consumer = new ConsumerBuilder<string, string>(new ConsumerConfig
        {
            BootstrapServers = fixture.BootstrapServers,
            GroupId = "it-" + Guid.NewGuid().ToString("N"),
            AutoOffsetReset = AutoOffsetReset.Earliest,
            EnableAutoCommit = false
        }).Build();
        consumer.Subscribe(PostgresKafkaFixture.Topic);

        var found = new List<ConsumeResult<string, string>>();
        var deadline = DateTime.UtcNow + firstWithin;
        while (DateTime.UtcNow < deadline)
        {
            var result = consumer.Consume(TimeSpan.FromMilliseconds(500));
            if (result?.Message == null || result.Message.Key != key) continue;
            found.Add(result);
            // after the first one, listen a little longer: a second copy would be a duplicate
            if (found.Count == 1) deadline = DateTime.UtcNow + thenWaitFor;
        }
        consumer.Close();
        return found;
    }

    private static string? Header(ConsumeResult<string, string> message, string name)
        => message.Message.Headers.TryGetLastBytes(name, out var bytes) ? Encoding.UTF8.GetString(bytes) : null;

    private static async Task<T> WaitForAsync<T>(Func<Task<T?>> probe) where T : class
    {
        var deadline = DateTime.UtcNow.AddSeconds(10);
        while (true)
        {
            if (await probe() is { } value) return value;
            if (DateTime.UtcNow > deadline) throw new TimeoutException("condition not met within 10 s");
            await Task.Delay(200);
        }
    }
}
