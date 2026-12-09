namespace FinanceProfile.Api.Infrastructure.Messaging;

// "Kafka" section of the configuration. Everything is off by default: without Kafka:Enabled=true no outbox row is
// written, no producer is created and no background worker runs (the service behaves exactly as before Faz 4)
public class KafkaOptions
{
    public const string SectionName = "Kafka";

    public bool Enabled { get; set; }
    public string BootstrapServers { get; set; } = "localhost:9092";
    public OutboxOptions Outbox { get; set; } = new();
}

public class OutboxOptions
{
    // how often the worker looks for new rows when the outbox is empty
    public int PollIntervalMs { get; set; } = 1000;
    // rows read per round (oldest first)
    public int BatchSize { get; set; } = 100;
    // failed attempts after which a row is dead-lettered (broker outages do not count, see OutboxPublisher)
    public int MaxAttempts { get; set; } = 10;
    // backoff after the n-th failure: base * 2^(n-1), at most max
    //example lets say base 1 s -> 1 s, 2 s, 4 s, 8 s ... capped at 5 min
    public int BaseRetryDelayMs { get; set; } = 1000;
    public int MaxRetryDelayMs { get; set; } = 300_000;
    // how long the producer keeps trying one message before reporting a failure (librdkafka message.timeout.ms)
    public int MessageTimeoutMs { get; set; } = 15_000;
    // a dead-lettered row is also copied to <topic><suffix> (best effort; the row's dead_lettered_at is the record)
    public string DeadLetterSuffix { get; set; } = ".dlq";
}
