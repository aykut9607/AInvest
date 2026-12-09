using System.Text.Json;
using FinancialIQ.Api.Domain.Dtos;
using FinancialIQ.Api.Infrastructure.Abstract;
using Microsoft.Extensions.Options;
using StackExchange.Redis;

namespace FinancialIQ.Api.Infrastructure.Caching;

// cache-aside for /latest: read the key, on a miss the caller reads SQL Server and puts the answer here with a short
// TTL; every write of the user's result (save, saga step, profile event) deletes the key.
// Redis is an optimisation, never a dependency: any error here (connection, timeout, an entry that no longer
// deserializes) is logged and treated as a miss / no-op, so
// a stopped Redis only makes /latest a little slower, it never fails a request.
public sealed class RedisLatestResultCache : ILatestResultCache
{
    private readonly IConnectionMultiplexer _redis;
    private readonly TimeSpan _ttl;
    private readonly ILogger<RedisLatestResultCache> _logger;

    // the DTO's own (camelCase) shape; the breakdown is a JsonElement and round-trips as is
    private static readonly JsonSerializerOptions Json = new(JsonSerializerDefaults.Web);

    public RedisLatestResultCache(IConnectionMultiplexer redis, IOptions<RedisOptions> options, ILogger<RedisLatestResultCache> logger)
    {
        _redis = redis;
        _ttl = TimeSpan.FromSeconds(Math.Max(1, options.Value.LatestTtlSeconds));
        _logger = logger;
    }

    // one key per user
    internal static string Key(string userId) => $"financial-iq:latest:{userId}";

    public async Task<FinancialIqResultResponse?> GetAsync(string userId)
    {
        try
        {
            var value = await _redis.GetDatabase().StringGetAsync(Key(userId));
            return value.IsNullOrEmpty ? null : JsonSerializer.Deserialize<FinancialIqResultResponse>(value.ToString(), Json);
        }
        catch (Exception ex)
        {
            _logger.LogWarning(ex, "Redis read failed for the latest IQ result; reading SQL Server instead");
            return null;
        }
    }

    public async Task SetAsync(string userId, FinancialIqResultResponse result)
    {
        try
        {
            await _redis.GetDatabase().StringSetAsync(Key(userId), JsonSerializer.Serialize(result, Json), _ttl);
        }
        catch (Exception ex)
        {
            _logger.LogWarning(ex, "Redis write failed for the latest IQ result; the next read goes to SQL Server again");
        }
    }

    public async Task InvalidateAsync(string userId)
    {
        try
        {
            await _redis.GetDatabase().KeyDeleteAsync(Key(userId));
        }
        catch (Exception ex)
        {
            // the TTL bounds how long a stale entry can live if Redis was unreachable for this delete
            _logger.LogWarning(ex, "Redis delete failed for the latest IQ result; the entry expires with its TTL");
        }
    }
}
