using System.Linq.Expressions;
using FinanceProfile.Api.Application.Concrete;
using FinanceProfile.Api.Application.Constants;
using FinanceProfile.Api.Application.Results;
using FinanceProfile.Api.Domain.Entities;
using FinanceProfile.Api.DTOs;
using FinanceProfile.Api.Infrastructure.Abstract;

namespace FinanceProfile.Tests;

// business rules of FinancialProfileManager; the database and the IQ service are replaced by in-memory fakes
public class FinancialProfileManagerTests
{
    private readonly FakeProfileDal _dal = new();
    private readonly FakeIqClient _iqClient = new();
    private FinancialProfileManager Manager => new(_dal, _iqClient, new DisabledProfileEvents());

    private static UpsertFinancialProfileRequest ValidRequest() => new()
    {
        MonthlyIncome = 30000,
        MonthlyExpenses = 25000,
        MonthlyDebtPayment = 7000,
        TotalDebt = 90000,
        CashReserve = 3000,
        InvestmentAmount = 10000,
        RiskPreference = "HIGH",
        ImpatienceLevel = 5
    };

    [Theory]
    [InlineData("")]
    [InlineData("   ")]
    public async Task Upsert_WithBlankUserId_IsRejected_AndNothingIsSaved(string userId)
    {
        var result = await Manager.UpsertAsync(userId, ValidRequest());

        Assert.False(result.Success);
        Assert.Equal(Messages.InvalidUserId, result.Message);
        Assert.Empty(_dal.Saved);
    }

    [Fact]
    public async Task Upsert_WithUserIdLongerThanColumn_IsRejected()
    {
        var tooLong = new string('a', FinancialProfile.UserIdMaxLength + 1);

        var result = await Manager.UpsertAsync(tooLong, ValidRequest());

        Assert.False(result.Success);
        Assert.Equal(Messages.InvalidUserId, result.Message);
        Assert.Empty(_dal.Saved);
    }

    [Fact]
    public async Task Upsert_WithUserIdExactlyAtLimit_IsSaved()
    {
        var atLimit = new string('a', FinancialProfile.UserIdMaxLength);

        var result = await Manager.UpsertAsync(atLimit, ValidRequest());

        Assert.True(result.Success);
        Assert.Equal(atLimit, Assert.Single(_dal.Saved).UserId);
    }

    [Fact]
    public async Task Upsert_WithZeroIncome_IsRejected()
    {
        var request = ValidRequest();
        request.MonthlyIncome = 0;

        var result = await Manager.UpsertAsync("u1", request);

        Assert.Equal(Messages.InvalidMonthlyIncome, result.Message);
    }

    [Fact]
    public async Task Upsert_WithNegativeAmount_IsRejected()
    {
        var request = ValidRequest();
        request.CashReserve = -1;

        var result = await Manager.UpsertAsync("u1", request);

        Assert.Equal(Messages.NegativeAmountNotAllowed, result.Message);
    }

    [Fact]
    public async Task Upsert_WithVeryLargeButStorableAmounts_IsSaved()
    {
        // amounts are not capped for scoring: a salary of 1,000,000 or a debt of 100,000,000 must be accepted
        var request = ValidRequest();
        request.MonthlyIncome = 1_000_000;
        request.TotalDebt = 100_000_000;
        request.CashReserve = FinancialProfile.MaxAmount;

        var result = await Manager.UpsertAsync("u1", request);

        Assert.True(result.Success);
    }

    [Fact]
    public async Task Upsert_WithAmountTheColumnCannotHold_IsRejected_AndNothingIsSaved()
    {
        var request = ValidRequest();
        request.TotalDebt = FinancialProfile.MaxAmount + 1;

        var result = await Manager.UpsertAsync("u1", request);

        Assert.Equal(Messages.AmountTooLarge, result.Message);
        Assert.Empty(_dal.Saved);
    }

    [Theory]
    [InlineData("high")]
    [InlineData("EXTREME")]
    [InlineData("")]
    public async Task Upsert_WithUnknownRiskPreference_IsRejected(string risk)
    {
        var request = ValidRequest();
        request.RiskPreference = risk;

        var result = await Manager.UpsertAsync("u1", request);

        Assert.Equal(Messages.InvalidRiskPreference, result.Message);
    }

