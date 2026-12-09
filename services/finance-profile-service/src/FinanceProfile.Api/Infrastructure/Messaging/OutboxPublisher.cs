using FinanceProfile.Api.Domain.Entities;
using FinanceProfile.Api.Infrastructure.EntityFramework;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Options;
using OpenTelemetry;

namespace FinanceProfile.Api.Infrastructure.Messaging;

// one round of the outbox worker: publishes the oldest unpublished rows in order and records the outcome per row.
// Delivery is at least once (a crash between the broker's ack and the UPDATE republishes that one row; consumers
// skip it by event_id). Meant for a single running instance: two instances would both publish the same rows
// (still correct, only duplicated) - a lease (FOR UPDATE SKIP LOCKED) would be needed before scaling out.
public class OutboxPublisher
{
    private readonly FinanceDbContext _db;
    private readonly IEventProducer _producer;
    private readonly OutboxOptions _options;
    private readonly TimeProvider _clock;
    private readonly ILogger<OutboxPublisher> _logger;

    public OutboxPublisher(FinanceDbContext db, IEventProducer producer, IOptions<KafkaOptions> options,
        TimeProvider clock, ILogger<OutboxPublisher> logger)
    {
        _db = db;
        _producer = producer;
        _options = options.Value.Outbox;
        _clock = clock;
        _logger = logger;
    }

    public async Task<OutboxRound> PublishPendingAsync(CancellationToken cancellationToken)
    {
        List<OutboxMessage> pending;
        // the idle poll runs every PollIntervalMs: without this every poll would be a trace of its own in Tempo
        using (SuppressInstrumentationScope.Begin())
            pending = await _db.OutboxMessages
                .Where(m => m.PublishedAt == null && m.DeadLetteredAt == null)
                .OrderBy(m => m.Id)
                .Take(_options.BatchSize)
                .ToListAsync(cancellationToken);

        // a user whose older row is waiting (backoff) must not get a newer event first: per-user order is the
        // contract (message key = user_id), so all later rows of that user wait too
        var waitingUsers = new HashSet<string>();
        var published = 0;
        foreach (var message in pending)
        {
            var now = _clock.GetUtcNow().UtcDateTime;
            if (waitingUsers.Contains(message.AggregateKey))
                continue;
            if (message.NextAttemptAt > now)
            {
                waitingUsers.Add(message.AggregateKey);
                continue;
            }

            var envelope = EventEnvelope.Serialize(message);
            // the span covers the send and the UPDATE that marks the row
            using var span = OutboxTelemetry.StartPublish(message);
            var headers = Headers(message);
            // a consumer that reads traceparent continues this trace (W3C trace context, like HTTP)
            if (span != null)
                headers["traceparent"] = span.Id!;
            try
            {
                await _producer.ProduceAsync(message.EventType, message.AggregateKey, envelope, headers, cancellationToken);
                message.PublishedAt = _clock.GetUtcNow().UtcDateTime;
                message.NextAttemptAt = null;
                message.LastError = null;
                published++;
                OutboxTelemetry.Published.Add(1, OutboxTelemetry.Topic(message));
            }
            catch (EventPublishException error) when (error.BrokerUnavailable)
            {
                span?.SetStatus(System.Diagnostics.ActivityStatusCode.Error, error.Message);
                OutboxTelemetry.Failed.Add(1, OutboxTelemetry.Topic(message));
                // the broker is down: every other row would fail the same way, so the round stops here and the
                // worker waits longer (OutboxPublisherService). Not the row's fault, so attempts stay as they are
                message.LastError = Trim(error.Message);
                await _db.SaveChangesAsync(cancellationToken);
                _logger.LogWarning("Outbox: Kafka unavailable ({Error}); {Count} event(s) wait", error.Message, pending.Count - published);
                return new OutboxRound(published, pending.Count, BrokerUnavailable: true);
            }
            catch (Exception error) when (error is not OperationCanceledException)
            {
                span?.SetStatus(System.Diagnostics.ActivityStatusCode.Error, error.Message);
                OutboxTelemetry.Failed.Add(1, OutboxTelemetry.Topic(message));
                message.Attempts++;
                message.LastError = Trim(error.Message);
                if (message.Attempts >= _options.MaxAttempts)
                {
                    message.DeadLetteredAt = now;
                    OutboxTelemetry.DeadLettered.Add(1, OutboxTelemetry.Topic(message));
                    _logger.LogError(error, "Outbox: event {EventId} ({EventType}) dead-lettered after {Attempts} attempts",
                        message.EventId, message.EventType, message.Attempts);
                    await CopyToDeadLetterTopicAsync(message, envelope, cancellationToken);
                }
                else
                {
                    message.NextAttemptAt = now + RetryDelay(message.Attempts);
                    waitingUsers.Add(message.AggregateKey);
                    _logger.LogWarning("Outbox: event {EventId} failed (attempt {Attempts}), next try at {NextAttemptAt:o}",
                        message.EventId, message.Attempts, message.NextAttemptAt);
                }
            }
            // saved row by row: a crash later in the round republishes at most the row in flight
            await _db.SaveChangesAsync(cancellationToken);
        }
        return new OutboxRound(published, pending.Count, BrokerUnavailable: false);
    }

    //example lets say base 1 s, max 300 s: attempt 1 -> 1 s, 2 -> 2 s, 3 -> 4 s, ... 9 -> 256 s, 10 -> 300 s
    public TimeSpan RetryDelay(int attempts)
    {
        var delay = _options.BaseRetryDelayMs * Math.Pow(2, Math.Max(0, attempts - 1));
        return TimeSpan.FromMilliseconds(Math.Min(delay, _options.MaxRetryDelayMs));
    }

    private async Task CopyToDeadLetterTopicAsync(OutboxMessage message, string envelope, CancellationToken cancellationToken)
    {
        var headers = new Dictionary<string, string>(Headers(message)) { ["error"] = message.LastError ?? "" };
        try
        {
            await _producer.ProduceAsync(message.EventType + _options.DeadLetterSuffix, message.AggregateKey, envelope,
                headers, cancellationToken);
        }
        catch (Exception error) when (error is not OperationCanceledException)
        {
            // the row itself keeps dead_lettered_at and last_error, so nothing is lost when the copy fails
            _logger.LogWarning("Outbox: could not copy event {EventId} to the dead-letter topic: {Error}", message.EventId, error.Message);
        }
    }

    private static Dictionary<string, string> Headers(OutboxMessage message) => new()
    {
        ["event_id"] = message.EventId.ToString(),
        ["event_type"] = message.EventType,
        ["correlation_id"] = message.CorrelationId
    };

    private static string Trim(string error)
        => error.Length <= OutboxMessage.LastErrorMaxLength ? error : error[..OutboxMessage.LastErrorMaxLength];
}

// Read = rows looked at; Published = sent; BrokerUnavailable = the round stopped because Kafka is not reachable
public record OutboxRound(int Published, int Read, bool BrokerUnavailable);
