using FinanceProfile.Api.Domain.Entities;
using FinanceProfile.Api.Infrastructure.Messaging;
using Microsoft.Extensions.Logging.Abstractions;

namespace FinanceProfile.Tests.Outbox;

// the publishing side: order, marking, backoff, per-user order while a row waits, dead-lettering, broker outages
public class OutboxPublisherTests
{
    private readonly string _db = Guid.NewGuid().ToString();
    private readonly ManualClock _clock = new();
    private readonly FakeProducer _producer = new();

    private async Task<OutboxRound> RoundAsync(int maxAttempts = 3)
    {
        await using var context = OutboxTestSupport.Database(_db);
        var publisher = new OutboxPublisher(context, _producer, OutboxTestSupport.Kafka(maxAttempts: maxAttempts), _clock,
            NullLogger<OutboxPublisher>.Instance);
        return await publisher.PublishPendingAsync(CancellationToken.None);
    }

    private async Task AddAsync(params string[] users)
    {
        await using var context = OutboxTestSupport.Database(_db);
        foreach (var user in users)
            context.OutboxMessages.Add(new OutboxMessage
            {
                EventId = Guid.NewGuid(),
                EventType = "finance.profile.updated.v1",
                AggregateKey = user,
                CorrelationId = "req-" + user,
                Payload = $$"""{"userId":"{{user}}"}""",
                OccurredAt = _clock.Now
            });
        await context.SaveChangesAsync();
    }

    private List<OutboxMessage> Rows()
    {
        using var context = OutboxTestSupport.Database(_db);
        return context.OutboxMessages.OrderBy(m => m.Id).ToList();
    }

    [Fact]
    public async Task PublishesOldestFirst_ToTheEventTypeTopic_KeyedByUser_AndMarksThem()
    {
        await AddAsync("a", "b", "a");

        var round = await RoundAsync();

        Assert.Equal(3, round.Published);
        Assert.Equal(["a", "b", "a"], _producer.Sent.Select(s => s.Key).ToArray());
        Assert.All(_producer.Sent, s => Assert.Equal("finance.profile.updated.v1", s.Topic));
        Assert.All(Rows(), r => Assert.Equal(_clock.Now, r.PublishedAt));
        Assert.Equal(0, (await RoundAsync()).Published);
    }

    [Fact]
    public async Task HeadersRepeatTheEnvelopeIds()
    {
        await AddAsync("a");

        await RoundAsync();

        var sent = Assert.Single(_producer.Sent);
        var row = Assert.Single(Rows());
        Assert.Equal(row.EventId.ToString(), sent.Headers["event_id"]);
        Assert.Equal("finance.profile.updated.v1", sent.Headers["event_type"]);
        Assert.Equal("req-a", sent.Headers["correlation_id"]);
        Assert.Contains("\"event_id\"", sent.Value);
    }

    [Fact]
    public async Task FailedRow_WaitsWithBackoff_AndHoldsBackTheSameUsersLaterRows_ButNotOthers()
    {
        await AddAsync("a", "a", "b");
        _producer.FailNext(1);

        var round = await RoundAsync();

        Assert.Equal(1, round.Published);
        Assert.Equal(["b"], _producer.Sent.Select(s => s.Key).ToArray());
        var rows = Rows();
        Assert.Equal(1, rows[0].Attempts);
        Assert.Equal(_clock.Now.AddSeconds(1), rows[0].NextAttemptAt);
        Assert.NotNull(rows[0].LastError);
        Assert.Null(rows[1].PublishedAt);

        // still inside the backoff: nothing for "a"
        await RoundAsync();
        Assert.Single(_producer.Sent);

        _clock.Advance(TimeSpan.FromSeconds(1));
        await RoundAsync();
        Assert.Equal(["b", "a", "a"], _producer.Sent.Select(s => s.Key).ToArray());
        Assert.All(Rows(), r => Assert.NotNull(r.PublishedAt));
        Assert.Null(Rows()[0].LastError);
    }

    [Fact]
    public async Task AfterMaxAttempts_RowIsDeadLettered_AndCopiedToTheDlqTopic()
    {
        await AddAsync("a");
        _producer.FailTopic("finance.profile.updated.v1");

        for (var attempt = 0; attempt < 3; attempt++)
        {
            await RoundAsync(maxAttempts: 3);
            _clock.Advance(TimeSpan.FromMinutes(10));
        }

        var row = Assert.Single(Rows());
        Assert.Equal(3, row.Attempts);
        Assert.NotNull(row.DeadLetteredAt);
        Assert.Null(row.PublishedAt);
        var dlq = Assert.Single(_producer.Sent);
        Assert.Equal("finance.profile.updated.v1.dlq", dlq.Topic);
        Assert.Equal("a", dlq.Key);
        Assert.False(string.IsNullOrEmpty(dlq.Headers["error"]));

        // a dead row no longer blocks the user's next events
        await AddAsync("a");
        _producer.FailTopic(null);
        Assert.Equal(1, (await RoundAsync()).Published);
    }

    [Fact]
    public async Task BrokerOutage_StopsTheRound_WithoutUsingUpAttempts()
    {
        await AddAsync("a", "b");
        _producer.Unavailable = true;

        var round = await RoundAsync(maxAttempts: 1);

        Assert.True(round.BrokerUnavailable);
        Assert.Equal(0, round.Published);
        var rows = Rows();
        Assert.All(rows, r => Assert.Equal(0, r.Attempts));
        Assert.All(rows, r => Assert.Null(r.DeadLetteredAt));
        Assert.NotNull(rows[0].LastError);

        _producer.Unavailable = false;
        Assert.Equal(2, (await RoundAsync(maxAttempts: 1)).Published);
    }

    [Theory]
    [InlineData(1, 1)]
    [InlineData(2, 2)]
    [InlineData(4, 8)]
    [InlineData(9, 256)]
    [InlineData(10, 300)]
    [InlineData(30, 300)]
    public void RetryDelay_DoublesUpToTheCap(int attempts, int seconds)
    {
        using var context = OutboxTestSupport.Database(_db);
        var publisher = new OutboxPublisher(context, _producer, OutboxTestSupport.Kafka(), _clock, NullLogger<OutboxPublisher>.Instance);

        Assert.Equal(TimeSpan.FromSeconds(seconds), publisher.RetryDelay(attempts));
    }

    private sealed class FakeProducer : IEventProducer
    {
        private int _failures;
        private string? _failingTopic;

        public List<(string Topic, string Key, string Value, IReadOnlyDictionary<string, string> Headers)> Sent { get; } = new();
        public bool Unavailable { get; set; }

        public void FailNext(int count) => _failures = count;
        public void FailTopic(string? topic) => _failingTopic = topic;

        public Task ProduceAsync(string topic, string key, string value, IReadOnlyDictionary<string, string> headers,
            CancellationToken cancellationToken)
        {
            if (Unavailable)
                throw new EventPublishException("Local_MsgTimedOut: broker down", brokerUnavailable: true);
            if (_failures > 0 || topic == _failingTopic)
            {
                _failures = Math.Max(0, _failures - 1);
                throw new EventPublishException("MsgSizeTooLarge: too big", brokerUnavailable: false);
            }
            Sent.Add((topic, key, value, new Dictionary<string, string>(headers)));
            return Task.CompletedTask;
        }
    }
}
