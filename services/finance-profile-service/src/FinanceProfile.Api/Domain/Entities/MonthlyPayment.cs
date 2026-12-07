namespace FinanceProfile.Api.Domain.Entities;

// one regular monthly payment of a profile (rent, bills, a loan installment...). The list breaks the monthly
// expenses down and tells the Notification Service what is due on which day of the month.
public class MonthlyPayment
{
    public const int NameMaxLength = 60;
    public const int CategoryMaxLength = 20;
    public const int MaxPerProfile = 30;

    // CREDIT = loan and card installments: their total is the profile's MonthlyDebtPayment (already an IQ input of
    // its own), the other categories add up to MonthlyExpenses. This keeps an installment from being counted twice.
    public const string CreditCategory = "CREDIT";
    public static readonly string[] Categories = ["RENT", "HOME", "CAR", "BILLS", CreditCategory, "OTHER"];

    public Guid Id { get; set; }
    public Guid ProfileId { get; set; }
    public string Category { get; set; } = "OTHER";
    // the user's own label, e.g. "Elektrik"; optional
    public string? Name { get; set; }
    public decimal Amount { get; set; }
    // day of the month the payment is due (1-31; 31 means the last day in shorter months).
    // null = spread over the month (groceries, fuel...)
    public int? DueDay { get; set; }
    // keeps the order the user entered the payments in
    public int SortOrder { get; set; }
}
