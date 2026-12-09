using System.Text.Json;
using System.Text.Json.Nodes;
using FinanceProfile.Api.Application.Concrete;
using FinanceProfile.Api.Application.Results;
using FinanceProfile.Api.Domain.Entities;
using FinanceProfile.Api.DTOs;
using FinanceProfile.Api.Infrastructure.Abstract;
using FinanceProfile.Api.Infrastructure.EntityFramework;
using Microsoft.EntityFrameworkCore;

namespace FinanceProfile.Tests.Outbox;

// the write side of the transactional outbox: PUT profile -> one finance.profile.updated.v1 row, saved together with
// the profile, its payload the whole profile as GET returns it; with Kafka:Enabled=false nothing extra is written
public class ProfileOutboxWriteTests
{
    private readonly string _db = Guid.NewGuid().ToString();

    private FinancialProfileManager Manager(FinanceDbContext context, bool enabled = true, string? correlationId = "req-42")
        => new(new EfFinancialProfileDal(context), new UnusedIqClient(), OutboxTestSupport.Events(enabled, correlationId));

    private static UpsertFinancialProfileRequest Request(decimal income = 30000) => new()
    {
        MonthlyIncome = income,
        MonthlyExpenses = 25000,
        MonthlyDebtPayment = 7000,
        TotalDebt = 90000,
        CashReserve = 3000,
        InvestmentAmount = 10000,
        ImpatienceLevel = 2,
        BillsOnTime = "MOST",
        IncomeDay = 15,
        MonthlyPayments =
        [
            new MonthlyPaymentDto { Category = "RENT", Name = "Kira", Amount = 15000, DueDay = 1 },
            new MonthlyPaymentDto { Category = "CREDIT", Name = "Kredi", Amount = 4000, DueDay = 5 }
        ]
    };

    [Fact]
    public async Task Upsert_WhenEnabled_WritesOneProfileUpdatedRow()
    {
        await using var context = OutboxTestSupport.Database(_db);

        var result = await Manager(context).UpsertAsync("user-1", Request());

        Assert.True(result.Success);
        await using var check = OutboxTestSupport.Database(_db);
        var row = Assert.Single(check.OutboxMessages);
        Assert.Equal(ProfileEventOutbox.ProfileUpdatedEventType, row.EventType);
        Assert.Equal("user-1", row.AggregateKey);
        Assert.Equal("req-42", row.CorrelationId);
        Assert.NotEqual(Guid.Empty, row.EventId);
        Assert.Null(row.PublishedAt);
        Assert.Equal(0, row.Attempts);
    }

    [Fact]
    public async Task Upsert_SavesProfileAndOutboxRow_InOneSaveChanges()
    {
        await using var context = OutboxTestSupport.Database(_db);
        var saves = new List<string[]>();
        // what each SaveChanges is about to write: one call = one database transaction in the relational providers
        context.SavingChanges += (_, _) => saves.Add(context.ChangeTracker.Entries()
            .Where(e => e.State is EntityState.Added or EntityState.Modified)
            .Select(e => e.Metadata.ClrType.Name).Distinct().Order().ToArray());

        await Manager(context).UpsertAsync("user-1", Request());

        var save = Assert.Single(saves);
        Assert.Contains(nameof(FinancialProfile), save);
        Assert.Contains(nameof(OutboxMessage), save);
    }

    [Fact]
    public async Task Payload_IsTheWholeProfile_ExactlyLikeGet()
    {
        await using (var first = OutboxTestSupport.Database(_db))
            await Manager(first).UpsertAsync("user-1", Request(income: 30000));
        await using (var second = OutboxTestSupport.Database(_db))
            await Manager(second).UpsertAsync("user-1", Request(income: 45000));

        await using var check = OutboxTestSupport.Database(_db);
        var get = await Manager(check).GetByUserIdAsync("user-1");
        var expected = JsonSerializer.SerializeToNode(get.Data, new JsonSerializerOptions(JsonSerializerDefaults.Web));
        var rows = check.OutboxMessages.OrderBy(m => m.Id).ToList();
        Assert.Equal(2, rows.Count);
        var latest = JsonNode.Parse(rows[1].Payload);

        // same fields and values as GET /api/Profiles/{userId}: id and createdAt of the stored profile, the new income,
        // the payment list and the totals derived from it
        Assert.True(JsonNode.DeepEquals(expected, latest), $"payload {latest}\nGET     {expected}");
        Assert.Equal(45000, latest!["monthlyIncome"]!.GetValue<decimal>());
        Assert.Equal(15000, latest["monthlyExpenses"]!.GetValue<decimal>());
        Assert.Equal(2, latest["monthlyPayments"]!.AsArray().Count);
        Assert.Equal(JsonNode.Parse(rows[0].Payload)!["id"]!.GetValue<Guid>(), latest["id"]!.GetValue<Guid>());
    }

