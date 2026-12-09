using System.Text.Json;
using System.Text.Json.Serialization;

namespace FinancialIQ.Api.Domain.Events;

// the common envelope of every Kafka event: snake_case outside, the payload inside is camelCase
// (contracts/events/envelope.v1.schema.json)
public sealed class EventEnvelope
{
    [JsonPropertyName("event_id")] public Guid EventId { get; set; }
    [JsonPropertyName("event_type")] public string EventType { get; set; } = string.Empty;
    [JsonPropertyName("occurred_at")] public DateTime OccurredAt { get; set; }
    [JsonPropertyName("user_id")] public string UserId { get; set; } = string.Empty;
    [JsonPropertyName("correlation_id")] public string CorrelationId { get; set; } = string.Empty;
    [JsonPropertyName("payload")] public JsonElement Payload { get; set; }

    // payloads: camelCase (same as the REST API)
    public static readonly JsonSerializerOptions PayloadJson = new(JsonSerializerDefaults.Web);

    public static EventEnvelope Create(string eventType, string userId, string? correlationId, object payload) => new()
    {
        EventId = Guid.NewGuid(),
        EventType = eventType,
        OccurredAt = DateTime.UtcNow,
        UserId = userId,
        CorrelationId = string.IsNullOrWhiteSpace(correlationId) ? Guid.NewGuid().ToString() : correlationId,
        Payload = JsonSerializer.SerializeToElement(payload, PayloadJson)
    };

    public string ToJson() => JsonSerializer.Serialize(this);

    // null when the text is not an envelope at all (a poison message); the caller decides what to do with it
    public static EventEnvelope? TryParse(string? json)
    {
        if (string.IsNullOrWhiteSpace(json)) return null;
        try
        {
            var envelope = JsonSerializer.Deserialize<EventEnvelope>(json);
            if (envelope == null || envelope.EventId == Guid.Empty || string.IsNullOrWhiteSpace(envelope.EventType)
                || string.IsNullOrWhiteSpace(envelope.UserId) || envelope.Payload.ValueKind != JsonValueKind.Object)
                return null;
            return envelope;
        }
        catch (JsonException)
        {
            return null;
        }
    }

    // the payload as T, or null when it does not fit (also a poison message)
    public T? PayloadAs<T>() where T : class
    {
        try
        {
            return Payload.Deserialize<T>(PayloadJson);
        }
        catch (JsonException)
        {
            return null;
        }
    }
}
