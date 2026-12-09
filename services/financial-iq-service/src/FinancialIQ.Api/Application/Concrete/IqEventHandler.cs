using FinancialIQ.Api.Application.Abstract;
using FinancialIQ.Api.Application.Constants;
using FinancialIQ.Api.Domain.Dtos;
using FinancialIQ.Api.Domain.Events;
using FinancialIQ.Api.Infrastructure.Abstract;

namespace FinancialIQ.Api.Application.Concrete;

public enum EventHandlingOutcome
{
    // the effect was committed (result saved / saga step applied)
    Processed,
    // the event id was already handled: nothing written
    Duplicate,
    // handled, but nothing to change (an AI answer about an older result)
    Ignored,
    // cannot be handled ever (not an envelope, wrong type, payload does not fit, a profile that cannot be scored):
    // logged and skipped, retrying would fail the same way
    Poison
}

// Turns one Kafka message into a use case call. No Kafka types here, so it is tested without a broker; the consumer
// (KafkaConsumerService) only commits the offset after this returns. A technical error (database down) is NOT caught:
// it reaches the consumer, which retries the same message later.
public class IqEventHandler
{
    private readonly IFinancialIqCommandService _commands;
    private readonly IIqSagaService _saga;
    private readonly ILatestResultCache _cache;
    private readonly ILogger<IqEventHandler> _logger;

    public IqEventHandler(IFinancialIqCommandService commands, IIqSagaService saga, ILatestResultCache cache, ILogger<IqEventHandler> logger)
    {
        _commands = commands;
        _saga = saga;
        _cache = cache;
        _logger = logger;
    }

    public async Task<EventHandlingOutcome> HandleAsync(string topic, string? value)
    {
        var envelope = EventEnvelope.TryParse(value);
        if (envelope == null)
            return Poison(topic, null, "the message is not an event envelope");

        // the topic name is the event type; anything else is a producer bug
        if (envelope.EventType != topic)
            return Poison(topic, envelope, $"event_type '{envelope.EventType}' does not match the topic");

        return envelope.EventType switch
        {
            EventTypes.ProfileUpdated => await HandleProfileUpdatedAsync(envelope),
            EventTypes.AiInsightGenerated or EventTypes.AiInsightFailed => await HandleInsightAsync(envelope),
            _ => Poison(topic, envelope, "unknown event type")
        };
    }

    private async Task<EventHandlingOutcome> HandleProfileUpdatedAsync(EventEnvelope envelope)
    {
        var profile = envelope.PayloadAs<ProfileUpdatedPayload>();
        if (profile == null)
            return Poison(envelope.EventType, envelope, "the payload is not a profile");

        // the profile changed: whatever happens below, the cached /latest must be read again
        await _cache.InvalidateAsync(envelope.UserId);

        // same fields Finance sends to POST /calculate (FinancialProfileManager); the user is the envelope's user_id
        // (= the message key, set by Finance from the profile), never a value from inside the payload
        var request = new CalculateRequest
        {
            UserId = envelope.UserId,
            MonthlyIncome = profile.MonthlyIncome,
            MonthlyExpenses = profile.MonthlyExpenses,
            MonthlyDebtPayment = profile.MonthlyDebtPayment,
            CashReserve = profile.CashReserve,
            TotalDebt = profile.TotalDebt,
            InvestmentAmount = profile.InvestmentAmount,
            ImpatienceLevel = profile.ImpatienceLevel
        };

        var result = await _commands.CalculateFromEventAsync(request, envelope.EventId, envelope.CorrelationId);
        if (result.Success)
        {
            _logger.LogInformation("Profile event {EventId} scored for user {UserId}: {Score}",
                envelope.EventId, envelope.UserId, result.Data!.Score);
            return EventHandlingOutcome.Processed;
        }

        if (result.Message == Messages.EventAlreadyProcessed)
        {
            _logger.LogInformation("Profile event {EventId} was already processed; skipped", envelope.EventId);
            return EventHandlingOutcome.Duplicate;
        }

        // a validation error (e.g. income 0): the same profile can never be scored, retrying would not help
        return Poison(envelope.EventType, envelope, result.Message);
    }

    private async Task<EventHandlingOutcome> HandleInsightAsync(EventEnvelope envelope)
    {
        var outcome = await _saga.HandleInsightAsync(envelope);
        switch (outcome)
        {
            case null:
                return Poison(envelope.EventType, envelope, "the payload does not fit the event");
            case SagaOutcome.Applied:
                _logger.LogInformation("{EventType} {EventId} applied to user {UserId}'s result", envelope.EventType, envelope.EventId, envelope.UserId);
                return EventHandlingOutcome.Processed;
            case SagaOutcome.Duplicate:
                _logger.LogInformation("{EventType} {EventId} was already processed; skipped", envelope.EventType, envelope.EventId);
                return EventHandlingOutcome.Duplicate;
            default:
                _logger.LogInformation("{EventType} {EventId} ignored: it is about an older result or the saga is not pending",
                    envelope.EventType, envelope.EventId);
                return EventHandlingOutcome.Ignored;
        }
    }

    private EventHandlingOutcome Poison(string topic, EventEnvelope? envelope, string reason)
    {
        _logger.LogWarning("Poison message on {Topic} (event {EventId}) skipped: {Reason}", topic, envelope?.EventId, reason);
        return EventHandlingOutcome.Poison;
    }
}
