using System.Text.Json;
using FinanceProfile.Api.Application.Results;
using FinanceProfile.Api.DTOs;

namespace FinanceProfile.Api.Infrastructure.Abstract;
public interface IFinancialIqClient
{
    // the header IQ reads as an idempotency key: the event_id of the profile event the calculation is for, the same
    // id the Kafka path (finance.profile.updated.v1) carries, so REST and event calculate the profile only once
    const string SourceEventIdHeader = "X-Source-Event-Id";

    // sourceEventId: sent as X-Source-Event-Id when given (Kafka:Enabled and the user has a profile event)
    Task<IDataResult<FinancialIqCalculateResponse>> CalculateAsync(FinancialIqCalculateRequest request, Guid? sourceEventId = null);

    // the payoff schedule is IQ's answer passed on as-is (IQ owns its shape: months, totals, schedule rows)
    Task<IDataResult<JsonElement?>> GetDebtPayoffAsync(FinancialIqDebtPayoffRequest request);
}
