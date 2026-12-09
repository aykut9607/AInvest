using FinanceProfile.Api.Domain.Entities;
using FinanceProfile.Api.DTOs;

namespace FinanceProfile.Api.Application.Abstract;

// builds the outbox rows of the profile events (Faz 4, contracts/events/finance.profile.updated.v1.schema.json)
public interface IProfileEventOutbox
{
    // Kafka:Enabled; false = no outbox row is written and the service behaves exactly as before Faz 4
    bool Enabled { get; }

    // the whole profile as GET /api/Profiles/{userId} returns it becomes the payload
    OutboxMessage ProfileUpdated(FinancialProfileResponse profile);
}
