namespace FinanceProfile.Api.Infrastructure.Messaging;

// sends one message and returns once the broker has acknowledged it (acks=all); throws EventPublishException otherwise
public interface IEventProducer
{
    Task ProduceAsync(string topic, string key, string value, IReadOnlyDictionary<string, string> headers,
        CancellationToken cancellationToken);
}

// BrokerUnavailable = the broker (or the topic) cannot be reached right now: nothing is wrong with the message, so the
// failure does not count towards dead-lettering. Anything else is the message's own failure
public class EventPublishException : Exception
{
    public EventPublishException(string message, bool brokerUnavailable, Exception? inner = null) : base(message, inner)
        => BrokerUnavailable = brokerUnavailable;

    public bool BrokerUnavailable { get; }
}
