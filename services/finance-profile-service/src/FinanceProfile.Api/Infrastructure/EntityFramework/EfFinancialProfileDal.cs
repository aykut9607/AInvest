using FinanceProfile.Api.Domain.Entities;
using FinanceProfile.Api.Infrastructure.Abstract;
using Microsoft.EntityFrameworkCore;

namespace FinanceProfile.Api.Infrastructure.EntityFramework;

public class EfFinancialProfileDal : EfEntityRepositoryBase<FinancialProfile, FinanceDbContext>, IFinancialProfileDal
{
    public EfFinancialProfileDal(FinanceDbContext context) : base(context)
    {
    }

    public async Task UpsertAsync(FinancialProfile entity)
    {
        var existingEntity= await _context.FinancialProfiles.FirstOrDefaultAsync
        (p=> p.UserId==entity.UserId);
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
        await _context.SaveChangesAsync();
    }
}