namespace FinancialIQ.Api.Infrastructure.Messaging;

// "Kafka" section. Off by default: with Enabled = false nothing below is used, no consumer or publisher runs and
// the service behaves exactly as before Faz 4 (REST only)
public sealed class KafkaOptions
{
    public const string SectionName = "Kafka";

    public bool Enabled { get; set; }
    public string BootstrapServers { get; set; } = "localhost:9092";
    public string GroupId { get; set; } = "financial-iq-service";
    // how often the outbox publisher looks for unsent rows, and how many it sends per round
    public int OutboxPollMilliseconds { get; set; } = 1000;
    public int OutboxBatchSize { get; set; } = 50;
    // wait before a message whose handling failed for a technical reason (database down) is tried again
    public int RetryDelayMilliseconds { get; set; } = 5000;
}