    [Theory]
    [InlineData(0)]
    [InlineData(6)]
    public async Task Upsert_WithImpatienceOutOfRange_IsRejected(int level)
    {
        var request = ValidRequest();
        request.ImpatienceLevel = level;

        var result = await Manager.UpsertAsync("u1", request);

        Assert.Equal(Messages.InvalidImpatienceLevel, result.Message);
    }

    [Fact]
    public async Task CalculateIq_WithoutProfile_ReturnsNotFound_AndNeverCallsIq()
    {
        var result = await Manager.CalculateIqAsync("nobody");

        Assert.Equal(Messages.FinancialProfileNotFound, result.Message);
        Assert.Null(_iqClient.LastRequest);
    }

    [Fact]
    public async Task Upsert_WithoutRiskPreference_IsAccepted()
    {
        var request = ValidRequest();
        request.RiskPreference = null;

        var result = await Manager.UpsertAsync("u1", request);

        Assert.True(result.Success);
        Assert.Null(Assert.Single(_dal.Saved).RiskPreference);
    }

    [Fact]
    public async Task Upsert_WithPaymentDisciplineAnswers_SavesAndReturnsThem()
    {
        var request = ValidRequest();
        request.BillsOnTime = "ALMOST_ALL";
        request.MinimumPaymentMonths = "NO_CARD";
        request.LatePayments = "TWICE_OR_MORE";

        var saved = await Manager.UpsertAsync("u1", request);
        var read = await Manager.GetByUserIdAsync("u1");

        Assert.True(saved.Success);
        Assert.Equal("ALMOST_ALL", read.Data.BillsOnTime);
        Assert.Equal("NO_CARD", read.Data.MinimumPaymentMonths);
        Assert.Equal("TWICE_OR_MORE", read.Data.LatePayments);
    }

    [Theory]
    [InlineData("almost_all", null, null)]
    [InlineData(null, "SEVEN", null)]
    [InlineData(null, null, "")]
    public async Task Upsert_WithUnknownPaymentDisciplineAnswer_IsRejected_AndNothingIsSaved(string? bills, string? minimum, string? late)
    {
        var request = ValidRequest();
        request.BillsOnTime = bills;
        request.MinimumPaymentMonths = minimum;
        request.LatePayments = late;

        var result = await Manager.UpsertAsync("u1", request);

        Assert.False(result.Success);
        Assert.Equal(Messages.InvalidPaymentDiscipline, result.Message);
        Assert.Empty(_dal.Saved);
    }

    [Fact]
    public async Task Upsert_WithoutPaymentDisciplineAnswers_LeavesThemNull()
    {
        var result = await Manager.UpsertAsync("u1", ValidRequest());
        var read = await Manager.GetByUserIdAsync("u1");

        Assert.True(result.Success);
        Assert.Null(read.Data.BillsOnTime);
        Assert.Null(read.Data.MinimumPaymentMonths);
        Assert.Null(read.Data.LatePayments);
    }

    [Fact]
    public async Task CalculateIq_DoesNotSendThePaymentDisciplineAnswers()
    {
        var request = ValidRequest();
        request.BillsOnTime = "SOME";
        request.MinimumPaymentMonths = "SIX_PLUS";
        request.LatePayments = "ONCE";
        await Manager.UpsertAsync("u1", request);

        await Manager.CalculateIqAsync("u1");

        // the IQ request type has no such fields, so they cannot reach the score (checked on the serialized body)
        var json = System.Text.Json.JsonSerializer.Serialize(_iqClient.LastRequest);
        Assert.DoesNotContain("BillsOnTime", json);
        Assert.DoesNotContain("MinimumPaymentMonths", json);
        Assert.DoesNotContain("LatePayments", json);
        Assert.DoesNotContain("SIX_PLUS", json);
    }

