using System.Text.Json;
using FinanceProfile.Api.Application.Abstract;
using FinanceProfile.Api.Domain.Entities;
using FinanceProfile.Api.DTOs;
using FinanceProfile.Api.Infrastructure.Messaging;
using Microsoft.Extensions.Options;

namespace FinanceProfile.Api.Application.Concrete;

public class ProfileEventOutbox : IProfileEventOutbox
{
    public const string ProfileUpdatedEventType = "finance.profile.updated.v1";

    // camelCase like the REST response, so the payload is field for field the `data` of GET /api/Profiles/{userId}
    private static readonly JsonSerializerOptions PayloadJson = new(JsonSerializerDefaults.Web);

    private readonly ICorrelationIdAccessor _correlation;
    private readonly TimeProvider _clock;

    public ProfileEventOutbox(IOptions<KafkaOptions> options, ICorrelationIdAccessor correlation, TimeProvider clock)
    {
        Enabled = options.Value.Enabled;
        _correlation = correlation;
        _clock = clock;
    }

    public bool Enabled { get; }

    public OutboxMessage ProfileUpdated(FinancialProfileResponse profile) => new()
    {
        EventId = Guid.NewGuid(),
        EventType = ProfileUpdatedEventType,
        AggregateKey = profile.UserId,
        // the request's id links the HTTP call and everything the event causes in IQ, AI and Notification
        CorrelationId = _correlation.CorrelationId ?? Guid.NewGuid().ToString(),
        Payload = JsonSerializer.Serialize(profile, PayloadJson),
        OccurredAt = profile.UpdatedAt.Kind == DateTimeKind.Utc ? profile.UpdatedAt : _clock.GetUtcNow().UtcDateTime
    };
}
