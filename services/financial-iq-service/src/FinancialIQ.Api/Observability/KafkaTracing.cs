using System.Diagnostics;
using System.Text;
using Confluent.Kafka;
using FinancialIQ.Api.Domain.Events;
using OpenTelemetry;
using OpenTelemetry.Context.Propagation;

namespace FinancialIQ.Api.Observability;

// Manual spans for Kafka (Confluent.Kafka has no OpenTelemetry instrumentation of its own). Each span carries the
// envelope's correlation_id and event_id, and the W3C trace context travels in the message headers (traceparent), so
// a consumer that reads it continues the producer's trace. Tag names follow the OpenTelemetry messaging conventions.
public static class KafkaTracing
{
    private static readonly TextMapPropagator Propagator = Propagators.DefaultTextMapPropagator;

    // "<topic> publish" span for one outbox row; the trace context is written into the message headers
    public static Activity? StartPublish(string topic, Message<string, string> message)
    {
        var activity = Telemetry.KafkaSource.StartActivity($"{topic} publish", ActivityKind.Producer);
        Tag(activity, topic, message);
        if (activity != null)
        {
            message.Headers ??= new Headers();
            Propagator.Inject(new PropagationContext(activity.Context, Baggage.Current), message.Headers,
                static (headers, key, value) =>
                {
                    headers.Remove(key);
                    headers.Add(key, Encoding.UTF8.GetBytes(value));
                });
        }
        return activity;
    }

    // "<topic> process" span for one consumed message, child of the producer's span when the headers carry one
    public static Activity? StartProcess(ConsumeResult<string, string> result)
    {
        var parent = Propagator.Extract(default, result.Message.Headers,
            static (headers, key) => headers != null && headers.TryGetLastBytes(key, out var bytes)
                ? [Encoding.UTF8.GetString(bytes)]
                : []);

        var activity = Telemetry.KafkaSource.StartActivity($"{result.Topic} process", ActivityKind.Consumer, parent.ActivityContext);
        Tag(activity, result.Topic, result.Message);
        activity?.SetTag("messaging.kafka.message.offset", result.Offset.Value);
        activity?.SetTag("messaging.destination.partition.id", result.Partition.Value.ToString());
        return activity;
    }

    private static void Tag(Activity? activity, string topic, Message<string, string> message)
    {
        if (activity == null) return;
        activity.SetTag("messaging.system", "kafka");
        activity.SetTag("messaging.destination.name", topic);
        activity.SetTag("messaging.kafka.message.key", message.Key);

        // the ids from the envelope; a message that is not an envelope (poison) simply has none
        var envelope = EventEnvelope.TryParse(message.Value);
        if (envelope == null) return;
        activity.SetTag("messaging.message.id", envelope.EventId.ToString());
        activity.SetTag("correlation_id", envelope.CorrelationId);
        activity.SetTag("event_type", envelope.EventType);
    }
}