    [Fact]
    public async Task CalculateIq_ForwardsTheScoringInputsToIq()
    {
        await Manager.UpsertAsync("u1", ValidRequest());

        await Manager.CalculateIqAsync("u1");

        Assert.NotNull(_iqClient.LastRequest);
        Assert.Equal("u1", _iqClient.LastRequest!.UserId);
        Assert.Equal(5, _iqClient.LastRequest.ImpatienceLevel);
        Assert.Equal(30000, _iqClient.LastRequest.MonthlyIncome);
        // IQ needs both for the net-debt rule and the reserve (half of the investments)
        Assert.Equal(90000, _iqClient.LastRequest.TotalDebt);
        Assert.Equal(10000, _iqClient.LastRequest.InvestmentAmount);
    }

    [Fact]
    public async Task DebtPayoff_SendsTheProfilesDebtAndInstallment_AndTheRate()
    {
        await Manager.UpsertAsync("u1", ValidRequest());

        var result = await Manager.GetDebtPayoffAsync("u1", 0.02m);

        Assert.True(result.Success);
        Assert.NotNull(_iqClient.LastDebtPayoffRequest);
        Assert.Equal(90000, _iqClient.LastDebtPayoffRequest!.TotalDebt);
        Assert.Equal(7000, _iqClient.LastDebtPayoffRequest.MonthlyPayment);
        Assert.Equal(0.02m, _iqClient.LastDebtPayoffRequest.MonthlyInterestRate);
    }

    [Fact]
    public async Task DebtPayoff_WithoutRate_LeavesTheDefaultToIq()
    {
        await Manager.UpsertAsync("u1", ValidRequest());

        await Manager.GetDebtPayoffAsync("u1", null);

        Assert.Null(_iqClient.LastDebtPayoffRequest!.MonthlyInterestRate);
    }

    [Fact]
    public async Task DebtPayoff_WithoutProfile_ReturnsNotFound_AndNeverCallsIq()
    {
        var result = await Manager.GetDebtPayoffAsync("nobody", null);

        Assert.Equal(Messages.FinancialProfileNotFound, result.Message);
        Assert.Null(_iqClient.LastDebtPayoffRequest);
    }

    [Theory]
    [InlineData(-0.01)]
    [InlineData(1.01)]
    public async Task DebtPayoff_WithRateOutOfRange_IsRejected_AndNeverCallsIq(double rate)
    {
        await Manager.UpsertAsync("u1", ValidRequest());

        var result = await Manager.GetDebtPayoffAsync("u1", (decimal)rate);

        Assert.Equal(Messages.InvalidMonthlyInterestRate, result.Message);
        Assert.Null(_iqClient.LastDebtPayoffRequest);
    }

    // ---- monthly payments and income day (used by the Notification Service's cash forecast) ----

    private static MonthlyPaymentDto Payment(string category, decimal amount, int? dueDay = null, string? name = null)
        => new() { Category = category, Amount = amount, DueDay = dueDay, Name = name };

    [Fact]
    public async Task Upsert_WithPayments_TakesBothTotalsFromTheBreakdown()
    {
        var request = ValidRequest();
        request.IncomeDay = 15;
        request.MonthlyPayments =
        [
            Payment("RENT", 15000, 1, "Kira"),
            Payment("BILLS", 2500, 20),
            Payment("OTHER", 7000),
            Payment("CREDIT", 4000, 5, "İhtiyaç kredisi"),
            Payment("CREDIT", 1500, 12)
        ];

        var result = await Manager.UpsertAsync("u1", request);

        Assert.True(result.Success);
        var saved = Assert.Single(_dal.Saved);
        Assert.Equal(24500, saved.MonthlyExpenses);      // 15000 + 2500 + 7000, the sent 25000 is replaced
        Assert.Equal(5500, saved.MonthlyDebtPayment);    // 4000 + 1500, the sent 7000 is replaced
        Assert.Equal(15, saved.IncomeDay);
    }

    [Fact]
    public async Task Upsert_WithOnlyExpensePayments_KeepsTheSentInstallment()
    {
        var request = ValidRequest();
        request.MonthlyPayments = [Payment("RENT", 10000, 1), Payment("BILLS", 2000, 10)];

        await Manager.UpsertAsync("u1", request);

        var saved = Assert.Single(_dal.Saved);
        Assert.Equal(12000, saved.MonthlyExpenses);
        Assert.Equal(7000, saved.MonthlyDebtPayment);
    }

