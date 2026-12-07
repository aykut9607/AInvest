using FinanceProfile.Api.Application.Abstract;
using FinanceProfile.Api.Application.Constants;
using FinanceProfile.Api.Application.Results;
using IResult = FinanceProfile.Api.Application.Results.IResult;
using FinanceProfile.Api.Domain.Entities;
using FinanceProfile.Api.Infrastructure.Abstract;
using FinanceProfile.Api.DTOs;
using FinanceProfile.Api.Infrastructure.External;

namespace FinanceProfile.Api.Application.Concrete;


public class FinancialProfileManager : IFinancialProfileService
{
        private readonly IFinancialProfileDal _financialProfileDal;
        private readonly IFinancialIqClient _financialIqClient;


    public FinancialProfileManager(IFinancialProfileDal financialProfileDal, IFinancialIqClient financialIqClient)
    {
        _financialProfileDal = financialProfileDal;
        _financialIqClient = financialIqClient;
    }

    public async Task<IDataResult<List<FinancialProfileResponse>>> GetAllAsync()
    {
       var financialProfiles = await _financialProfileDal.GetAllAsync();
       var response=financialProfiles.Select(MapToResponse).ToList();
        //In LINQ, Select means 'apply this function to every element in the list.
        return new SuccessDataResult<List<FinancialProfileResponse>>(response, Messages.FinancialProfileListed);
    }

    public async Task<IDataResult<FinancialProfileResponse>> GetByUserIdAsync(string userId)
    {
        var financialProfile=await _financialProfileDal.GetAsync(x => x.UserId == userId);
        if(financialProfile==null)
        {
            return new ErrorDataResult<FinancialProfileResponse>(Messages.FinancialProfileNotFound);
        }
        return new SuccessDataResult<FinancialProfileResponse>(MapToResponse(financialProfile), Messages.FinancialProfileRetrieved);
    }

   public async Task<IResult> UpsertAsync(string id, UpsertFinancialProfileRequest request)
    {
        // the id comes from the URL; longer than the column would make the insert fail with a 500
        if (string.IsNullOrWhiteSpace(id) || id.Length > FinancialProfile.UserIdMaxLength)
         return new ErrorResult(Messages.InvalidUserId);

        if(request.MonthlyIncome <= 0)
         return new ErrorResult(Messages.InvalidMonthlyIncome);

        if (request.MonthlyExpenses < 0 || request.MonthlyDebtPayment < 0 || request.TotalDebt < 0 || request.CashReserve < 0 || request.InvestmentAmount < 0)
         return new ErrorResult(Messages.NegativeAmountNotAllowed);

        // technical limit of the database columns, not a scoring rule (see FinancialProfile.MaxAmount)
        var amounts = new[] { request.MonthlyIncome, request.MonthlyExpenses, request.MonthlyDebtPayment, request.TotalDebt, request.CashReserve, request.InvestmentAmount };
        if (amounts.Any(amount => amount > FinancialProfile.MaxAmount))
         return new ErrorResult(Messages.AmountTooLarge);

        // optional now; only a value that is sent has to be valid
        var allowedRisks = new[] { "LOW", "MEDIUM", "HIGH" };
        if (request.RiskPreference != null && !allowedRisks.Contains(request.RiskPreference))
         return new ErrorResult(Messages.InvalidRiskPreference);

        if (request.ImpatienceLevel < 1 || request.ImpatienceLevel > 5)
         return new ErrorResult(Messages.InvalidImpatienceLevel);

        // payment discipline: optional like the risk preference (null = not answered, PUT replaces the whole
        // profile so an omitted answer is cleared); a sent value must match exactly (upper case)
        if (!IsAllowedOrNull(request.BillsOnTime, FinancialProfile.BillsOnTimeValues)
            || !IsAllowedOrNull(request.MinimumPaymentMonths, FinancialProfile.MinimumPaymentMonthsValues)
            || !IsAllowedOrNull(request.LatePayments, FinancialProfile.LatePaymentsValues))
         return new ErrorResult(Messages.InvalidPaymentDiscipline);

        if (request.IncomeDay is < 1 or > 31)
         return new ErrorResult(Messages.InvalidIncomeDay);

        if (!AreValidPayments(request.MonthlyPayments))
         return new ErrorResult(Messages.InvalidMonthlyPayments);

            var entity= MapToEntity(id, request);
        // the breakdown, when given, is the source of the totals; the sums must still fit the columns
        if (entity.MonthlyExpenses > FinancialProfile.MaxAmount || entity.MonthlyDebtPayment > FinancialProfile.MaxAmount)
         return new ErrorResult(Messages.AmountTooLarge);

            await _financialProfileDal.UpsertAsync(entity);
            return new SuccessResult(Messages.FinancialProfileSaved);
        
    }

    public async Task<IResult> DeleteAsync(string id)
    {
        var financialProfile = await _financialProfileDal.GetAsync(x => x.UserId == id);
        if (financialProfile == null)
        {
            return new ErrorResult(Messages.FinancialProfileNotFound);
        }
        await _financialProfileDal.DeleteAsync(financialProfile);
        return new SuccessResult(Messages.FinancialProfileDeleted);
    }

