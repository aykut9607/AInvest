using FinancialIQ.Api.Domain.Entities;

namespace FinancialIQ.Api.Application.Concrete;

// The AI explanation saga of one result, as a pure state machine (no database: the DAL reads the state under a lock,
// asks Decide, writes the answer). IQ owns the state:
//   calculate (REST or profile event) -> PENDING_AI + financial-iq.calculated.v1
//   ai.insight.generated.v1 for the same resultVersion -> COMPLETE (explanation stored)
//   ai.insight.failed.v1   for the same resultVersion -> INVALIDATED + financial-iq.invalidated.v1 (compensation)
// An answer about any other resultVersion is ignored: the result was recalculated meanwhile and a newer saga runs.
public static class AiSaga
{
    public enum Decision
    {
        Apply,
        // the answer's resultVersion is not the current result's (or there is no result at all)
        IgnoreStale,
        // no saga for the current result (calculated while Kafka was off) or it already finished
        IgnoreNotPending
    }

    public static Decision Decide(long? currentResultVersion, IqAiStatus? state, long insightResultVersion)
    {
        if (currentResultVersion == null || currentResultVersion != insightResultVersion)
            return Decision.IgnoreStale;

        if (state == null || state.ResultVersion != currentResultVersion || state.AiStatus != AiStatuses.PendingAi)
            return Decision.IgnoreNotPending;

        return Decision.Apply;
    }

    // the state an applied answer moves to
    public static string TargetStatus(bool succeeded) => succeeded ? AiStatuses.Complete : AiStatuses.Invalidated;
}
