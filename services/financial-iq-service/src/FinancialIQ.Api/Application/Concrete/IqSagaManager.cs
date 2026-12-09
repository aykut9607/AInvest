using FinancialIQ.Api.Application.Abstract;
using FinancialIQ.Api.Domain.Entities;
using FinancialIQ.Api.Domain.Events;
using FinancialIQ.Api.Infrastructure.Abstract;

namespace FinancialIQ.Api.Application.Concrete;

public class IqSagaManager : IIqSagaService
{
    private readonly IIqEventDal _events;
    private readonly ILatestResultCache _cache;

    public IqSagaManager(IIqEventDal events, ILatestResultCache cache)
    {
        _events = events;
        _cache = cache;
    }

    public async Task<SagaOutcome?> HandleInsightAsync(EventEnvelope envelope)
    {
        var insight = ToInsight(envelope);
        if (insight == null) return null;

        var processed = new ProcessedEvent { EventId = envelope.EventId, EventType = envelope.EventType };

        // compensation: a failed explanation invalidates the result's saga and tells everyone
        Func<OutboxMessage>? invalidated = insight.Succeeded
            ? null
            : () => FinancialIqCommandManager.ToOutbox(EventEnvelope.Create(
                EventTypes.IqInvalidated, insight.UserId, envelope.CorrelationId,
                new IqInvalidatedPayload(insight.ResultVersion, insight.Reason ?? "UNKNOWN", envelope.EventId)));

        var outcome = await _events.ApplyAiInsightAsync(processed, insight, invalidated);

        // /latest shows aiStatus / aiExplanation, so the cached copy is out of date
        if (outcome == SagaOutcome.Applied)
            await _cache.InvalidateAsync(insight.UserId);

        return outcome;
    }

    // the envelope as an AiInsight; null when a required field is missing
    internal static AiInsight? ToInsight(EventEnvelope envelope)
    {
        switch (envelope.EventType)
        {
            case EventTypes.AiInsightGenerated:
            {
                var payload = envelope.PayloadAs<AiInsightGeneratedPayload>();
                if (payload?.ResultVersion == null || string.IsNullOrWhiteSpace(payload.Explanation)) return null;
                return new AiInsight(envelope.UserId, payload.ResultVersion.Value, true, payload.Explanation, null);
            }
            case EventTypes.AiInsightFailed:
            {
                var payload = envelope.PayloadAs<AiInsightFailedPayload>();
                if (payload?.ResultVersion == null) return null;
                return new AiInsight(envelope.UserId, payload.ResultVersion.Value, false, null, payload.Reason);
            }
            default:
                return null;
        }
    }
}
