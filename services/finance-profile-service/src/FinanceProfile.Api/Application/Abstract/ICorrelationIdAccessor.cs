namespace FinanceProfile.Api.Application.Abstract;

// the X-Correlation-ID of the current request (the gateway always sets one), null when there is none or it is unsafe
public interface ICorrelationIdAccessor
{
    string? CorrelationId { get; }
}
