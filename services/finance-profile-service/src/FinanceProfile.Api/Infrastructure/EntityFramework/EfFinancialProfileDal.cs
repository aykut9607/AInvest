using FinanceProfile.Api.Domain.Entities;
using FinanceProfile.Api.Infrastructure.Abstract;
using Microsoft.EntityFrameworkCore;

namespace FinanceProfile.Api.Infrastructure.EntityFramework;

public class EfFinancialProfileDal : EfEntityRepositoryBase<FinancialProfile, FinanceDbContext>, IFinancialProfileDal
{
    public EfFinancialProfileDal(FinanceDbContext context) : base(context)
    {
    }

    public async Task UpsertAsync(FinancialProfile entity, Func<FinancialProfile, OutboxMessage?>? outboxMessage = null)
    {
        var existingEntity= await _context.FinancialProfiles.FirstOrDefaultAsync
        (p=> p.UserId==entity.UserId);
        var stored = existingEntity ?? entity;
        if (existingEntity == null)
        {
            entity.Id=Guid.NewGuid();
            foreach (var payment in entity.MonthlyPayments)
                payment.ProfileId = entity.Id;
            // Add (not only setting the state) so the payment list is inserted together with the profile
            await _context.FinancialProfiles.AddAsync(entity);
        }
        else
        {
            entity.Id = existingEntity.Id;
            entity.CreatedAt = existingEntity.CreatedAt;
            _context.Entry(existingEntity).CurrentValues.SetValues(entity);
            // SetValues copies columns only; the payment list is replaced as a whole (removed rows become
            // orphans and are deleted by the cascade rule in FinanceDbContext)
            existingEntity.MonthlyPayments.Clear();
            foreach (var payment in entity.MonthlyPayments)
            {
                payment.ProfileId = existingEntity.Id;
                existingEntity.MonthlyPayments.Add(payment);
            }
        }
        // transactional outbox: one SaveChanges = one transaction, so the event row exists exactly when the
        // profile change is committed (no event for a failed save, no lost event for a saved one)
        if (outboxMessage?.Invoke(stored) is { } message)
            await _context.OutboxMessages.AddAsync(message);
        await _context.SaveChangesAsync();
    }

    public async Task<Guid?> GetLatestEventIdAsync(string userId, string eventType)
        => await _context.OutboxMessages
            .Where(m => m.AggregateKey == userId && m.EventType == eventType)
            .OrderByDescending(m => m.Id)
            .Select(m => (Guid?)m.EventId)
            .FirstOrDefaultAsync();
}