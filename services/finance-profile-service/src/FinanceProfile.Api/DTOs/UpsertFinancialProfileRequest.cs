using FinanceProfile.Api.Domain.Common;

namespace FinanceProfile.Api.DTOs;

    public class UpsertFinancialProfileRequest: IDto
    {
        public decimal MonthlyIncome { get; set; }

        public decimal MonthlyExpenses { get; set; }

        public decimal MonthlyDebtPayment { get; set; }

        public decimal TotalDebt { get; set; }

        public decimal CashReserve { get; set; }

        public decimal InvestmentAmount { get; set; }

        // optional (scoring v2 does not use it); when sent it must still be LOW, MEDIUM or HIGH
        public string? RiskPreference { get; set; }

        public int ImpatienceLevel { get; set; } = 3;

        // payment discipline (optional; not sent to IQ). When sent, each must be one of the allowed values
        // (FinancialProfile.BillsOnTimeValues / MinimumPaymentMonthsValues / LatePaymentsValues)
        public string? BillsOnTime { get; set; }

        public string? MinimumPaymentMonths { get; set; }

        public string? LatePayments { get; set; }

        // optional: day of the month the salary arrives (1-31)
        public int? IncomeDay { get; set; }

        // optional breakdown of the monthly payments. When sent and not empty, the totals are taken from it:
        // MonthlyExpenses = sum of the non-CREDIT items (if any), MonthlyDebtPayment = sum of the CREDIT items (if any).
        // PUT replaces the whole profile, so leaving it out clears a saved list (like the other optional answers)
        public List<MonthlyPaymentDto>? MonthlyPayments { get; set; }
    }