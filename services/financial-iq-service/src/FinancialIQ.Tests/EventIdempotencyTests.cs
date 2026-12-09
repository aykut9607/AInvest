using System.Text.Json;
using FinancialIQ.Api.Application.Concrete;
using FinancialIQ.Api.Application.Constants;
using FinancialIQ.Api.Domain.Dtos;
using FinancialIQ.Api.Domain.Entities;
using FinancialIQ.Api.Domain.Events;

namespace FinancialIQ.Tests;

// Faz 4: finance.profile.updated.v1 -> score -> financial-iq.calculated.v1, exactly once per event id
public class EventIdempotencyTests
{
    private readonly EventTestRig _rig = new();

    [Fact]
    public async Task SameProfileEventTwice_IsScoredOnce_AndSecondIsSkipped()
    {
        var eventId = Guid.NewGuid();
        var message = EventTestRig.ProfileEvent(eventId, "u1");

        var first = await _rig.Handler.HandleAsync(EventTypes.ProfileUpdated, message);
        var second = await _rig.Handler.HandleAsync(EventTypes.ProfileUpdated, message);

        Assert.Equal(EventHandlingOutcome.Processed, first);
        Assert.Equal(EventHandlingOutcome.Duplicate, second);
        Assert.Single(_rig.Events.History);
        Assert.Single(_rig.Events.Outbox);
        Assert.Contains(eventId, _rig.Events.Processed);
    }

    [Fact]
    public async Task TwoDifferentProfileEvents_AreBothScored()
    {
        await _rig.Handler.HandleAsync(EventTypes.ProfileUpdated, EventTestRig.ProfileEvent(Guid.NewGuid(), "u1"));
        await _rig.Handler.HandleAsync(EventTypes.ProfileUpdated, EventTestRig.ProfileEvent(Guid.NewGuid(), "u1"));

        Assert.Equal(2, _rig.Events.History.Count);
        Assert.Equal(2, _rig.Events.Outbox.Count);
    }

    [Fact]
    public async Task ProfileEvent_PublishesCalculatedEvent_WithTheProfileEventAsCause()
    {
        var eventId = Guid.NewGuid();
        await _rig.Handler.HandleAsync(EventTypes.ProfileUpdated, EventTestRig.ProfileEvent(eventId, "u1"));

        var row = Assert.Single(_rig.Events.Outbox);
        Assert.Equal(EventTypes.IqCalculated, row.EventType);
        Assert.Equal("u1", row.MessageKey);

        var envelope = EventEnvelope.TryParse(row.Payload)!;
        Assert.Equal(row.EventId, envelope.EventId);
        Assert.Equal("corr-1", envelope.CorrelationId);
        var payload = envelope.Payload;
        // same profile as FinancialIqManagerTests.Medium_ShouldReturnMediumSegment: 69, MEDIUM
        Assert.Equal(69, payload.GetProperty("score").GetInt32());
        Assert.Equal("MEDIUM", payload.GetProperty("segment").GetString());
        Assert.Equal(eventId, payload.GetProperty("causeEventId").GetGuid());
        Assert.Equal(_rig.Events.CurrentVersion("u1"), payload.GetProperty("resultVersion").GetInt64());
        Assert.Equal("v3", payload.GetProperty("factorBreakdown").GetProperty("version").GetString());
        Assert.Equal(AiStatuses.PendingAi, _rig.Events.AiStates["u1"].AiStatus);
    }

    [Fact]
    public async Task Envelope_IsSnakeCase_AndPayloadCamelCase()
    {
        await _rig.Handler.HandleAsync(EventTypes.ProfileUpdated, EventTestRig.ProfileEvent(Guid.NewGuid(), "u1"));

        using var json = JsonDocument.Parse(_rig.Events.Outbox[0].Payload);
        var root = json.RootElement;
        foreach (var name in new[] { "event_id", "event_type", "occurred_at", "user_id", "correlation_id", "payload" })
            Assert.True(root.TryGetProperty(name, out _), name);
        foreach (var name in new[] { "resultId", "score", "segment", "factorBreakdown", "scoringVersion", "resultVersion", "calculatedAt", "causeEventId" })
            Assert.True(root.GetProperty("payload").TryGetProperty(name, out _), name);
        Assert.EndsWith("Z", root.GetProperty("payload").GetProperty("calculatedAt").GetString());
    }