    private static FinancialProfileResponse MapToResponse(FinancialProfile entity) => new()
    {
        Id = entity.Id,
        UserId = entity.UserId,
        MonthlyIncome = entity.MonthlyIncome,
        MonthlyExpenses = entity.MonthlyExpenses,
        MonthlyDebtPayment = entity.MonthlyDebtPayment,
        TotalDebt = entity.TotalDebt,
        CashReserve = entity.CashReserve,
        InvestmentAmount = entity.InvestmentAmount,
        RiskPreference = entity.RiskPreference,
        ImpatienceLevel = entity.ImpatienceLevel,
        BillsOnTime = entity.BillsOnTime,
        MinimumPaymentMonths = entity.MinimumPaymentMonths,
        LatePayments = entity.LatePayments,
        IncomeDay = entity.IncomeDay,
        MonthlyPayments = entity.MonthlyPayments
            .OrderBy(p => p.SortOrder)
            .Select(p => new MonthlyPaymentDto { Category = p.Category, Name = p.Name, Amount = p.Amount, DueDay = p.DueDay })
            .ToList(),
        CreatedAt = entity.CreatedAt,
        UpdatedAt = entity.UpdatedAt
    };

     private static FinancialProfile MapToEntity(string userId, UpsertFinancialProfileRequest request)
    {
        var payments = (request.MonthlyPayments ?? new List<MonthlyPaymentDto>())
            .Select((p, index) => new MonthlyPayment
            {
                Category = p.Category,
                Name = string.IsNullOrWhiteSpace(p.Name) ? null : p.Name.Trim(),
                Amount = p.Amount,
                DueDay = p.DueDay,
                SortOrder = index
            })
            .ToList();

        // the totals follow the breakdown, group by group: a list with only rent and bills sets the expenses and
        // leaves the sent installment alone.
        //example lets say rent 15000 (day 1), bills 2500 (day 20), loan 4000 (CREDIT, day 5)
        //-> MonthlyExpenses = 17500, MonthlyDebtPayment = 4000
        var expenseItems = payments.Where(p => p.Category != MonthlyPayment.CreditCategory).ToList();
        var creditItems = payments.Where(p => p.Category == MonthlyPayment.CreditCategory).ToList();

        return new FinancialProfile
        {
        UserId = userId,
        MonthlyIncome = request.MonthlyIncome,
        MonthlyExpenses = expenseItems.Count > 0 ? expenseItems.Sum(p => p.Amount) : request.MonthlyExpenses,
        MonthlyDebtPayment = creditItems.Count > 0 ? creditItems.Sum(p => p.Amount) : request.MonthlyDebtPayment,
        TotalDebt = request.TotalDebt,
        CashReserve = request.CashReserve,
        InvestmentAmount = request.InvestmentAmount,
        RiskPreference = request.RiskPreference,
        ImpatienceLevel = request.ImpatienceLevel,
        BillsOnTime = request.BillsOnTime,
        MinimumPaymentMonths = request.MinimumPaymentMonths,
        LatePayments = request.LatePayments,
        IncomeDay = request.IncomeDay,
        MonthlyPayments = payments,
        UpdatedAt = DateTime.UtcNow
        };
    }

    private static bool AreValidPayments(List<MonthlyPaymentDto>? payments)
    {
        if (payments == null) return true;
        if (payments.Count > MonthlyPayment.MaxPerProfile) return false;
        return payments.All(p =>
            p != null
            && MonthlyPayment.Categories.Contains(p.Category)
            && p.Amount > 0 && p.Amount <= FinancialProfile.MaxAmount
            && p.DueDay is null or (>= 1 and <= 31)
            && (p.Name == null || p.Name.Trim().Length <= MonthlyPayment.NameMaxLength));
    }

    private static bool IsAllowedOrNull(string? value, string[] allowed)
        => value == null || allowed.Contains(value);

    public async Task<IDataResult<FinancialIqCalculateResponse>> CalculateIqAsync(string userId)
    {
        var profile = await _financialProfileDal.GetAsync(x => x.UserId == userId);
        if (profile == null)
        {
            return new ErrorDataResult<FinancialIqCalculateResponse>(Messages.FinancialProfileNotFound);
        }
        var iqRequest = new FinancialIqCalculateRequest
        {   UserId = profile.UserId,
            MonthlyIncome = profile.MonthlyIncome,
            MonthlyExpenses = profile.MonthlyExpenses,
            MonthlyDebtPayment = profile.MonthlyDebtPayment,
            CashReserve = profile.CashReserve,
            // IQ uses both: net debt (debt - cash - investments) for the extreme-debt rule,
            // and half of the investments as emergency reserve
            TotalDebt = profile.TotalDebt,
            InvestmentAmount = profile.InvestmentAmount,
            // the risk preference is not sent: scoring v2 does not use a self-reported risk.
            // the payment discipline answers are not sent either: collected and shown only, not scored yet
            ImpatienceLevel = profile.ImpatienceLevel
        };
        return await _financialIqClient.CalculateAsync(iqRequest);
    }

    public async Task<IDataResult<System.Text.Json.JsonElement?>> GetDebtPayoffAsync(string userId, decimal? monthlyInterestRate)
    {
        // checked here as well as in IQ: a wrong rate is the caller's mistake (400), while anything IQ rejects
        // reaches the client as 502 (an upstream failure)
        if (monthlyInterestRate is < 0 or > 1)
            return new ErrorDataResult<System.Text.Json.JsonElement?>(Messages.InvalidMonthlyInterestRate);

        var profile = await _financialProfileDal.GetAsync(x => x.UserId == userId);
        if (profile == null)
            return new ErrorDataResult<System.Text.Json.JsonElement?>(Messages.FinancialProfileNotFound);

        // the profile's own numbers: the total debt and the installment paid towards it every month
        return await _financialIqClient.GetDebtPayoffAsync(new FinancialIqDebtPayoffRequest
        {
            TotalDebt = profile.TotalDebt,
            MonthlyPayment = profile.MonthlyDebtPayment,
            MonthlyInterestRate = monthlyInterestRate
        });
    }
}