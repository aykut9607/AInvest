using System.Text.Json;
using FinanceProfile.Api.Domain.Entities;
using FinanceProfile.Api.Infrastructure.Messaging;

namespace FinanceProfile.Tests.Outbox;

// the message body follows contracts/events/envelope.v1.schema.json
public class EventEnvelopeTests
{
    private static readonly OutboxMessage Row = new()
    {
        EventId = Guid.Parse("8d4a1f0e-2c3b-4a5d-9e6f-7a8b9c0d1e2f"),
        EventType = "finance.profile.updated.v1",
        AggregateKey = "user-1",
        CorrelationId = "req-42",
        Payload = """{"userId":"user-1","monthlyIncome":30000.00,"monthlyPayments":[]}""",
        OccurredAt = new DateTime(2026, 12, 8, 10, 0, 0, 123, DateTimeKind.Utc)
    };

    [Fact]
    public void Envelope_HasExactlyTheSixSnakeCaseFields()
    {
        using var json = JsonDocument.Parse(EventEnvelope.Serialize(Row));

        Assert.Equal(["event_id", "event_type", "occurred_at", "user_id", "correlation_id", "payload"],
            json.RootElement.EnumerateObject().Select(p => p.Name).ToArray());
        Assert.Equal("8d4a1f0e-2c3b-4a5d-9e6f-7a8b9c0d1e2f", json.RootElement.GetProperty("event_id").GetString());
        Assert.Equal("finance.profile.updated.v1", json.RootElement.GetProperty("event_type").GetString());
        Assert.Equal("user-1", json.RootElement.GetProperty("user_id").GetString());
        Assert.Equal("req-42", json.RootElement.GetProperty("correlation_id").GetString());
    }

    [Fact]
    public void OccurredAt_IsUtcWithZ()
    {
        using var json = JsonDocument.Parse(EventEnvelope.Serialize(Row));

        Assert.Equal("2026-12-08T10:00:00.123Z", json.RootElement.GetProperty("occurred_at").GetString());
    }

    [Fact]
    public void UnspecifiedKind_IsStillWrittenAsUtc()
    {
        var row = new OutboxMessage { EventType = "x.y.v1", AggregateKey = "u", CorrelationId = "c", OccurredAt = new DateTime(2026, 12, 8, 10, 0, 0) };

        using var json = JsonDocument.Parse(EventEnvelope.Serialize(row));

        Assert.EndsWith("Z", json.RootElement.GetProperty("occurred_at").GetString());
    }

    [Fact]
    public void Payload_IsEmbeddedAsJson_NotAsAString()
    {
        using var json = JsonDocument.Parse(EventEnvelope.Serialize(Row));
        var payload = json.RootElement.GetProperty("payload");

        Assert.Equal(JsonValueKind.Object, payload.ValueKind);
        Assert.Equal(30000m, payload.GetProperty("monthlyIncome").GetDecimal());
    }
}