    [Fact]
    public async Task RestCalculate_WithKafkaOn_GoesThroughTheOutbox_WithoutCause()
    {
        var result = await _rig.Commands().CalculateAsync(Request("u1"), "corr-rest");

        Assert.True(result.Success);
        Assert.Equal(AiStatuses.PendingAi, result.Data!.AiStatus);
        Assert.Empty(_rig.PlainDal.Stored);
        var envelope = EventEnvelope.TryParse(Assert.Single(_rig.Events.Outbox).Payload)!;
        Assert.Equal("corr-rest", envelope.CorrelationId);
        Assert.Equal(JsonValueKind.Null, envelope.Payload.GetProperty("causeEventId").ValueKind);
        // REST calls have no event id to dedupe on
        Assert.Empty(_rig.Events.Processed);
    }

    [Fact]
    public async Task RestCalculate_WithKafkaOff_UsesTheOldPath_AndNoEvent()
    {
        var result = await _rig.Commands(kafkaEnabled: false).CalculateAsync(Request("u1"));

        Assert.True(result.Success);
        Assert.Null(result.Data!.AiStatus);
        Assert.Single(_rig.PlainDal.Stored);
        Assert.Empty(_rig.Events.Outbox);
        Assert.Empty(_rig.Events.AiStates);
    }

    [Fact]
    public async Task RestCalculate_WithKafkaOff_ResponseJson_HasNoAiFields()
    {
        var result = await _rig.Commands(kafkaEnabled: false).CalculateAsync(Request("u1"));

        var json = JsonSerializer.Serialize(result.Data, new JsonSerializerOptions(JsonSerializerDefaults.Web));
        Assert.DoesNotContain("aiStatus", json);
        Assert.DoesNotContain("aiExplanation", json);
    }

    [Theory]
    [InlineData("not json at all")]
    [InlineData("{}")]
    [InlineData("{\"event_id\":\"00000000-0000-0000-0000-000000000000\",\"event_type\":\"finance.profile.updated.v1\",\"user_id\":\"u1\",\"payload\":{}}")]
    [InlineData("")]
    [InlineData(null)]
    public async Task PoisonMessage_IsSkipped_WithoutThrowing(string? value)
    {
        var outcome = await _rig.Handler.HandleAsync(EventTypes.ProfileUpdated, value);

        Assert.Equal(EventHandlingOutcome.Poison, outcome);
        Assert.Empty(_rig.Events.History);
    }

    [Fact]
    public async Task EventOnTheWrongTopic_IsPoison()
    {
        var outcome = await _rig.Handler.HandleAsync(EventTypes.AiInsightGenerated, EventTestRig.ProfileEvent(Guid.NewGuid(), "u1"));

        Assert.Equal(EventHandlingOutcome.Poison, outcome);
        Assert.Empty(_rig.Events.History);
    }

    [Fact]
    public async Task ProfileThatCannotBeScored_IsPoison_AndNothingIsStored()
    {
        var outcome = await _rig.Handler.HandleAsync(EventTypes.ProfileUpdated, EventTestRig.ProfileEvent(Guid.NewGuid(), "u1", monthlyIncome: 0));

        Assert.Equal(EventHandlingOutcome.Poison, outcome);
        Assert.Empty(_rig.Events.History);
        // not recorded as processed either: the transaction never started
        Assert.Empty(_rig.Events.Processed);
    }

    [Fact]
    public async Task DuplicateEvent_ReturnsTheSkipMessage_FromTheCommandService()
    {
        var eventId = Guid.NewGuid();
        var commands = _rig.Commands();
        await commands.CalculateFromEventAsync(Request("u1"), eventId, "c");

        var again = await commands.CalculateFromEventAsync(Request("u1"), eventId, "c");

        Assert.False(again.Success);
        Assert.Equal(Messages.EventAlreadyProcessed, again.Message);
        Assert.Single(_rig.Events.History);
    }

    private static CalculateRequest Request(string userId) => new()
    {
        UserId = userId,
        MonthlyIncome = 10000,
        MonthlyExpenses = 4000,
        MonthlyDebtPayment = 1000,
        CashReserve = 24000
    };
}
