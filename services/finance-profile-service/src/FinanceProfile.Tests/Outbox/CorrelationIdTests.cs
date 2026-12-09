using FinanceProfile.Api.Infrastructure.Messaging;
using Microsoft.AspNetCore.Http;

namespace FinanceProfile.Tests.Outbox;

// the event carries the request's X-Correlation-ID (set by the gateway) when it is safe, otherwise none (-> new uuid)
public class CorrelationIdTests
{
    private static string? Read(string? header)
    {
        var context = new DefaultHttpContext();
        if (header != null) context.Request.Headers[HttpCorrelationIdAccessor.HeaderName] = header;
        return new HttpCorrelationIdAccessor(new HttpContextAccessor { HttpContext = context }).CorrelationId;
    }

    [Theory]
    [InlineData("c0ffee00-1234-4abc-8def-0123456789ab")]
    [InlineData("web.req_1")]
    public void SafeHeader_IsTaken(string header) => Assert.Equal(header, Read(header));

    [Theory]
    [InlineData(null)]
    [InlineData("")]
    [InlineData("has space")]
    [InlineData("line\nbreak")]
    public void MissingOrUnsafeHeader_GivesNull(string? header) => Assert.Null(Read(header));

    [Fact]
    public void TooLongHeader_GivesNull() => Assert.Null(Read(new string('a', 65)));

    [Fact]
    public void OutsideARequest_GivesNull()
        => Assert.Null(new HttpCorrelationIdAccessor(new HttpContextAccessor()).CorrelationId);
}
