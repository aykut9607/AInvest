using FinanceProfile.Api.Infrastructure.Messaging;
using Npgsql;
using OpenTelemetry.Metrics;
using OpenTelemetry.Resources;
using OpenTelemetry.Trace;

namespace FinanceProfile.Api.Observability;

// OpenTelemetry (Phase 6, ADR-0010), wired like the gateway's (services/edge-gateway/.../Observability/Telemetry.cs).
// Spans: every request (the gateway's traceparent continues here), the call to IQ (traceparent goes on to IQ), the
// Postgres commands (Npgsql) and the outbox's Kafka publish (OutboxTelemetry, with the correlation id).
// Nothing leaves the process unless OTEL_EXPORTER_OTLP_ENDPOINT is set (docker-compose.observability-apps.yml sets it
// to the collector; the exporter reads OTEL_EXPORTER_OTLP_PROTOCOL too). Locally and in the tests nothing changes.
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
                    // outgoing HTTP: the Polly-wrapped calls to Financial IQ
                    .AddHttpClientInstrumentation()
                    // database commands as child spans of the request (the outbox's idle polling is suppressed,
                    // see OutboxPublisher)
                    .AddNpgsql()
                    .AddSource(OutboxTelemetry.SourceName);
                if (export)
                    tracing.AddOtlpExporter();
            })
            .WithMetrics(metrics =>
            {
                // request count, duration and status per route, the same for the calls to IQ (RED dashboard),
                // plus the outbox counters (published / failed / dead-lettered)
                metrics.AddAspNetCoreInstrumentation()
                    .AddHttpClientInstrumentation()
                    .AddMeter(OutboxTelemetry.SourceName);
                if (export)
                    metrics.AddOtlpExporter();
            });

        return builder;
    }
}
