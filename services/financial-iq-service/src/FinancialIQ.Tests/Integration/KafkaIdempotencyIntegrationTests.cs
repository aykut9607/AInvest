using Confluent.Kafka;
using Confluent.Kafka.Admin;
using FinancialIQ.Api.Application.Abstract;
using FinancialIQ.Api.Application.Concrete;
using FinancialIQ.Api.Domain.Entities;
using FinancialIQ.Api.Domain.Events;
using FinancialIQ.Api.Infrastructure.Abstract;
using FinancialIQ.Api.Infrastructure.Caching;
using FinancialIQ.Api.Infrastructure.EntityFramework;
using FinancialIQ.Api.Infrastructure.Messaging;
using Microsoft.Data.SqlClient;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Hosting;
using Microsoft.Extensions.Logging;
using Microsoft.Extensions.Options;
using Testcontainers.Kafka;
using Testcontainers.MsSql;

namespace FinancialIQ.Tests.Integration;

// The real thing, end to end inside the service: SQL Server with every migration (usp_SaveIqResult, processed_events,
// outbox, saga table, the new usp_GetLatestIqResult) and a Kafka broker. The same finance.profile.updated.v1 is sent
// twice; the consumer must score it once (one iq_history row), commit both offsets, and the outbox must publish
// exactly one financial-iq.calculated.v1. Then the AI's answer for that resultVersion completes the saga.
[Trait("Category", "Integration")]
public class KafkaIdempotencyIntegrationTests
{
    // same SQL Server image as docker-compose.yml (usually already pulled); the light native Kafka image
    private const string SqlServerImage = "mcr.microsoft.com/mssql/server:2022-latest";
    private const string KafkaImage = "apache/kafka-native:3.8.0";

    private static readonly TimeSpan Timeout = TimeSpan.FromSeconds(90);

    [IntegrationFact]
    public async Task SameProfileEventTwice_GivesOneHistoryRow_AndOneCalculatedEvent()
    {
        await using var sql = new MsSqlBuilder(SqlServerImage).Build();
        await using var kafka = new KafkaBuilder(KafkaImage).Build();
        await Task.WhenAll(sql.StartAsync(), kafka.StartAsync());

        var connectionString = new SqlConnectionStringBuilder(sql.GetConnectionString()) { InitialCatalog = "financial_iq_it" }.ConnectionString;
        var bootstrap = kafka.GetBootstrapAddress();
        var groupId = $"financial-iq-it-{Guid.NewGuid():N}";

        await using var provider = BuildServices(connectionString, bootstrap, groupId);
        await using (var scope = provider.CreateAsyncScope())
            await scope.ServiceProvider.GetRequiredService<FinancialIqDbContext>().Database.MigrateAsync();

        await CreateTopicsAsync(bootstrap);

        // the same message (same event_id) delivered twice, as a producer retry or a redelivery would do
        const string userId = "it-user-1";
        var message = EventTestRig.ProfileEvent(Guid.NewGuid(), userId);
        using (var producer = new ProducerBuilder<string, string>(new ProducerConfig { BootstrapServers = bootstrap }).Build())
        {
            for (var i = 0; i < 2; i++)
                await producer.ProduceAsync(EventTypes.ProfileUpdated, new Message<string, string> { Key = userId, Value = message });
        }

        var hosted = provider.GetServices<IHostedService>().ToList();
        foreach (var service in hosted) await service.StartAsync(CancellationToken.None);
        try
        {
            // both offsets committed = both deliveries handled
            await WaitUntilAsync(async () => await CommittedOffsetAsync(bootstrap, groupId, EventTypes.ProfileUpdated) >= 2,
                "both profile messages consumed and committed");

            await using (var scope = provider.CreateAsyncScope())
            {
                var db = scope.ServiceProvider.GetRequiredService<FinancialIqDbContext>();
                Assert.Equal(1, await db.IqHistories.CountAsync(h => h.UserId == userId));
                Assert.Equal(1, await db.ProcessedEvents.CountAsync());
                Assert.Equal(AiStatuses.PendingAi, (await db.IqAiStatuses.SingleAsync(s => s.UserId == userId)).AiStatus);
            }

            // the outbox published exactly one financial-iq.calculated.v1
            var calculated = ReadAll(bootstrap, EventTypes.IqCalculated, expectedAtLeast: 1);
            var envelope = EventEnvelope.TryParse(Assert.Single(calculated))!;
            var resultVersion = envelope.Payload.GetProperty("resultVersion").GetInt64();

            // saga: the AI's answer for that version completes it; /latest (the migrated procedure) shows it
            using (var producer = new ProducerBuilder<string, string>(new ProducerConfig { BootstrapServers = bootstrap }).Build())
            {
                await producer.ProduceAsync(EventTypes.AiInsightGenerated, new Message<string, string>
                {
                    Key = userId,
                    Value = EventTestRig.InsightEvent(Guid.NewGuid(), EventTypes.AiInsightGenerated, userId, resultVersion, "Reserve is short.")
                });
            }
            await WaitUntilAsync(async () => await CommittedOffsetAsync(bootstrap, groupId, EventTypes.AiInsightGenerated) >= 1,
                "the insight consumed and committed");

            await using (var scope = provider.CreateAsyncScope())
            {
                var latest = await scope.ServiceProvider.GetRequiredService<IFinancialIqQueryService>().GetLatestAsync(userId);
                Assert.Equal(resultVersion, latest.Data!.ResultVersion);
                Assert.Equal(AiStatuses.Complete, latest.Data.AiStatus);
                Assert.Equal("Reserve is short.", latest.Data.AiExplanation);
            }
        }
        finally
        {
            foreach (var service in hosted) await service.StopAsync(CancellationToken.None);
        }
    }