    [Fact]
    public async Task Upsert_WithOnlyCreditPayments_KeepsTheSentExpenses()
    {
        var request = ValidRequest();
        request.MonthlyPayments = [Payment("CREDIT", 3000, 5)];

        await Manager.UpsertAsync("u1", request);

        var saved = Assert.Single(_dal.Saved);
        Assert.Equal(25000, saved.MonthlyExpenses);
        Assert.Equal(3000, saved.MonthlyDebtPayment);
    }

    [Fact]
    public async Task Upsert_WithEmptyPaymentList_KeepsTheSentTotals()
    {
        var request = ValidRequest();
        request.MonthlyPayments = [];

        await Manager.UpsertAsync("u1", request);

        var saved = Assert.Single(_dal.Saved);
        Assert.Equal(25000, saved.MonthlyExpenses);
        Assert.Equal(7000, saved.MonthlyDebtPayment);
        Assert.Empty(saved.MonthlyPayments);
    }

    [Fact]
    public async Task GetByUserId_ReturnsThePaymentsInTheEnteredOrder_WithTrimmedNames()
    {
        var request = ValidRequest();
        request.IncomeDay = 1;
        request.MonthlyPayments = [Payment("OTHER", 5000), Payment("RENT", 9000, 3, "  Kira  "), Payment("BILLS", 800, 28, "   ")];
        await Manager.UpsertAsync("u1", request);

        var read = await Manager.GetByUserIdAsync("u1");

        Assert.Equal(["OTHER", "RENT", "BILLS"], read.Data.MonthlyPayments.Select(p => p.Category));
        Assert.Equal("Kira", read.Data.MonthlyPayments[1].Name);
        Assert.Null(read.Data.MonthlyPayments[2].Name);
        Assert.Equal(3, read.Data.MonthlyPayments[1].DueDay);
        Assert.Equal(1, read.Data.IncomeDay);
    }

    public static TheoryData<MonthlyPaymentDto> InvalidPayments => new()
    {
        new MonthlyPaymentDto { Category = "FOOD", Amount = 100 },
        new MonthlyPaymentDto { Category = "rent", Amount = 100 },
        new MonthlyPaymentDto { Category = "RENT", Amount = 0 },
        new MonthlyPaymentDto { Category = "RENT", Amount = -5 },
        new MonthlyPaymentDto { Category = "RENT", Amount = 100, DueDay = 0 },
        new MonthlyPaymentDto { Category = "RENT", Amount = 100, DueDay = 32 },
        new MonthlyPaymentDto { Category = "RENT", Amount = 100, Name = new string('a', 61) },
        new MonthlyPaymentDto { Category = "RENT", Amount = 1_000_000_000_000_000m }
    };

    [Theory]
    [MemberData(nameof(InvalidPayments))]
    public async Task Upsert_WithAnInvalidPayment_IsRejected_AndNothingIsSaved(MonthlyPaymentDto payment)
    {
        var request = ValidRequest();
        request.MonthlyPayments = [Payment("RENT", 1000, 1), payment];

        var result = await Manager.UpsertAsync("u1", request);

        Assert.Equal(Messages.InvalidMonthlyPayments, result.Message);
        Assert.Empty(_dal.Saved);
    }

    [Fact]
    public async Task Upsert_WithMoreThan30Payments_IsRejected()
    {
        var request = ValidRequest();
        request.MonthlyPayments = Enumerable.Range(1, 31).Select(_ => Payment("OTHER", 10)).ToList();

        var result = await Manager.UpsertAsync("u1", request);

        Assert.Equal(Messages.InvalidMonthlyPayments, result.Message);
        Assert.Empty(_dal.Saved);
    }

