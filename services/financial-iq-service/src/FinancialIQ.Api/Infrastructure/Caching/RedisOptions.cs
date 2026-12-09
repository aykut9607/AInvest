namespace FinancialIQ.Api.Infrastructure.Caching;

// "Redis" section. Off by default: /latest then always reads SQL Server, as before Faz 4
public sealed class RedisOptions
{
    public const string SectionName = "Redis";

    public bool Enabled { get; set; }
    public string Connection { get; set; } = "localhost:6379";
    // short on purpose: every save invalidates the key anyway, the TTL only limits the damage of a missed invalidation
    public int LatestTtlSeconds { get; set; } = 600;
}
