using System.Net;
using System.Text;
using System.Text.Json;
using FinanceProfile.Api.Application.Concrete;
using FinanceProfile.Api.Application.Results;
using FinanceProfile.Api.DTOs;
using FinanceProfile.Api.Infrastructure.Abstract;
using FinanceProfile.Api.Infrastructure.EntityFramework;
using FinanceProfile.Api.Infrastructure.External;

namespace FinanceProfile.Tests.Outbox;

// calculate-iq sends the user's latest profile event_id as X-Source-Event-Id (Kafka on), so IQ calculates a profile
// once whether the Kafka event or the REST call arrives first. Kafka off: no header, exactly as before
public class SourceEventIdTests
{
    private readonly string _db = Guid.NewGuid().ToString();
    private readonly RecordingIqClient _iq = new();

    private FinancialProfileManager Manager(FinanceDbContext context, bool enabled)
        => new(new EfFinancialProfileDal(context), _iq, OutboxTestSupport.Events(enabled));

    private static UpsertFinancialProfileRequest Request(decimal income) => new()
    {
        MonthlyIncome = income, MonthlyExpenses = 20000, CashReserve = 5000, ImpatienceLevel = 3
    };

    private async Task SaveAsync(decimal income, bool enabled = true)
    {
        await using var context = OutboxTestSupport.Database(_db);
        await Manager(context, enabled).UpsertAsync("user-1", Request(income));
    }

    private async Task CalculateAsync(bool enabled)
    {
        await using var context = OutboxTestSupport.Database(_db);
        await Manager(context, enabled).CalculateIqAsync("user-1");
    }

    [Fact]
    public async Task WhenEnabled_TheLatestProfileEventIdIsSent()
    {
        await SaveAsync(30000);
        await SaveAsync(40000);

        await CalculateAsync(enabled: true);

        await using var check = OutboxTestSupport.Database(_db);
        var latest = check.OutboxMessages.OrderBy(m => m.Id).Last().EventId;
        Assert.Equal(latest, _iq.LastSourceEventId);
    }

    [Fact]
    public async Task AfterAnUnchangedSave_TheEventOfThatProfileStateIsSent()
    {
        await SaveAsync(30000);
        await SaveAsync(30000);

        await CalculateAsync(enabled: true);

        await using var check = OutboxTestSupport.Database(_db);
        Assert.Equal(Assert.Single(check.OutboxMessages).EventId, _iq.LastSourceEventId);
    }

    [Fact]
    public async Task WhenDisabled_NoIdIsSent()
    {
        await SaveAsync(30000, enabled: false);

        await CalculateAsync(enabled: false);

        Assert.NotNull(_iq.LastRequest);
        Assert.Null(_iq.LastSourceEventId);
    }

    [Fact]
    public async Task WhenEnabledButTheProfileHasNoEvent_NoIdIsSent()
    {
        // saved before Kafka was switched on
        await SaveAsync(30000, enabled: false);

        await CalculateAsync(enabled: true);

        Assert.NotNull(_iq.LastRequest);
        Assert.Null(_iq.LastSourceEventId);
    }

    [Fact]
    public async Task Client_PutsTheIdInTheHeader()
    {
        HttpRequestMessage? seen = null;
        var client = new FinancialIqClient(new StubFactory(new StubHandler(request =>
        {
            seen = request;
            return new HttpResponseMessage(HttpStatusCode.OK)
            {
                Content = new StringContent("""{"data":{"score":50,"segment":"MEDIUM"},"success":true,"message":"ok"}""", Encoding.UTF8, "application/json")
            };
        })));
        var id = Guid.NewGuid();

        var result = await client.CalculateAsync(new FinancialIqCalculateRequest { UserId = "u1", MonthlyIncome = 1 }, id);

        Assert.True(result.Success);
        Assert.Equal(id.ToString(), Assert.Single(seen!.Headers.GetValues(IFinancialIqClient.SourceEventIdHeader)));
    }

    [Fact]
    public async Task Client_WithoutId_SendsNoHeader()
    {
        HttpRequestMessage? seen = null;
        var client = new FinancialIqClient(new StubFactory(new StubHandler(request =>
        {
            seen = request;
            return new HttpResponseMessage(HttpStatusCode.OK)
            {
                Content = new StringContent("""{"data":{"score":50,"segment":"MEDIUM"},"success":true,"message":"ok"}""", Encoding.UTF8, "application/json")
            };
        })));

        await client.CalculateAsync(new FinancialIqCalculateRequest { UserId = "u1", MonthlyIncome = 1 });

        Assert.False(seen!.Headers.Contains(IFinancialIqClient.SourceEventIdHeader));
    }

    private sealed class RecordingIqClient : IFinancialIqClient
    {
        public FinancialIqCalculateRequest? LastRequest { get; private set; }
        public Guid? LastSourceEventId { get; private set; }

        public Task<IDataResult<FinancialIqCalculateResponse>> CalculateAsync(FinancialIqCalculateRequest request, Guid? sourceEventId = null)
        {
            LastRequest = request;
            LastSourceEventId = sourceEventId;
            IDataResult<FinancialIqCalculateResponse> result =
                new SuccessDataResult<FinancialIqCalculateResponse>(new FinancialIqCalculateResponse { Score = 50, Segment = "MEDIUM" }, "ok");
            return Task.FromResult(result);
        }

        public Task<IDataResult<JsonElement?>> GetDebtPayoffAsync(FinancialIqDebtPayoffRequest request)
            => throw new NotSupportedException();
    }

    private sealed class StubHandler(Func<HttpRequestMessage, HttpResponseMessage> respond) : HttpMessageHandler
    {
        protected override Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken cancellationToken)
            => Task.FromResult(respond(request));
    }

    private sealed class StubFactory(HttpMessageHandler handler) : IHttpClientFactory
    {
        public HttpClient CreateClient(string name) => new(handler, disposeHandler: false) { BaseAddress = new Uri("http://iq.test") };
    }
}
