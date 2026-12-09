using System.Text;
using System.Text.Json;
using FinanceProfile.Api.Domain.Entities;

namespace FinanceProfile.Api.Infrastructure.Messaging;

// the v1 envelope of contracts/events/envelope.v1.schema.json:
// { event_id, event_type, occurred_at, user_id, correlation_id, payload } (snake_case; the payload stays camelCase)
public static class EventEnvelope
{
    public static string Serialize(OutboxMessage message)
    {
        using var buffer = new MemoryStream();
        using (var writer = new Utf8JsonWriter(buffer))
        {
            writer.WriteStartObject();
            writer.WriteString("event_id", message.EventId);
            writer.WriteString("event_type", message.EventType);
            // always UTC with Z (Npgsql reads timestamptz as UTC; the kind is set again in case a provider does not)
            writer.WriteString("occurred_at", DateTime.SpecifyKind(message.OccurredAt, DateTimeKind.Utc));
            writer.WriteString("user_id", message.AggregateKey);
            writer.WriteString("correlation_id", message.CorrelationId);
            writer.WritePropertyName("payload");
            // the stored JSON as it is (jsonb may reorder the keys; consumers read by name)
            writer.WriteRawValue(message.Payload);
            writer.WriteEndObject();
        }
        return Encoding.UTF8.GetString(buffer.ToArray());
    }
}
