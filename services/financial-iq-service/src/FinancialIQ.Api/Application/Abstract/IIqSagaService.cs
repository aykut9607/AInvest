using FinancialIQ.Api.Domain.Events;
using FinancialIQ.Api.Infrastructure.Abstract;

namespace FinancialIQ.Api.Application.Abstract;

// Faz 4: the AI explanation saga (AiSaga). Called by the Kafka consumer for ai.insight.generated.v1 / ai.insight.failed.v1
public interface IIqSagaService
{
    // null = the payload does not fit the event (poison)
    Task<SagaOutcome?> HandleInsightAsync(EventEnvelope envelope);
}
