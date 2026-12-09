using System.Text.RegularExpressions;
using FinanceProfile.Api.Application.Abstract;

namespace FinanceProfile.Api.Infrastructure.Messaging;

// reads X-Correlation-ID from the current request. The gateway already replaces unsafe values; the same rule is
// applied again here because the service can also be called directly in development
public partial class HttpCorrelationIdAccessor : ICorrelationIdAccessor
{
    public const string HeaderName = "X-Correlation-ID";

    private readonly IHttpContextAccessor _httpContext;

    public HttpCorrelationIdAccessor(IHttpContextAccessor httpContext) => _httpContext = httpContext;

    public string? CorrelationId
    {
        get
        {
            var value = _httpContext.HttpContext?.Request.Headers[HeaderName].ToString();
            return !string.IsNullOrEmpty(value) && SafeId().IsMatch(value) ? value : null;
        }
    }

    // same rule as the gateway's CorrelationIdMiddleware
    [GeneratedRegex("^[A-Za-z0-9._-]{1,64}$")]
    private static partial Regex SafeId();
}
