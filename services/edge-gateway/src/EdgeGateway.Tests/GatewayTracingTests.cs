using System.Collections.Concurrent;
using System.Diagnostics;

namespace EdgeGateway.Tests;

// OpenTelemetry (Phase 6): the gateway continues the caller's W3C trace and marks its request span with the
// correlation id. That the forwarded call carries traceparent on is checked end to end with the real services
// (the fake downstream here replaces the HTTP layer that adds the header).
public class GatewayTracingTests : IClassFixture<GatewayFactory>
{
    private readonly HttpClient _client;

    public GatewayTracingTests(GatewayFactory factory)
    {
        _client = factory.CreateClient();
    }

    [Fact]
    public async Task IncomingTraceparent_IsContinued_AndTheSpanCarriesTheCorrelationId()
    {
        var correlationId = "trace-test-" + Guid.NewGuid().ToString("N")[..12];
        var traceId = ActivityTraceId.CreateRandom();
        var stopped = new ConcurrentBag<Activity>();
        using var listener = new ActivityListener
        {
            ShouldListenTo = source => source.Name == "Microsoft.AspNetCore",
            Sample = (ref ActivityCreationOptions<ActivityContext> _) => ActivitySamplingResult.AllDataAndRecorded,
            ActivityStopped = stopped.Add
        };
        ActivitySource.AddActivityListener(listener);

        var request = new HttpRequestMessage(HttpMethod.Get, "/health");
        request.Headers.Add("traceparent", $"00-{traceId}-{ActivitySpanId.CreateRandom()}-01");
        request.Headers.Add("X-Correlation-ID", correlationId);
        await _client.SendAsync(request);

        var span = stopped.Single(a => (a.GetTagItem("correlation.id") as string) == correlationId);
        Assert.Equal(traceId, span.TraceId);
    }
}
