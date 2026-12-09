using FinancialIQ.Api.Application.Results;
using FinancialIQ.Api.Domain.Dtos;

namespace FinancialIQ.Api.Application.Abstract;

// CQRS-lite, write side: everything that changes data. Reads live in IFinancialIqQueryService.
public interface IFinancialIqCommandService
{
    // validates the input, calculates the score and saves it (latest result + a history row)
    // correlationId (X-Correlation-ID) only travels into the financial-iq.calculated.v1 event when Kafka is on.
    // sourceEventId (X-Source-Event-Id, Kafka on only): the profile event of the save this call scores; if that event
    // was already handled the current result is returned without saving anything
    Task<IDataResult<FinancialIqResultResponse>> CalculateAsync(CalculateRequest request, string? correlationId = null, Guid? sourceEventId = null);

    // the same calculation, triggered by a finance.profile.updated.v1 event (Faz 4): the event id is recorded in the
    // same transaction as the result, so a redelivered event returns Messages.EventAlreadyProcessed and writes nothing
    Task<IDataResult<FinancialIqResultResponse>> CalculateFromEventAsync(CalculateRequest request, Guid eventId, string correlationId);
}
