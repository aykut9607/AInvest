using FinancialIQ.Api.Application.Constants;
using FinancialIQ.Api.Application.Concrete;
using FinancialIQ.Api.Domain.Dtos;
using FinancialIQ.Api.Domain.Events;

namespace FinancialIQ.Tests;

// One profile save reaches IQ twice when Kafka is on: Finance's REST calculate-iq call (header X-Source-Event-Id) and
// the finance.profile.updated.v1 event. Both carry the same event id, so the save is scored exactly once.
public class SourceEventIdTests
{
    private readonly EventTestRig _rig = new();
    private readonly Guid _eventId = Guid.NewGuid();

    [Fact]
    public async Task RestThenEvent_OneHistoryRow_OneCalculatedEvent()
    {
        var rest = await _rig.Commands().CalculateAsync(Request(), "corr", _eventId);
        var outcome = await _rig.Handler.HandleAsync(EventTypes.ProfileUpdated, EventTestRig.ProfileEvent(_eventId, "u1"));

        Assert.True(rest.Success);
        Assert.Equal(EventHandlingOutcome.Duplicate, outcome);
        AssertScoredOnce();
    }

    [Fact]
    public async Task EventThenRest_OneHistoryRow_OneCalculatedEvent_AndRestGetsTheCurrentResult()
    {
        await _rig.Handler.HandleAsync(EventTypes.ProfileUpdated, EventTestRig.ProfileEvent(_eventId, "u1"));
        var versionAfterEvent = _rig.Events.CurrentVersion("u1");

        var rest = await _rig.Commands().CalculateAsync(Request(), "corr", _eventId);

        Assert.True(rest.Success);
        Assert.Equal(Messages.FinancialIqResultAlreadyCalculated, rest.Message);
        // the result the event saved (same profile as ProfileEvent: 69, MEDIUM), not a new one
        Assert.Equal(69, rest.Data!.Score);
        Assert.Equal(versionAfterEvent, rest.Data.ResultVersion);
        AssertScoredOnce();
    }

    [Fact]
    public async Task RestWithHeader_CalculatedEventNamesTheProfileEventAsCause()
    {
        await _rig.Commands().CalculateAsync(Request(), "corr", _eventId);

        var payload = EventEnvelope.TryParse(Assert.Single(_rig.Events.Outbox).Payload)!.Payload;
        Assert.Equal(_eventId, payload.GetProperty("causeEventId").GetGuid());
    }

    [Fact]
    public async Task RestWithoutHeader_ScoresEveryCall_AsToday()
    {
        await _rig.Commands().CalculateAsync(Request());
        await _rig.Commands().CalculateAsync(Request());

        Assert.Equal(2, _rig.Events.History.Count);
        Assert.Empty(_rig.Events.Processed);
    }

    [Fact]
    public async Task HeaderWithKafkaOff_ChangesNothing()
    {
        await _rig.Commands(kafkaEnabled: false).CalculateAsync(Request(), null, _eventId);
        await _rig.Commands(kafkaEnabled: false).CalculateAsync(Request(), null, _eventId);

        Assert.Single(_rig.PlainDal.Stored);
        Assert.Empty(_rig.Events.Processed);
        Assert.Empty(_rig.Events.Outbox);
    }

    private void AssertScoredOnce()
    {
        Assert.Single(_rig.Events.History);
        Assert.Single(_rig.Events.Outbox, m => m.EventType == EventTypes.IqCalculated);
        Assert.Contains(_eventId, _rig.Events.Processed);
    }

    // the same profile ProfileEvent carries
    private static CalculateRequest Request() => new()
    {
        UserId = "u1",
        MonthlyIncome = 50000,
        MonthlyExpenses = 30000,
        MonthlyDebtPayment = 8000,
        TotalDebt = 200000,
        CashReserve = 60000,
        ImpatienceLevel = 4
    };
}
