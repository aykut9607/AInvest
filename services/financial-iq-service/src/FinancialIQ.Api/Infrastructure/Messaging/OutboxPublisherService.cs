using System.Diagnostics;
using Confluent.Kafka;
using FinancialIQ.Api.Infrastructure.Abstract;
using FinancialIQ.Api.Observability;
using Microsoft.Extensions.Options;

namespace FinancialIQ.Api.Infrastructure.Messaging;

// Sends the outbox rows (financial-iq.calculated.v1, financial-iq.invalidated.v1) to Kafka in id order and marks
// them sent (only when Kafka:Enabled). A row is marked only after the broker acknowledged it (acks=all), so a crash
// between "sent" and "marked" sends it again: at-least-once, the consumers dedupe on event_id.
public sealed class OutboxPublisherService : BackgroundService
{
    private readonly IServiceScopeFactory _scopes;
    private readonly KafkaOptions _options;
    private readonly ILogger<OutboxPublisherService> _logger;

    public OutboxPublisherService(IServiceScopeFactory scopes, IOptions<KafkaOptions> options, ILogger<OutboxPublisherService> logger)
    {
        _scopes = scopes;
        _options = options.Value;
        _logger = logger;
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        var config = new ProducerConfig
        {
            BootstrapServers = _options.BootstrapServers,
            Acks = Acks.All,
            // no duplicates from the producer's own retries, and the order per partition is kept
            EnableIdempotence = true,
            MessageTimeoutMs = 10000
        };
        using var producer = new ProducerBuilder<string, string>(config)
            .SetErrorHandler((_, error) => _logger.LogWarning("Kafka producer error: {Reason}", error.Reason))
            .Build();

        while (!stoppingToken.IsCancellationRequested)
        {
            var sent = 0;
            try
            {
                sent = await PublishBatchAsync(producer, stoppingToken);
            }
            catch (Exception ex) when (!stoppingToken.IsCancellationRequested)
            {
                // database down: try again next round
                _logger.LogError(ex, "Outbox round failed");
            }

            // a full batch means there may be more waiting: go again at once
            if (sent < _options.OutboxBatchSize)
            {
                try
                {
                    await Task.Delay(_options.OutboxPollMilliseconds, stoppingToken);
                }
                catch (OperationCanceledException)
                {
                    break;
                }
            }
        }

        producer.Flush(TimeSpan.FromSeconds(5));
    }

    // one round; returns how many rows were sent
    private async Task<int> PublishBatchAsync(IProducer<string, string> producer, CancellationToken stoppingToken)
    {
        using var scope = _scopes.CreateScope();
        var dal = scope.ServiceProvider.GetRequiredService<IIqEventDal>();

        var pending = await dal.GetUnpublishedAsync(_options.OutboxBatchSize);
        var sent = 0;
        foreach (var row in pending)
        {
            var message = new Message<string, string> { Key = row.MessageKey, Value = row.Payload };
            using var activity = KafkaTracing.StartPublish(row.EventType, message);
            try
            {
                await producer.ProduceAsync(row.EventType, message, stoppingToken);
            }
            catch (ProduceException<string, string> ex)
            {
                activity?.SetStatus(ActivityStatusCode.Error, ex.Error.Reason);
                // stop the round here: sending the next rows first would break the order of this user's events
                _logger.LogWarning("Outbox row {Id} ({EventType}) not sent: {Reason}", row.Id, row.EventType, ex.Error.Reason);
                await dal.MarkFailedAsync(row.Id, ex.Error.Reason);
                break;
            }

            await dal.MarkPublishedAsync(row.Id);
            sent++;
        }

        return sent;
    }
}
