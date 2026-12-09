using System.Diagnostics;
using System.Diagnostics.Metrics;
using FinanceProfile.Api.Domain.Entities;

namespace FinanceProfile.Api.Infrastructure.Messaging;

// the outbox's own span and counters (registered in Observability/Telemetry.cs). Without OpenTelemetry configured
// nobody listens and StartActivity returns null, so this costs nothing
public static class OutboxTelemetry
{
    public const string SourceName = "FinanceProfile.Outbox";

    private static readonly ActivitySource Source = new(SourceName);
    private static readonly Meter Meter = new(SourceName);

    public static readonly Counter<long> Published = Meter.CreateCounter<long>("outbox.published", description: "Events acknowledged by Kafka");
    public static readonly Counter<long> Failed = Meter.CreateCounter<long>("outbox.failed", description: "Failed publish attempts (broker outages included)");
    public static readonly Counter<long> DeadLettered = Meter.CreateCounter<long>("outbox.dead_lettered", description: "Events that gave up after MaxAttempts");

    // one producer span per event, named and tagged after the OpenTelemetry messaging conventions; correlation.id is
    // the attribute the dashboards and Tempo searches use for the whole request chain
    public static Activity? StartPublish(OutboxMessage message)
    {
        var activity = Source.StartActivity($"send {message.EventType}", ActivityKind.Producer);
        activity?.SetTag("messaging.system", "kafka");
        activity?.SetTag("messaging.operation.type", "send");
        activity?.SetTag("messaging.destination.name", message.EventType);
        activity?.SetTag("messaging.message.id", message.EventId.ToString());
        activity?.SetTag("messaging.kafka.message.key", message.AggregateKey);
        activity?.SetTag("correlation.id", message.CorrelationId);
        activity?.SetTag("outbox.attempts", message.Attempts);
        return activity;
    }

    public static KeyValuePair<string, object?> Topic(OutboxMessage message) => new("messaging.destination.name", message.EventType);
}
