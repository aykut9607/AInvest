using Microsoft.Extensions.Options;

namespace FinanceProfile.Api.Infrastructure.Messaging;

// the outbox worker: runs OutboxPublisher in a loop (only registered with Kafka:Enabled=true).
// Empty outbox -> waits PollIntervalMs; a full batch -> goes on at once; Kafka or the database down -> waits longer
// each time (exponential, at most MaxRetryDelayMs) so a long outage does not flood the logs
public class OutboxPublisherService : BackgroundService
{
    private readonly IServiceScopeFactory _scopes;
    private readonly OutboxOptions _options;
    private readonly ILogger<OutboxPublisherService> _logger;

    public OutboxPublisherService(IServiceScopeFactory scopes, IOptions<KafkaOptions> options, ILogger<OutboxPublisherService> logger)
    {
        _scopes = scopes;
        _options = options.Value.Outbox;
        _logger = logger;
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        var poll = TimeSpan.FromMilliseconds(_options.PollIntervalMs);
        var maxBackoff = TimeSpan.FromMilliseconds(Math.Max(_options.MaxRetryDelayMs, _options.PollIntervalMs));
        var backoff = poll;
        while (!stoppingToken.IsCancellationRequested)
        {
            TimeSpan wait;
            try
            {
                await using var scope = _scopes.CreateAsyncScope();
                var publisher = scope.ServiceProvider.GetRequiredService<OutboxPublisher>();
                var round = await publisher.PublishPendingAsync(stoppingToken);
                if (round.BrokerUnavailable)
                {
                    wait = backoff;
                    backoff = Min(backoff * 2, maxBackoff);
                }
                else
                {
                    backoff = poll;
                    // a full batch was sent: there may be more right behind it
                    if (round.Published > 0 && round.Read >= _options.BatchSize)
                        continue;
                    wait = poll;
                }
            }
            catch (OperationCanceledException) when (stoppingToken.IsCancellationRequested)
            {
                break;
            }
            catch (Exception error)
            {
                // e.g. the database is down; the rows are safe, try again later
                _logger.LogError(error, "Outbox round failed");
                wait = backoff;
                backoff = Min(backoff * 2, maxBackoff);
            }

            try
            {
                await Task.Delay(wait, stoppingToken);
            }
            catch (OperationCanceledException)
            {
                break;
            }
        }
    }

    private static TimeSpan Min(TimeSpan a, TimeSpan b) => a < b ? a : b;
}