    [Fact]
    public async Task Upsert_WhenThePaymentSumDoesNotFitTheColumn_IsRejected()
    {
        var request = ValidRequest();
        request.MonthlyPayments = [Payment("RENT", FinancialProfile.MaxAmount), Payment("BILLS", 1)];

        var result = await Manager.UpsertAsync("u1", request);

        Assert.Equal(Messages.AmountTooLarge, result.Message);
        Assert.Empty(_dal.Saved);
    }

    [Theory]
    [InlineData(0)]
    [InlineData(32)]
    public async Task Upsert_WithIncomeDayOutOfRange_IsRejected(int day)
    {
        var request = ValidRequest();
        request.IncomeDay = day;

        var result = await Manager.UpsertAsync("u1", request);

        Assert.Equal(Messages.InvalidIncomeDay, result.Message);
        Assert.Empty(_dal.Saved);
    }

    [Fact]
    public async Task CalculateIq_SendsTheTotalsDerivedFromThePayments()
    {
        var request = ValidRequest();
        request.MonthlyPayments = [Payment("RENT", 12000, 1), Payment("CREDIT", 2000, 9)];
        await Manager.UpsertAsync("u1", request);

        await Manager.CalculateIqAsync("u1");

        Assert.Equal(12000, _iqClient.LastRequest!.MonthlyExpenses);
        Assert.Equal(2000, _iqClient.LastRequest.MonthlyDebtPayment);
    }

    private sealed class FakeProfileDal : IFinancialProfileDal
    {
        public List<FinancialProfile> Saved { get; } = new();

        public Task UpsertAsync(FinancialProfile entity, Func<FinancialProfile, OutboxMessage?>? outboxMessage = null)
        {
            Saved.RemoveAll(p => p.UserId == entity.UserId);
            Saved.Add(entity);
            return Task.CompletedTask;
        }

        public Task<Guid?> GetLatestEventIdAsync(string userId, string eventType) => Task.FromResult<Guid?>(null);

        public Task<FinancialProfile?> GetAsync(Expression<Func<FinancialProfile, bool>> filter)
            => Task.FromResult(Saved.AsQueryable().FirstOrDefault(filter));

        public Task<List<FinancialProfile>> GetAllAsync(Expression<Func<FinancialProfile, bool>>? filter = null)
            => Task.FromResult(filter == null ? Saved.ToList() : Saved.AsQueryable().Where(filter).ToList());

        public Task AddAsync(FinancialProfile entity) => throw new NotSupportedException();
        public Task UpdateAsync(FinancialProfile entity) => throw new NotSupportedException();
        public Task DeleteAsync(FinancialProfile entity) => throw new NotSupportedException();
    }

    // Kafka:Enabled=false, the default (the outbox has its own tests in Outbox/)
    private sealed class DisabledProfileEvents : FinanceProfile.Api.Application.Abstract.IProfileEventOutbox
    {
        public bool Enabled => false;
        public OutboxMessage ProfileUpdated(FinancialProfileResponse profile) => throw new InvalidOperationException("disabled");
    }

    private sealed class FakeIqClient : IFinancialIqClient
    {
        public FinancialIqCalculateRequest? LastRequest { get; private set; }

        public Task<IDataResult<FinancialIqCalculateResponse>> CalculateAsync(FinancialIqCalculateRequest request, Guid? sourceEventId = null)
        {
            LastRequest = request;
            IDataResult<FinancialIqCalculateResponse> result =
                new SuccessDataResult<FinancialIqCalculateResponse>(new FinancialIqCalculateResponse { Score = 6, Segment = "LOW" }, "ok");
            return Task.FromResult(result);
        }

        public FinancialIqDebtPayoffRequest? LastDebtPayoffRequest { get; private set; }

        public Task<IDataResult<System.Text.Json.JsonElement?>> GetDebtPayoffAsync(FinancialIqDebtPayoffRequest request)
        {
            LastDebtPayoffRequest = request;
            IDataResult<System.Text.Json.JsonElement?> result = new SuccessDataResult<System.Text.Json.JsonElement?>(
                System.Text.Json.JsonDocument.Parse("""{"paidOff":true,"months":13}""").RootElement.Clone(), "ok");
            return Task.FromResult(result);
        }
    }
}
