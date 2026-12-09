using FinancialIQ.Api.Domain.Common;

namespace FinancialIQ.Api.Domain.Entities;

// one row per Kafka event this service has already handled (Faz 4 idempotency). The row is written in the same
// transaction as the event's effect, so "handled" and "recorded as handled" can never disagree: a redelivered event
// finds its id here and is skipped (no second iq_history row, no second saga step)
public class ProcessedEvent : IEntity
{
    public const int EventTypeMaxLength = 100;

    // the envelope's event_id (uuid v4), the idempotency key of every event
    public Guid EventId { get; set; }
    public string EventType { get; set; } = string.Empty;
    public DateTime ProcessedAt { get; set; } = DateTime.UtcNow;
}
