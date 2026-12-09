using System.Diagnostics;
using OpenTelemetry.Metrics;
using OpenTelemetry.Resources;
using OpenTelemetry.Trace;

namespace FinancialIQ.Api.Observability;

// OpenTelemetry (Phase 6, ADR-0010), set up like the Edge Gateway's (services/edge-gateway/.../Observability/Telemetry.cs).
// Spans: every request (the gateway's/Finance's traceparent makes it part of their trace), outgoing HTTP, every SQL
// command (usp_SaveIqResult, fn_IqTrend ...), and the Kafka consume/produce spans of the Faz 4 messaging (KafkaSource).
// Nothing leaves the process unless OTEL_EXPORTER_OTLP_ENDPOINT is set (docker-compose sets it to the collector; the
// exporter reads OTEL_EXPORTER_OTLP_PROTOCOL from the environment too). Locally and in the tests nothing changes.
public static class Telemetry
{
    // the manual Kafka spans (KafkaConsumerService, OutboxPublisherService)
    public const string KafkaSourceName = "FinancialIQ.Kafka";
    public static readonly ActivitySource KafkaSource = new(KafkaSourceName);

    public static WebApplicationBuilder AddTelemetry(this WebApplicationBuilder builder, string serviceName)
    {
        var export = !string.IsNullOrWhiteSpace(builder.Configuration["OTEL_EXPORTER_OTLP_ENDPOINT"]);

        builder.Services.AddOpenTelemetry()
            .ConfigureResource(resource => resource.AddService(builder.Configuration["OTEL_SERVICE_NAME"] ?? serviceName))
            .WithTracing(tracing =>
            {
                tracing
                    // health checks would bury the real requests
                    .AddAspNetCoreInstrumentation(options =>
                        options.Filter = context => !context.Request.Path.StartsWithSegments("/health"))
                    .AddHttpClientInstrumentation()
                    // EF Core runs every query through Microsoft.Data.SqlClient, so this also covers EF
                    .AddSqlClientInstrumentation()
                    .AddSource(KafkaSourceName);
                if (export)
                    tracing.AddOtlpExporter();
            })
            .WithMetrics(metrics =>
            {
                metrics.AddAspNetCoreInstrumentation()
                    .AddHttpClientInstrumentation();
                if (export)
                    metrics.AddOtlpExporter();
            });

        return builder;
    }
}
