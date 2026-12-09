using FinanceProfile.Api.Application.Abstract;
using FinanceProfile.Api.Application.Concrete;
using Microsoft.Extensions.DependencyInjection.Extensions;

namespace FinanceProfile.Api.Infrastructure.Messaging;

public static class MessagingServiceCollectionExtensions
{
    // Faz 4 events. The outbox writer is always registered (it says Enabled=false by default); the Kafka producer and
    // the background worker only with Kafka:Enabled=true
    public static IServiceCollection AddFinanceEvents(this IServiceCollection services, IConfiguration configuration)
    {
        var section = configuration.GetSection(KafkaOptions.SectionName);
        services.Configure<KafkaOptions>(section);
        services.AddHttpContextAccessor();
        services.TryAddSingleton(TimeProvider.System);
        services.AddSingleton<ICorrelationIdAccessor, HttpCorrelationIdAccessor>();
        services.AddSingleton<IProfileEventOutbox, ProfileEventOutbox>();

        var kafka = section.Get<KafkaOptions>() ?? new KafkaOptions();
        if (!kafka.Enabled)
            return services;

        if (string.IsNullOrWhiteSpace(kafka.BootstrapServers))
            throw new InvalidOperationException("Kafka:BootstrapServers is required when Kafka:Enabled is true.");
        if (kafka.Outbox.BatchSize < 1 || kafka.Outbox.MaxAttempts < 1 || kafka.Outbox.PollIntervalMs < 1)
            throw new InvalidOperationException("Kafka:Outbox:BatchSize, MaxAttempts and PollIntervalMs must be at least 1.");

        // the worker queries the outbox every PollIntervalMs; EF's per-command Information log would print that
        // SELECT every second, so SQL commands are logged from Warning up while the outbox runs
        services.AddLogging(logging => logging.AddFilter("Microsoft.EntityFrameworkCore.Database.Command", LogLevel.Warning));
        services.AddSingleton<IEventProducer, KafkaEventProducer>();
        services.AddScoped<OutboxPublisher>();
        services.AddHostedService<OutboxPublisherService>();
        return services;
    }
}
