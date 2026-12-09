using FinancialIQ.Api.Domain.Common;

namespace FinancialIQ.Api.Domain.Entities;

// transactional outbox: an event is first written here in the same transaction as the change it announces, and a
// background publisher sends it to Kafka afterwards. So a result is never saved without its event (or the other way
// round), even if Kafka is down at that moment; delivery is at-least-once and consumers dedupe on event_id
public class OutboxMessage : IEntity
{
    public const int LastErrorMaxLength = 1000;

    // bigint identity: the publisher sends rows in this order (per user ordering is kept)
    public long Id { get; set; }
    public Guid EventId { get; set; }
    // = the Kafka topic
    public string EventType { get; set; } = string.Empty;
    // the Kafka message key: the user id, so all events of one user land in one partition, in order
    public string MessageKey { get; set; } = string.Empty;
    // the complete envelope as JSON text, exactly what is sent
    public string Payload { get; set; } = string.Empty;
    public DateTime OccurredAt { get; set; } = DateTime.UtcNow;
    // null = not sent yet (the filtered index only holds these rows)
    public DateTime? PublishedAt { get; set; }
    public int Attempts { get; set; }
    public string? LastError { get; set; }
}
