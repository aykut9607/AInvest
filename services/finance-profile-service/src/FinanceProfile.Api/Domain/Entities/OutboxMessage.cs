using FinanceProfile.Api.Domain.Common;

namespace FinanceProfile.Api.Domain.Entities;

// one event waiting to be published to Kafka (transactional outbox, Faz 4).
// The row is written in the SAME database transaction as the profile change, so an event exists exactly when the
// change was committed; a background worker (OutboxPublisher) publishes it later and marks it published.
// Rows are kept after publishing (audit trail, replay); a dead-lettered row gave up after MaxAttempts failures.
public class OutboxMessage : IEntity
{
    public const int EventTypeMaxLength = 100;
    public const int CorrelationIdMaxLength = 64;
    public const int LastErrorMaxLength = 1000;

    // bigint identity: the publishing order (oldest first)
    public long Id { get; set; }
    // the envelope's event_id, the consumers' idempotency key
    public Guid EventId { get; set; }
    // = topic name, e.g. finance.profile.updated.v1
    public string EventType { get; set; } = string.Empty;
    // the Kafka message key and the envelope's user_id (one user's events stay in order)
    public string AggregateKey { get; set; } = string.Empty;
    public string CorrelationId { get; set; } = string.Empty;
    // the event's payload (camelCase JSON), stored as jsonb; the envelope is built when publishing
    public string Payload { get; set; } = "{}";
    public DateTime OccurredAt { get; set; }

    // null = not published yet
    public DateTime? PublishedAt { get; set; }
    // failed publish attempts so far
    public int Attempts { get; set; }
    // earliest time of the next attempt after a failure (exponential backoff); null = now
    public DateTime? NextAttemptAt { get; set; }
    public string? LastError { get; set; }
    // set when the row gave up (Attempts reached the limit); such rows are skipped and copied to <topic>.dlq
    public DateTime? DeadLetteredAt { get; set; }
}