    // Program.cs's registrations, pointed at the containers
    private static ServiceProvider BuildServices(string connectionString, string bootstrap, string groupId)
    {
        var services = new ServiceCollection();
        services.AddLogging(b => b.SetMinimumLevel(LogLevel.Warning));
        services.AddDbContext<FinancialIqDbContext>(o => o.UseSqlServer(connectionString));
        services.AddScoped<IFinancialIqResultDal, EfFinancialIqResultDal>();
        services.AddScoped<IFinancialIqCommandService, FinancialIqCommandManager>();
        services.AddScoped<IFinancialIqReadDal, EfFinancialIqReadDal>();
        services.AddScoped<IFinancialIqQueryService, FinancialIqQueryManager>();
        services.AddScoped<IIqEventDal, EfIqEventDal>();
        services.AddScoped<IIqSagaService, IqSagaManager>();
        services.AddScoped<IqEventHandler>();
        services.AddSingleton<ILatestResultCache, NoLatestResultCache>();
        services.AddSingleton(Options.Create(new KafkaOptions
        {
            Enabled = true,
            BootstrapServers = bootstrap,
            GroupId = groupId,
            OutboxPollMilliseconds = 200,
            RetryDelayMilliseconds = 500
        }));
        services.AddHostedService<KafkaConsumerService>();
        services.AddHostedService<OutboxPublisherService>();
        return services.BuildServiceProvider();
    }

    private static async Task CreateTopicsAsync(string bootstrap)
    {
        using var admin = new AdminClientBuilder(new AdminClientConfig { BootstrapServers = bootstrap }).Build();
        var topics = EventTypes.Consumed.Append(EventTypes.IqCalculated).Append(EventTypes.IqInvalidated)
            .Select(t => new TopicSpecification { Name = t, NumPartitions = 1, ReplicationFactor = 1 });
        await admin.CreateTopicsAsync(topics);
    }

    private static async Task<long> CommittedOffsetAsync(string bootstrap, string groupId, string topic)
    {
        using var admin = new AdminClientBuilder(new AdminClientConfig { BootstrapServers = bootstrap }).Build();
        var result = await admin.ListConsumerGroupOffsetsAsync(
            [new ConsumerGroupTopicPartitions(groupId, [new TopicPartition(topic, 0)])]);
        var offset = result[0].Partitions[0].Offset;
        return offset.IsSpecial ? 0 : offset.Value;
    }

    // every message on the topic (from the start) once at least `expectedAtLeast` arrived, plus a short grace period
    // in which a duplicate would also have shown up
    private static List<string> ReadAll(string bootstrap, string topic, int expectedAtLeast)
    {
        var config = new ConsumerConfig
        {
            BootstrapServers = bootstrap,
            GroupId = $"reader-{Guid.NewGuid():N}",
            AutoOffsetReset = AutoOffsetReset.Earliest,
            EnableAutoCommit = false
        };
        using var consumer = new ConsumerBuilder<string, string>(config).Build();
        consumer.Assign(new TopicPartitionOffset(topic, 0, Offset.Beginning));

        var values = new List<string>();
        var deadline = DateTime.UtcNow + Timeout;
        DateTime? graceEnd = null;
        while (DateTime.UtcNow < (graceEnd ?? deadline))
        {
            var message = consumer.Consume(TimeSpan.FromMilliseconds(500));
            if (message?.Message != null) values.Add(message.Message.Value);
            if (graceEnd == null && values.Count >= expectedAtLeast) graceEnd = DateTime.UtcNow.AddSeconds(3);
        }
        consumer.Close();
        return values;
    }

    private static async Task WaitUntilAsync(Func<Task<bool>> condition, string what)
    {
        var deadline = DateTime.UtcNow + Timeout;
        while (DateTime.UtcNow < deadline)
        {
            if (await condition()) return;
            await Task.Delay(250);
        }
        Assert.Fail($"Timed out waiting for: {what}");
    }
}
