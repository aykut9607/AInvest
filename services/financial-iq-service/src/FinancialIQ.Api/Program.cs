using FinancialIQ.Api.Application.Abstract;
using FinancialIQ.Api.Application.Concrete;
using FinancialIQ.Api.Infrastructure.Abstract;
using FinancialIQ.Api.Infrastructure.Caching;
using FinancialIQ.Api.Infrastructure.EntityFramework;
using FinancialIQ.Api.Infrastructure.Json;
using FinancialIQ.Api.Infrastructure.Messaging;
using FinancialIQ.Api.Observability;
using Microsoft.EntityFrameworkCore;
using StackExchange.Redis;

var builder = WebApplication.CreateBuilder(args);

// traces + metrics; exported only when OTEL_EXPORTER_OTLP_ENDPOINT is set (Observability/Telemetry.cs)
builder.AddTelemetry("financial-iq-service");

builder.Services.AddControllers()
    // datetime2 comes back without a zone; every value is UTC, so say so in the JSON (see UtcDateTimeConverter)
    .AddJsonOptions(o => o.JsonSerializerOptions.Converters.Add(new UtcDateTimeConverter()));

builder.Services.AddDbContext<FinancialIqDbContext >(options =>
    options.UseSqlServer(builder.Configuration.GetConnectionString("FinancialIqDb")));

// CQRS-lite: write side (command) and read side (query) are registered separately
builder.Services.AddScoped<IFinancialIqResultDal, EfFinancialIqResultDal>();
builder.Services.AddScoped<IFinancialIqCommandService, FinancialIqCommandManager>();
builder.Services.AddScoped<IFinancialIqReadDal, EfFinancialIqReadDal>();
builder.Services.AddScoped<IFinancialIqQueryService, FinancialIqQueryManager>();

// Faz 4: Kafka (consumer + outbox publisher) and Redis (cache for /latest). Both are OFF unless configured
// (Kafka:Enabled / Redis:Enabled); off = the service works exactly as before, REST only, no new connections
builder.Services.Configure<KafkaOptions>(builder.Configuration.GetSection(KafkaOptions.SectionName));
builder.Services.Configure<RedisOptions>(builder.Configuration.GetSection(RedisOptions.SectionName));
builder.Services.AddScoped<IIqEventDal, EfIqEventDal>();
builder.Services.AddScoped<IIqSagaService, IqSagaManager>();
builder.Services.AddScoped<IqEventHandler>();

var kafka = builder.Configuration.GetSection(KafkaOptions.SectionName).Get<KafkaOptions>() ?? new KafkaOptions();
if (kafka.Enabled)
{
    builder.Services.AddHostedService<KafkaConsumerService>();
    builder.Services.AddHostedService<OutboxPublisherService>();
}

var redis = builder.Configuration.GetSection(RedisOptions.SectionName).Get<RedisOptions>() ?? new RedisOptions();
if (redis.Enabled)
{
    // AbortOnConnectFail = false: the service also starts (and keeps answering from SQL Server) while Redis is down,
    // and reconnects by itself. Short timeouts so a dead Redis costs a request ~0.5 s at most, not seconds
    var redisConfig = ConfigurationOptions.Parse(redis.Connection);
    redisConfig.AbortOnConnectFail = false;
    redisConfig.ConnectTimeout = 2000;
    redisConfig.SyncTimeout = 500;
    redisConfig.AsyncTimeout = 500;
    builder.Services.AddSingleton<IConnectionMultiplexer>(_ => ConnectionMultiplexer.Connect(redisConfig));
    builder.Services.AddSingleton<ILatestResultCache, RedisLatestResultCache>();
}
else
{
    builder.Services.AddSingleton<ILatestResultCache, NoLatestResultCache>();
}

builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();

var app = builder.Build();

if (app.Environment.IsDevelopment())
{
    app.UseSwagger();
    app.UseSwaggerUI();
}

app.UseAuthorization();
app.MapControllers();
app.Run();

// lets the tests start the real application (WebApplicationFactory<Program>, OpenApiContractTests)
public partial class Program;
