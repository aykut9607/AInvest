using FinanceProfile.Api.Application.Abstract;
using FinanceProfile.Api.Infrastructure.Messaging;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Hosting;

namespace FinanceProfile.Tests.Outbox;

// Kafka:Enabled decides what is registered: off (the default) = no producer and no worker, only a writer that says "off"
public class MessagingRegistrationTests
{
    private static IServiceCollection Register(params (string Key, string? Value)[] settings)
    {
        var configuration = new ConfigurationBuilder()
            .AddInMemoryCollection(settings.ToDictionary(s => s.Key, s => s.Value))
            .Build();
        return new ServiceCollection().AddLogging().AddFinanceEvents(configuration);
    }

    [Fact]
    public void WithoutKafkaSection_NothingIsPublished()
    {
        var services = Register();

        Assert.DoesNotContain(services, d => d.ServiceType == typeof(IHostedService));
        Assert.DoesNotContain(services, d => d.ServiceType == typeof(IEventProducer));
        using var provider = services.BuildServiceProvider();
        Assert.False(provider.GetRequiredService<IProfileEventOutbox>().Enabled);
    }

    [Fact]
    public void WhenEnabled_TheWorkerAndTheProducerAreRegistered()
    {
        var services = Register(("Kafka:Enabled", "true"), ("Kafka:BootstrapServers", "localhost:9092"));

        Assert.Contains(services, d => d.ImplementationType == typeof(OutboxPublisherService));
        Assert.Contains(services, d => d.ImplementationType == typeof(KafkaEventProducer));
        using var provider = services.BuildServiceProvider();
        Assert.True(provider.GetRequiredService<IProfileEventOutbox>().Enabled);
    }

    [Fact]
    public void WhenEnabledWithoutBrokers_StartupFails()
        => Assert.Throws<InvalidOperationException>(() => Register(("Kafka:Enabled", "true"), ("Kafka:BootstrapServers", "")));
}
