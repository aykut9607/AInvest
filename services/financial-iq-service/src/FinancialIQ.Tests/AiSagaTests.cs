using FinancialIQ.Api.Application.Concrete;
using FinancialIQ.Api.Domain.Entities;
using FinancialIQ.Api.Domain.Events;
using FinancialIQ.Api.Infrastructure.Abstract;

namespace FinancialIQ.Tests;

// Faz 4 saga: PENDING_AI -> COMPLETE (ai.insight.generated.v1) / INVALIDATED + financial-iq.invalidated.v1
// (ai.insight.failed.v1); answers about another resultVersion are ignored
public class AiSagaTests
{
    private readonly EventTestRig _rig = new();

    // --- the pure state machine ---

    [Fact]
    public void Decide_PendingStateOfTheCurrentResult_IsApplied()
        => Assert.Equal(AiSaga.Decision.Apply, AiSaga.Decide(7, State(7, AiStatuses.PendingAi), 7));

    [Fact]
    public void Decide_AnswerForAnOlderResult_IsStale()
        => Assert.Equal(AiSaga.Decision.IgnoreStale, AiSaga.Decide(8, State(8, AiStatuses.PendingAi), 7));

    [Fact]
    public void Decide_NoResultAtAll_IsStale()
        => Assert.Equal(AiSaga.Decision.IgnoreStale, AiSaga.Decide(null, null, 7));

    [Theory]
    [InlineData(AiStatuses.Complete)]
    [InlineData(AiStatuses.Invalidated)]
    public void Decide_FinishedSaga_IsNotChangedAgain(string status)
        => Assert.Equal(AiSaga.Decision.IgnoreNotPending, AiSaga.Decide(7, State(7, status), 7));

    [Fact]
    public void Decide_ResultCalculatedWithoutSaga_IsNotPending()
        => Assert.Equal(AiSaga.Decision.IgnoreNotPending, AiSaga.Decide(7, null, 7));

    [Fact]
    public void Decide_StateLeftFromAnEarlierResult_IsNotPending()
        // the result was recalculated with Kafka off: the PENDING_AI row still points at version 6
        => Assert.Equal(AiSaga.Decision.IgnoreNotPending, AiSaga.Decide(7, State(6, AiStatuses.PendingAi), 7));

    // --- the saga through IqSagaManager / IqEventHandler ---

    [Fact]
    public async Task Generated_ForTheCurrentVersion_CompletesAndStoresTheExplanation()
    {
        var version = await Calculate("u1");

        var outcome = await _rig.Handler.HandleAsync(EventTypes.AiInsightGenerated,
            EventTestRig.InsightEvent(Guid.NewGuid(), EventTypes.AiInsightGenerated, "u1", version, "Reserve is short."));

        Assert.Equal(EventHandlingOutcome.Processed, outcome);
        Assert.Equal(AiStatuses.Complete, _rig.Events.AiStates["u1"].AiStatus);
        Assert.Equal("Reserve is short.", _rig.Events.AiStates["u1"].AiExplanation);
        // /latest shows the state, so its cache entry must go
        Assert.Contains("u1", _rig.Cache.Invalidated);
        // only the calculated event, no compensation
        Assert.Single(_rig.Events.Outbox);
    }

    [Fact]
    public async Task Failed_ForTheCurrentVersion_InvalidatesAndPublishesTheCompensation()
    {
        var version = await Calculate("u1");
        var failedId = Guid.NewGuid();

        var outcome = await _rig.Handler.HandleAsync(EventTypes.AiInsightFailed,
            EventTestRig.InsightEvent(failedId, EventTypes.AiInsightFailed, "u1", version));

        Assert.Equal(EventHandlingOutcome.Processed, outcome);
        Assert.Equal(AiStatuses.Invalidated, _rig.Events.AiStates["u1"].AiStatus);
        Assert.Null(_rig.Events.AiStates["u1"].AiExplanation);

        var compensation = _rig.Events.Outbox.Last();
        Assert.Equal(EventTypes.IqInvalidated, compensation.EventType);
        Assert.Equal("u1", compensation.MessageKey);
        var payload = EventEnvelope.TryParse(compensation.Payload)!.Payload;
        Assert.Equal(version, payload.GetProperty("resultVersion").GetInt64());
        Assert.Equal("LLM_UNAVAILABLE", payload.GetProperty("reason").GetString());
        Assert.Equal(failedId, payload.GetProperty("causeEventId").GetGuid());
    }

