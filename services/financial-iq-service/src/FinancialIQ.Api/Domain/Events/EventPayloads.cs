using System.Text.Json;

namespace FinancialIQ.Api.Domain.Events;

// finance.profile.updated.v1: the full profile, same shape as GET /api/Profiles/{userId} data. Only the fields the
// score needs are read; everything else (monthlyPayments, incomeDay, payment discipline answers ...) is ignored here
// because the totals already include the payment items
public sealed class ProfileUpdatedPayload
{
    public string? UserId { get; set; }
    public decimal MonthlyIncome { get; set; }
    public decimal MonthlyExpenses { get; set; }
    public decimal MonthlyDebtPayment { get; set; }
    public decimal TotalDebt { get; set; }
    public decimal CashReserve { get; set; }
    public decimal InvestmentAmount { get; set; }
    public int ImpatienceLevel { get; set; } = 3;
    public DateTime? UpdatedAt { get; set; }
}

// financial-iq.calculated.v1 (IQ -> AI); causeEventId = the profile event, null when the REST calculate triggered it
public sealed record IqCalculatedPayload(
    Guid ResultId, int Score, string Segment, JsonElement FactorBreakdown, string ScoringVersion,
    long ResultVersion, DateTime CalculatedAt, Guid? CauseEventId);

// ai.insight.generated.v1 (AI -> IQ)
public sealed class AiInsightGeneratedPayload
{
    public Guid? IqEventId { get; set; }
    public long? ResultVersion { get; set; }
    public string? Explanation { get; set; }
    public string? Model { get; set; }
    public bool? NumbersVerified { get; set; }
    public bool? FallbackUsed { get; set; }
    public string? FallbackReason { get; set; }
}

// ai.insight.failed.v1 (AI -> IQ)
public sealed class AiInsightFailedPayload
{
    public Guid? IqEventId { get; set; }
    public long? ResultVersion { get; set; }
    public string? Reason { get; set; }
}

// financial-iq.invalidated.v1 (IQ -> anyone): the compensation step; causeEventId = the ai.insight.failed.v1 event
public sealed record IqInvalidatedPayload(long ResultVersion, string Reason, Guid CauseEventId);