    [Fact]
    public async Task Upsert_WhenDisabled_WritesNoOutboxRow()
    {
        await using var context = OutboxTestSupport.Database(_db);

        var result = await Manager(context, enabled: false).UpsertAsync("user-1", Request());

        Assert.True(result.Success);
        await using var check = OutboxTestSupport.Database(_db);
        Assert.Single(check.FinancialProfiles);
        Assert.Empty(check.OutboxMessages);
    }

    [Fact]
    public async Task RejectedUpsert_WritesNoOutboxRow()
    {
        await using var context = OutboxTestSupport.Database(_db);

        var result = await Manager(context).UpsertAsync("user-1", Request(income: 0));

        Assert.False(result.Success);
        await using var check = OutboxTestSupport.Database(_db);
        Assert.Empty(check.FinancialProfiles);
        Assert.Empty(check.OutboxMessages);
    }

    [Fact]
    public async Task WithoutCorrelationHeader_ANewUuidIsUsed()
    {
        await using var context = OutboxTestSupport.Database(_db);

        await Manager(context, correlationId: null).UpsertAsync("user-1", Request());

        await using var check = OutboxTestSupport.Database(_db);
        Assert.True(Guid.TryParse(Assert.Single(check.OutboxMessages).CorrelationId, out _));
    }

    [Fact]
    public async Task OccurredAt_IsTheSavedUpdatedAt_InUtc()
    {
        await using var context = OutboxTestSupport.Database(_db);

        await Manager(context).UpsertAsync("user-1", Request());

        await using var check = OutboxTestSupport.Database(_db);
        var row = Assert.Single(check.OutboxMessages);
        Assert.Equal(DateTimeKind.Utc, row.OccurredAt.Kind);
        Assert.Equal(Assert.Single(check.FinancialProfiles).UpdatedAt, row.OccurredAt);
    }

    [Fact]
    public async Task UnchangedPut_PublishesNothing()
    {
        await using (var first = OutboxTestSupport.Database(_db))
            await Manager(first).UpsertAsync("user-1", Request());
        await using (var second = OutboxTestSupport.Database(_db))
        {
            var result = await Manager(second).UpsertAsync("user-1", Request());
            Assert.True(result.Success);
        }

        await using var check = OutboxTestSupport.Database(_db);
        Assert.Single(check.OutboxMessages);
    }

    [Fact]
    public async Task UnchangedPut_WithAmountsWrittenDifferently_PublishesNothing()
    {
        await using (var first = OutboxTestSupport.Database(_db))
            await Manager(first).UpsertAsync("user-1", Request(income: 30000m));
        // Postgres gives back 30000.00 for 30000: the same amount, so the same profile
        await using (var second = OutboxTestSupport.Database(_db))
            await Manager(second).UpsertAsync("user-1", Request(income: 30000.00m));

        await using var check = OutboxTestSupport.Database(_db);
        Assert.Single(check.OutboxMessages);
    }

    [Theory]
    [InlineData("income")]
    [InlineData("payment")]
    [InlineData("paymentName")]
    [InlineData("discipline")]
    [InlineData("incomeDay")]
    public async Task AnyChange_PublishesAnEvent(string change)
    {
        await using (var first = OutboxTestSupport.Database(_db))
            await Manager(first).UpsertAsync("user-1", Request());
        var request = Request();
        switch (change)
        {
            case "income": request.MonthlyIncome = 30001; break;
            case "payment": request.MonthlyPayments![0].DueDay = 2; break;
            case "paymentName": request.MonthlyPayments![0].Name = "Ev kirası"; break;
            case "discipline": request.BillsOnTime = "ALL"; break;
            case "incomeDay": request.IncomeDay = null; break;
        }
        await using (var second = OutboxTestSupport.Database(_db))
            await Manager(second).UpsertAsync("user-1", request);

        await using var check = OutboxTestSupport.Database(_db);
        Assert.Equal(2, check.OutboxMessages.Count());
    }

    private sealed class UnusedIqClient : IFinancialIqClient
    {
        public Task<IDataResult<FinancialIqCalculateResponse>> CalculateAsync(FinancialIqCalculateRequest request, Guid? sourceEventId = null)
            => throw new NotSupportedException();

        public Task<IDataResult<JsonElement?>> GetDebtPayoffAsync(FinancialIqDebtPayoffRequest request)
            => throw new NotSupportedException();
    }
}
