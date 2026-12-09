using FinanceProfile.Api.Application.Abstract;
using FinanceProfile.Api.Application.Concrete;
using FinanceProfile.Api.Infrastructure.Abstract;
using FinanceProfile.Api.Infrastructure.EntityFramework;
using FinanceProfile.Api.Infrastructure.External;
using FinanceProfile.Api.Infrastructure.Messaging;
using FinanceProfile.Api.Observability;
using Microsoft.EntityFrameworkCore;

var builder = WebApplication.CreateBuilder(args);

// traces + metrics; exported only when OTEL_EXPORTER_OTLP_ENDPOINT is set (Observability/Telemetry.cs)
builder.AddTelemetry("finance-profile-service");

builder.Services.AddControllers();

builder.Services.AddDbContext<FinanceDbContext>(options =>
    options.UseNpgsql(builder.Configuration.GetConnectionString("FinanceDb")));

builder.Services.AddScoped<IFinancialProfileDal, EfFinancialProfileDal>();
builder.Services.AddScoped<IFinancialProfileService, FinancialProfileManager>();
builder.Services.AddScoped<IFinancialIqClient, FinancialIqClient>();

// Faz 4: transactional outbox + Kafka publisher, off unless Kafka:Enabled=true (see Infrastructure/Messaging)
builder.Services.AddFinanceEvents(builder.Configuration);

builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();

builder.Services.AddHttpClient("FinancialIqService", client =>
{
    client.BaseAddress = new Uri(builder.Configuration["FinancialIqService:BaseUrl"]!);
})
// timeout + retry + circuit breaker for every call to IQ (see FinancialIqResilience)
.AddFinancialIqResilience();

builder.Services.AddCors(options =>
{
    options.AddDefaultPolicy(policy =>
    {
        policy.WithOrigins("http://localhost:5173")
              .AllowAnyHeader()
              .AllowAnyMethod();
    });
});

var app = builder.Build();

if (app.Environment.IsDevelopment())
{
    app.UseSwagger();
    app.UseSwaggerUI();
}

app.UseCors();

app.UseAuthorization();
app.MapControllers();
app.Run();

// lets the integration tests start the real application (WebApplicationFactory<Program>)
public partial class Program;
