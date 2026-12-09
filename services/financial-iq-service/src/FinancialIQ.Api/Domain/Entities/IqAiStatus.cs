using FinancialIQ.Api.Domain.Common;

namespace FinancialIQ.Api.Domain.Entities;

// the AI saga state of a user's latest result (one row per user, Faz 4).
// It is a separate table, not two more columns on financial_iq_results, on purpose: row_version (the API's
// resultVersion) changes on EVERY update of a row, so storing the AI's answer on the result row would give the result
// a new version although the score did not change, and everything that compares resultVersion (Portfolio's "stale"
// check, the AI's own insight) would see a different result. ResultVersion says which result the state belongs to;
// /latest only shows the state when it matches the current result.
public class IqAiStatus : IEntity
{
    public const int AiStatusMaxLength = 20;

    public string UserId { get; set; } = string.Empty;
    // the resultVersion (CONVERT(bigint, row_version)) of the result this state is about
    public long ResultVersion { get; set; }
    // PENDING_AI / COMPLETE / INVALIDATED (AiStatuses)
    public string AiStatus { get; set; } = string.Empty;
    // the AI's explanation once COMPLETE
    public string? AiExplanation { get; set; }
    // the financial-iq.calculated.v1 event that started this saga
    public Guid? IqEventId { get; set; }
    public DateTime UpdatedAt { get; set; } = DateTime.UtcNow;
}

public static class AiStatuses
{
    public const string PendingAi = "PENDING_AI";
    public const string Complete = "COMPLETE";
    public const string Invalidated = "INVALIDATED";
}
