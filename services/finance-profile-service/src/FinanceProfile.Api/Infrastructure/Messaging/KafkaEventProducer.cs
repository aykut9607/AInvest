using System.Text;
using Confluent.Kafka;
using Microsoft.Extensions.Options;

namespace FinanceProfile.Api.Infrastructure.Messaging;

// Confluent.Kafka producer, one per process (it is thread-safe and keeps the broker connections open)
public sealed class KafkaEventProducer : IEventProducer, IDisposable
{
    // errors that say "the broker or the topic is not reachable now", not "this message is bad"
    private static readonly HashSet<ErrorCode> UnavailableCodes =
    [
        ErrorCode.Local_MsgTimedOut, ErrorCode.Local_Transport, ErrorCode.Local_AllBrokersDown,
        ErrorCode.Local_TimedOut, ErrorCode.Local_UnknownTopic, ErrorCode.Local_UnknownPartition,
        ErrorCode.UnknownTopicOrPart, ErrorCode.LeaderNotAvailable, ErrorCode.NotLeaderForPartition,
        ErrorCode.RequestTimedOut, ErrorCode.NetworkException, ErrorCode.NotEnoughReplicas,
        ErrorCode.NotEnoughReplicasAfterAppend, ErrorCode.BrokerNotAvailable
    ];

    private readonly IProducer<string, string> _producer;

    public KafkaEventProducer(IOptions<KafkaOptions> options, ILogger<KafkaEventProducer> logger)
    {
        var kafka = options.Value;
        var config = new ProducerConfig
        {
            BootstrapServers = kafka.BootstrapServers,
            ClientId = "finance-profile-service",
            // idempotent producer: the broker drops the duplicates of its own retries and keeps the order
            // (implies acks=all, max.in.flight <= 5, retries > 0; set explicitly to document it)
            EnableIdempotence = true,
            Acks = Acks.All,
            MaxInFlight = 5,
            MessageTimeoutMs = kafka.Outbox.MessageTimeoutMs,
            RequestTimeoutMs = Math.Min(5000, kafka.Outbox.MessageTimeoutMs),
            LingerMs = 5
        };
        _producer = new ProducerBuilder<string, string>(config)
            // librdkafka logs to stderr by default; route it to the service's logger instead
            .SetLogHandler((_, message) => logger.Log(ToLogLevel(message.Level), "kafka: {Message}", message.Message))
            .SetErrorHandler((_, error) => logger.LogWarning("kafka error {Code}: {Reason}", error.Code, error.Reason))
            .Build();
    }

    public async Task ProduceAsync(string topic, string key, string value, IReadOnlyDictionary<string, string> headers,
        CancellationToken cancellationToken)
    {
        var message = new Message<string, string> { Key = key, Value = value, Headers = new Headers() };
        foreach (var (name, header) in headers)
            message.Headers.Add(name, Encoding.UTF8.GetBytes(header));
        try
        {
            await _producer.ProduceAsync(topic, message, cancellationToken);
        }
        catch (ProduceException<string, string> error)
        {
            throw new EventPublishException($"{error.Error.Code}: {error.Error.Reason}",
                UnavailableCodes.Contains(error.Error.Code), error);
        }
        catch (KafkaException error)
        {
            throw new EventPublishException($"{error.Error.Code}: {error.Error.Reason}",
                UnavailableCodes.Contains(error.Error.Code), error);
        }
    }

    public void Dispose()
    {
        // send what is still buffered before the process ends
        _producer.Flush(TimeSpan.FromSeconds(5));
        _producer.Dispose();
    }

    private static LogLevel ToLogLevel(SyslogLevel level) => level switch
    {
        SyslogLevel.Emergency or SyslogLevel.Alert or SyslogLevel.Critical => LogLevel.Error,
        // "connection refused" while the broker is down arrives as Error: the outbox keeps the events, so a warning
        SyslogLevel.Error or SyslogLevel.Warning => LogLevel.Warning,
        SyslogLevel.Notice or SyslogLevel.Info => LogLevel.Information,
        _ => LogLevel.Debug
    };
}
