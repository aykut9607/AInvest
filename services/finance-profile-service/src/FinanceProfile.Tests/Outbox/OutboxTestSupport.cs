using FinanceProfile.Api.Application.Abstract;
using FinanceProfile.Api.Application.Concrete;
using FinanceProfile.Api.Infrastructure.EntityFramework;
using FinanceProfile.Api.Infrastructure.Messaging;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Options;

namespace FinanceProfile.Tests.Outbox;

// shared pieces of the outbox tests: an EF in-memory database (same model as Postgres, no server), a clock that
// only moves when told, and a fixed correlation id
internal static class OutboxTestSupport
{
    public static readonly DateTime Start = new(2026, 12, 8, 10, 0, 0, DateTimeKind.Utc);

    // every call with the same name sees the same data (a new context per "request", like the real service)
    public static FinanceDbContext Database(string name) => new(new DbContextOptionsBuilder<FinanceDbContext>()
        .UseInMemoryDatabase(name)
        .Options);

    public static IOptions<KafkaOptions> Kafka(bool enabled = true, int maxAttempts = 3) => Options.Create(new KafkaOptions
    {
        Enabled = enabled,
        Outbox = new OutboxOptions { MaxAttempts = maxAttempts, BaseRetryDelayMs = 1000, MaxRetryDelayMs = 300_000, BatchSize = 100 }
    });

    public static ProfileEventOutbox Events(bool enabled = true, string? correlationId = "req-42")
        => new(Kafka(enabled), new FixedCorrelation(correlationId), new ManualClock());
}

internal sealed class ManualClock : TimeProvider
{
    public DateTime Now { get; set; } = OutboxTestSupport.Start;
    public override DateTimeOffset GetUtcNow() => new(Now);
    public void Advance(TimeSpan by) => Now += by;
}

internal sealed class FixedCorrelation(string? id) : ICorrelationIdAccessor
{
    public string? CorrelationId => id;
}
