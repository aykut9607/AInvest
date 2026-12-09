using Confluent.Kafka;
using Confluent.Kafka.Admin;
using FinanceProfile.Api.Infrastructure.EntityFramework;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Testcontainers.Kafka;
using Testcontainers.PostgreSql;

namespace FinanceProfile.Tests.Integration;

// one Postgres and one Kafka container for the whole test class, and the real Finance service on top of them with
// Kafka:Enabled=true. Nothing starts unless the integration tests were requested (see IntegrationFactAttribute)
public sealed class PostgresKafkaFixture : IAsyncLifetime
{
    public const string Topic = "finance.profile.updated.v1";

    // the image of docker-compose.yml (already on a developer machine) and the light Kafka build without a JVM
    private PostgreSqlContainer? _postgres;
    private KafkaContainer? _kafka;

    public WebApplicationFactory<Program> Factory { get; private set; } = null!;
    public string ConnectionString => _postgres!.GetConnectionString();
    public string BootstrapServers => _kafka!.GetBootstrapAddress();

    public async Task InitializeAsync()
    {
        if (!IntegrationEnvironment.CanRun)
            return;

        _postgres = new PostgreSqlBuilder("pgvector/pgvector:pg16").Build();
        _kafka = new KafkaBuilder("apache/kafka-native:3.9.1").Build();
        await Task.WhenAll(_postgres.StartAsync(), _kafka.StartAsync());

        // the real migrations (including AddOutboxMessages), applied before the service and its worker start
        await using (var db = NewDbContext())
            await db.Database.MigrateAsync();

        // automatic topic creation is off in docker-compose.yml; create the topics here the way kafka-init does
        using (var admin = new AdminClientBuilder(new AdminClientConfig { BootstrapServers = BootstrapServers }).Build())
            await admin.CreateTopicsAsync(
            [
                new TopicSpecification { Name = Topic, NumPartitions = 3, ReplicationFactor = 1 },
                new TopicSpecification { Name = Topic + ".dlq", NumPartitions = 3, ReplicationFactor = 1 }
            ]);

        Factory = new WebApplicationFactory<Program>().WithWebHostBuilder(builder =>
        {
            // not Development: no user-secrets, so the developer's own database is never touched
            builder.UseEnvironment("Testing");
            builder.UseSetting("ConnectionStrings:FinanceDb", ConnectionString);
            builder.UseSetting("Kafka:Enabled", "true");
            builder.UseSetting("Kafka:BootstrapServers", BootstrapServers);
            builder.UseSetting("Kafka:Outbox:PollIntervalMs", "200");
        });
    }

    public FinanceDbContext NewDbContext() => new(new DbContextOptionsBuilder<FinanceDbContext>()
        .UseNpgsql(ConnectionString)
        .Options);

    public async Task DisposeAsync()
    {
        if (Factory != null) await Factory.DisposeAsync();
        if (_kafka != null) await _kafka.DisposeAsync();
        if (_postgres != null) await _postgres.DisposeAsync();
    }
}
