using FinancialIQ.Api.Domain.Dtos;

namespace FinancialIQ.Api.Infrastructure.Abstract;

// cache-aside for GET /{userId}/latest. Implementations never throw: a cache that is down is a miss
public interface ILatestResultCache
{
    Task<FinancialIqResultResponse?> GetAsync(string userId);
    Task SetAsync(string userId, FinancialIqResultResponse result);
    // after every save, saga step or consumed profile event of this user
    Task InvalidateAsync(string userId);
}
