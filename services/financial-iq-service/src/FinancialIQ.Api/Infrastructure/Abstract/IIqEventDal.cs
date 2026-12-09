using FinancialIQ.Api.Domain.Entities;

namespace FinancialIQ.Api.Infrastructure.Abstract;

// Faz 4 data access: everything that must happen in ONE transaction with a result or a saga step
// (processed event id, outbox row, AI saga state), plus what the outbox publisher needs
public interface IIqEventDal
{
    // usp_SaveIqResult + (optional) the processed event id + the outbox row built from the saved result + PENDING_AI,
    // all committed together. Returns null when processedEvent was already handled (nothing is written then)
    Task<FinancialIqResult?> SaveWithEventsAsync(
        FinancialIqResult entity, ProcessedEvent? processedEvent, Func<FinancialIqResult, OutboxMessage> buildEvent);

    // one saga step: records the processed event id and, if AiSaga.Decide allows it, moves the state to COMPLETE or
    // INVALIDATED (for INVALIDATED the compensation event goes to the outbox in the same transaction)
    Task<SagaOutcome> ApplyAiInsightAsync(
        ProcessedEvent processedEvent, AiInsight insight, Func<OutboxMessage>? buildInvalidatedEvent);

    // outbox publisher: the oldest unsent rows, then mark each as sent or failed
    Task<List<OutboxMessage>> GetUnpublishedAsync(int take);
    Task MarkPublishedAsync(long id);
    Task MarkFailedAsync(long id, string error);
}

// what the AI answered for one result version (generated: Succeeded + Explanation; failed: Reason)
public sealed record AiInsight(string UserId, long ResultVersion, bool Succeeded, string? Explanation, string? Reason);

public enum SagaOutcome
{
    // the state changed (PENDING_AI -> COMPLETE / INVALIDATED)
    Applied,
    // the answer is about an older result, or the saga of this result is not pending (already finished, or the
    // result was calculated while Kafka was off): recorded as processed, nothing changed
    Ignored,
    // this event id was already handled
    Duplicate
}
