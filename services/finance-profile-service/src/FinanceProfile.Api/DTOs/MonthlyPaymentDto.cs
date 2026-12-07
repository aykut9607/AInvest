using FinanceProfile.Api.Domain.Common;

namespace FinanceProfile.Api.DTOs;

// one monthly payment in the profile request and response (see Domain/Entities/MonthlyPayment.cs)
public class MonthlyPaymentDto : IDto
{
    // RENT, HOME, CAR, BILLS, CREDIT or OTHER
    public string Category { get; set; } = string.Empty;

    public string? Name { get; set; }

    public decimal Amount { get; set; }

    // 1-31, null = no fixed day (spread over the month)
    public int? DueDay { get; set; }
}