    [Fact]
    public async Task Insight_ForAnOlderVersion_IsIgnored_AndTheNewSagaStaysPending()
    {
        var oldVersion = await Calculate("u1");
        await Calculate("u1");

        var outcome = await _rig.Handler.HandleAsync(EventTypes.AiInsightGenerated,
            EventTestRig.InsightEvent(Guid.NewGuid(), EventTypes.AiInsightGenerated, "u1", oldVersion));

        Assert.Equal(EventHandlingOutcome.Ignored, outcome);
        Assert.Equal(AiStatuses.PendingAi, _rig.Events.AiStates["u1"].AiStatus);
        Assert.Null(_rig.Events.AiStates["u1"].AiExplanation);
    }

    [Fact]
    public async Task FailedAfterComplete_DoesNotUndoTheExplanation()
    {
        var version = await Calculate("u1");
        await _rig.Handler.HandleAsync(EventTypes.AiInsightGenerated,
            EventTestRig.InsightEvent(Guid.NewGuid(), EventTypes.AiInsightGenerated, "u1", version));

        var outcome = await _rig.Handler.HandleAsync(EventTypes.AiInsightFailed,
            EventTestRig.InsightEvent(Guid.NewGuid(), EventTypes.AiInsightFailed, "u1", version));

        Assert.Equal(EventHandlingOutcome.Ignored, outcome);
        Assert.Equal(AiStatuses.Complete, _rig.Events.AiStates["u1"].AiStatus);
        Assert.DoesNotContain(_rig.Events.Outbox, m => m.EventType == EventTypes.IqInvalidated);
    }

    [Fact]
    public async Task SameInsightTwice_IsAppliedOnce()
    {
        var version = await Calculate("u1");
        var message = EventTestRig.InsightEvent(Guid.NewGuid(), EventTypes.AiInsightFailed, "u1", version);

        Assert.Equal(EventHandlingOutcome.Processed, await _rig.Handler.HandleAsync(EventTypes.AiInsightFailed, message));
        Assert.Equal(EventHandlingOutcome.Duplicate, await _rig.Handler.HandleAsync(EventTypes.AiInsightFailed, message));

        Assert.Single(_rig.Events.Outbox, m => m.EventType == EventTypes.IqInvalidated);
    }

    [Fact]
    public async Task Insight_ForAUserWithoutResult_IsIgnored()
    {
        var outcome = await _rig.Saga.HandleInsightAsync(EventEnvelope.TryParse(
            EventTestRig.InsightEvent(Guid.NewGuid(), EventTypes.AiInsightGenerated, "nobody", 1))!);

        Assert.Equal(SagaOutcome.Ignored, outcome);
        Assert.Empty(_rig.Cache.Invalidated);
    }

    [Fact]
    public async Task GeneratedWithoutResultVersion_IsPoison()
    {
        var message = $$$"""
            {"event_id":"{{{Guid.NewGuid()}}}","event_type":"ai.insight.generated.v1","occurred_at":"2026-12-08T10:00:00Z",
             "user_id":"u1","correlation_id":"c","payload":{"explanation":"x"}}
            """;

        Assert.Equal(EventHandlingOutcome.Poison, await _rig.Handler.HandleAsync(EventTypes.AiInsightGenerated, message));
    }

    // a profile event scored for the user; returns the new result's version
    private async Task<long> Calculate(string userId)
    {
        await _rig.Handler.HandleAsync(EventTypes.ProfileUpdated, EventTestRig.ProfileEvent(Guid.NewGuid(), userId));
        return _rig.Events.CurrentVersion(userId);
    }

    private static IqAiStatus State(long version, string status) => new()
    {
        UserId = "u1",
        ResultVersion = version,
        AiStatus = status
    };
}
