using System.Diagnostics;
using Confluent.Kafka;
using FinancialIQ.Api.Application.Concrete;
using FinancialIQ.Api.Domain.Events;
using FinancialIQ.Api.Observability;
using Microsoft.Extensions.Options;

namespace FinancialIQ.Api.Infrastructure.Messaging;

// Consumes finance.profile.updated.v1, ai.insight.generated.v1 and ai.insight.failed.v1 (only when Kafka:Enabled).
// At-least-once: auto commit is off and an offset is committed only AFTER the database transaction of its message
// committed (or the message was a duplicate / poison). A crash in between redelivers the message, and the
// processed_events row written in that same transaction turns the redelivery into a no-op.
public sealed class KafkaConsumerService : BackgroundService
{
    private readonly IServiceScopeFactory _scopes;
    private readonly KafkaOptions _options;
    private readonly ILogger<KafkaConsumerService> _logger;

    public KafkaConsumerService(IServiceScopeFactory scopes, IOptions<KafkaOptions> options, ILogger<KafkaConsumerService> logger)
    {
        _scopes = scopes;
        _options = options.Value;
        _logger = logger;
    }

    // Consume() blocks, so the loop runs on its own thread instead of holding up the host's startup
    protected override Task ExecuteAsync(CancellationToken stoppingToken)
        => Task.Factory.StartNew(() => RunAsync(stoppingToken), stoppingToken,
            TaskCreationOptions.LongRunning, TaskScheduler.Default).Unwrap();

    private async Task RunAsync(CancellationToken stoppingToken)
    {
        var config = new ConsumerConfig
        {
            BootstrapServers = _options.BootstrapServers,
            GroupId = _options.GroupId,
            EnableAutoCommit = false,
            // a new consumer group starts at the oldest message, so nothing published before the first start is lost
            AutoOffsetReset = AutoOffsetReset.Earliest,
            AllowAutoCreateTopics = true
        };

        using var consumer = new ConsumerBuilder<string, string>(config)
            .SetErrorHandler((_, error) => _logger.LogWarning("Kafka consumer error: {Reason}", error.Reason))
            .Build();
        consumer.Subscribe(EventTypes.Consumed);
        _logger.LogInformation("Kafka consumer subscribed to {Topics}", string.Join(", ", EventTypes.Consumed));

        try
        {
            while (!stoppingToken.IsCancellationRequested)
            {
                ConsumeResult<string, string>? message;
                try
                {
                    message = consumer.Consume(stoppingToken);
                }
                catch (ConsumeException ex) when (ex.ConsumerRecord != null && ex.Error.Code is ErrorCode.Local_KeyDeserialization or ErrorCode.Local_ValueDeserialization)
                {
                    // bytes that are not text: poison, step over it
                    _logger.LogWarning(ex, "Undecodable message on {Topic} at {Offset} skipped", ex.ConsumerRecord.Topic, ex.ConsumerRecord.TopicPartitionOffset);
                    consumer.Commit([new TopicPartitionOffset(ex.ConsumerRecord.TopicPartition, ex.ConsumerRecord.Offset + 1)]);
                    continue;
                }
                catch (ConsumeException ex)
                {
                    // e.g. a topic that does not exist yet: not fatal, librdkafka keeps trying
                    _logger.LogWarning("Kafka consume error: {Reason}", ex.Error.Reason);
                    await Task.Delay(_options.RetryDelayMilliseconds, stoppingToken);
                    continue;
                }

                if (message?.Message == null) continue;

                if (await HandleAsync(message, stoppingToken))
                {
                    consumer.Commit(message);
                }
                else
                {
                    // technical failure: go back to this offset and try the same message again after a pause, so a
                    // later message's commit can never skip it
                    consumer.Seek(message.TopicPartitionOffset);
                    await Task.Delay(_options.RetryDelayMilliseconds, stoppingToken);
                }
            }
        }
        catch (OperationCanceledException) when (stoppingToken.IsCancellationRequested)
        {
            // shutting down
        }
        finally
        {
            consumer.Close();
        }
    }

    // true = done with this message (commit its offset), false = try again
    private async Task<bool> HandleAsync(ConsumeResult<string, string> message, CancellationToken stoppingToken)
    {
        // one span per message: the SQL spans of its transaction become its children
        using var activity = KafkaTracing.StartProcess(message);
        try
        {
            using var scope = _scopes.CreateScope();
            var handler = scope.ServiceProvider.GetRequiredService<IqEventHandler>();
            var outcome = await handler.HandleAsync(message.Topic, message.Message.Value);
            activity?.SetTag("financial_iq.outcome", outcome.ToString());
            _logger.LogDebug("{Topic} {Offset}: {Outcome}", message.Topic, message.TopicPartitionOffset, outcome);
            return true;
        }
        catch (Exception ex) when (!stoppingToken.IsCancellationRequested)
        {
            activity?.SetStatus(ActivityStatusCode.Error, ex.Message);
            // never let one message kill the loop; the transaction was rolled back, nothing half-written
            _logger.LogError(ex, "Handling {Topic} {Offset} failed; it will be retried", message.Topic, message.TopicPartitionOffset);
            return false;
        }
    }
}
