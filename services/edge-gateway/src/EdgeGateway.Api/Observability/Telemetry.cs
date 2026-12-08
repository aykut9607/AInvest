using OpenTelemetry.Metrics;
using OpenTelemetry.Resources;
using OpenTelemetry.Trace;

namespace EdgeGateway.Api.Observability;

// OpenTelemetry (Phase 6, ADR-0010). Every request the gateway receives and every call it forwards is a span; the
// W3C traceparent header goes to the service behind it, so one trace runs gateway -> Finance -> IQ -> AI.
// Nothing leaves the process unless OTEL_EXPORTER_OTLP_ENDPOINT is set (docker-compose sets it to the collector;
// the exporter reads OTEL_EXPORTER_OTLP_PROTOCOL from the environment too). Locally and in the tests nothing changes.
public static class Telemetry
{
    public static WebApplicationBuilder AddTelemetry(this WebApplicationBuilder builder, string serviceName)
    {
        var export = !string.IsNullOrWhiteSpace(builder.Configuration["OTEL_EXPORTER_OTLP_ENDPOINT"]);

        builder.Services.AddOpenTelemetry()
            .ConfigureResource(resource => resource.AddService(builder.Configuration["OTEL_SERVICE_NAME"] ?? serviceName))
            .WithTracing(tracing =>
            {
                tracing
                    // health checks every few seconds would bury the real requests
                    .AddAspNetCoreInstrumentation(options =>
                        options.Filter = context => !context.Request.Path.StartsWithSegments("/health"))
                    // outgoing HTTP: here the calls YARP forwards (it also passes traceparent on)
                    .AddHttpClientInstrumentation()
                    .AddSource("Yarp.ReverseProxy");
                if (export)
                    tracing.AddOtlpExporter();
            })
            .WithMetrics(metrics =>
            {
                // request count, duration and status per route, the same for the forwarded calls (RED dashboard)
                metrics.AddAspNetCoreInstrumentation()
                    .AddHttpClientInstrumentation();
                if (export)
                    metrics.AddOtlpExporter();
            });

        return builder;
    }
}
