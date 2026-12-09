namespace FinancialIQ.Api.Domain.Events;

// Kafka events v1 (contracts/events, draft pending approval). Topic name = event type, message key = user id
public static class EventTypes
{
    // consumed
    public const string ProfileUpdated = "finance.profile.updated.v1";
    public const string AiInsightGenerated = "ai.insight.generated.v1";
    public const string AiInsightFailed = "ai.insight.failed.v1";

    // produced (through the outbox)
    public const string IqCalculated = "financial-iq.calculated.v1";
    public const string IqInvalidated = "financial-iq.invalidated.v1";

    public static readonly IReadOnlyList<string> Consumed = [ProfileUpdated, AiInsightGenerated, AiInsightFailed];
}
