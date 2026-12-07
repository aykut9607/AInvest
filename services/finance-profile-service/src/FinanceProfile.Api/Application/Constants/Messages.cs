namespace FinanceProfile.Api.Application.Constants;

public static class Messages
{
    
    // CRUD - success
    public const string FinancialProfileListed = "Financial profiles listed successfully.";
    public const string FinancialProfileRetrieved = "Financial profile retrieved successfully.";
    public const string FinancialProfileSaved = "Financial profile saved successfully.";    
    public const string FinancialProfileDeleted = "Financial profile deleted successfully.";

    // Not found
    public const string FinancialProfileNotFound = "Financial profile not found.";

    // Validation / business rules
    public const string InvalidMonthlyIncome = "Monthly income must be greater than zero.";
    public const string NegativeAmountNotAllowed = "Monetary fields cannot be negative.";
    public const string AmountTooLarge = "Monetary fields must be at most 999,999,999,999,999.";
    public const string InvalidRiskPreference = "Risk preference must be one of the allowed values.";
    public const string InvalidPaymentDiscipline = "Payment discipline answers (billsOnTime, minimumPaymentMonths, latePayments) must be one of the allowed values.";
    public const string InvalidMonthlyPayments = "Monthly payments: at most 30 items, category one of RENT, HOME, CAR, BILLS, CREDIT, OTHER, amount greater than zero, due day 1-31 and name at most 60 characters.";
    public const string InvalidIncomeDay = "Income day must be between 1 and 31.";
    public const string InvalidImpatienceLevel = "Impatience level must be between 1 and 5.";
    public const string InvalidUserId = "User id is required and must be at most 100 characters.";

    // Financial IQ service (upstream) failures - returned as 502, the client did nothing wrong
    public const string FinancialIqServiceUnavailable = "Financial IQ service is unavailable. Please try again later.";
    public const string FinancialIqCalculationFailed = "Financial IQ service could not calculate the score.";
    public const string FinancialIqEmptyResult = "Financial IQ service returned an empty result.";
    public const string FinancialIqCalculated = "Financial IQ calculation successful.";

    // debt payoff schedule (computed by the IQ service)
    public const string InvalidMonthlyInterestRate = "Monthly interest rate must be between 0 and 1 (0.035 = 3.5% a month).";
    public const string DebtPayoffFailed = "Financial IQ service could not calculate the debt payoff.";
    public const string DebtPayoffCalculated = "Debt payoff schedule calculated successfully.";
}