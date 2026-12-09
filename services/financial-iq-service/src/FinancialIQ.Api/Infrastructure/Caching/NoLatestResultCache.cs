using FinancialIQ.Api.Domain.Dtos;
using FinancialIQ.Api.Infrastructure.Abstract;

namespace FinancialIQ.Api.Infrastructure.Caching;

// Redis:Enabled = false: every read is a miss, so /latest always reads SQL Server (the behaviour before Faz 4)
public sealed class NoLatestResultCache : ILatestResultCache
{
    public Task<FinancialIqResultResponse?> GetAsync(string userId) => Task.FromResult<FinancialIqResultResponse?>(null);
    public Task SetAsync(string userId, FinancialIqResultResponse result) => Task.CompletedTask;
    public Task InvalidateAsync(string userId) => Task.CompletedTask;
}
