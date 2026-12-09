using FinanceProfile.Api.Domain.Entities;

namespace FinanceProfile.Api.Infrastructure.Abstract;

public interface IFinancialProfileDal:IEntityRepository<FinancialProfile>
{
    // outboxMessage (optional): builds the event from the profile as it will be stored (ids and created_at filled in);
    // the row is saved in the same SaveChanges, i.e. the same database transaction, as the profile
    // the factory may return null: no event (e.g. the save changed nothing)
    public  Task UpsertAsync(FinancialProfile entity, Func<FinancialProfile, OutboxMessage?>? outboxMessage = null);

    // event_id of the user's latest outbox row of this type (published or not), null when there is none
    public Task<Guid?> GetLatestEventIdAsync(string userId, string eventType);
}
