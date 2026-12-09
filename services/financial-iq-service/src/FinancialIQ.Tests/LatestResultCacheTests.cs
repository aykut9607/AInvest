using System.Diagnostics;
using FinancialIQ.Api.Application.Concrete;
using FinancialIQ.Api.Domain.Dtos;
using FinancialIQ.Api.Domain.Events;
using FinancialIQ.Api.Infrastructure.Caching;
using Microsoft.Extensions.Logging.Abstractions;
using Microsoft.Extensions.Options;
using StackExchange.Redis;

namespace FinancialIQ.Tests;

// Faz 4: cache-aside for GET /{userId}/latest
public class LatestResultCacheTests
{
    private readonly FakeReadDal _readDal = new();
    private readonly FakeLatestResultCache _cache = new();
    private FinancialIqQueryManager Queries => new(_readDal, _cache);

    [Fact]
    public async Task Miss_ReadsSqlServer_AndFillsTheCache()
    {
        _readDal.Latest["u1"] = new FinancialIqResultResponse { UserId = "u1", Score = 70, Segment = "MEDIUM" };

        var result = await Queries.GetLatestAsync("u1");

        Assert.Equal(70, result.Data!.Score);
        Assert.Equal("u1", _readDal.LastRequestedUserId);
        Assert.Equal(70, _cache.Entries["u1"].Score);
    }

    [Fact]
    public async Task Hit_DoesNotTouchSqlServer()
    {
        _cache.Entries["u1"] = new FinancialIqResultResponse { UserId = "u1", Score = 55, Segment = "MEDIUM" };

        var result = await Queries.GetLatestAsync("u1");

        Assert.True(result.Success);
        Assert.Equal(55, result.Data!.Score);
        Assert.Null(_readDal.LastRequestedUserId);
    }

    [Fact]
    public async Task NotFound_IsNotCached()
    {
        var result = await Queries.GetLatestAsync("nobody");

        Assert.False(result.Success);
        Assert.Empty(_cache.Entries);
    }

    [Fact]
    public async Task InvalidUserId_DoesNotAskTheCache()
    {
        await Queries.GetLatestAsync("");

        Assert.Equal(0, _cache.Reads);
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public async Task EverySave_InvalidatesTheUsersEntry(bool kafkaEnabled)
    {
        var rig = new EventTestRig();
        rig.Cache.Entries["u1"] = new FinancialIqResultResponse { UserId = "u1", Score = 1 };

        await rig.Commands(kafkaEnabled).CalculateAsync(new CalculateRequest
        {
            UserId = "u1", MonthlyIncome = 10000, MonthlyExpenses = 4000, CashReserve = 24000
        });

        Assert.Contains("u1", rig.Cache.Invalidated);
        Assert.False(rig.Cache.Entries.ContainsKey("u1"));
    }

    [Fact]
    public async Task ConsumedProfileEvent_InvalidatesEvenWhenItCannotBeScored()
    {
        var rig = new EventTestRig();
        rig.Cache.Entries["u1"] = new FinancialIqResultResponse { UserId = "u1", Score = 1 };

        await rig.Handler.HandleAsync(EventTypes.ProfileUpdated, EventTestRig.ProfileEvent(Guid.NewGuid(), "u1", monthlyIncome: 0));

        Assert.Contains("u1", rig.Cache.Invalidated);
    }

    [Fact]
    public async Task FailedSaveDoesNotInvalidate_BecauseNothingChanged()
    {
        var rig = new EventTestRig();

        await rig.Commands().CalculateAsync(new CalculateRequest { UserId = "u1", MonthlyIncome = 0 });

        Assert.Empty(rig.Cache.Invalidated);
    }

    // Redis down must never fail a request: every call is a miss / no-op, and fast (short timeouts in Program.cs)
    [Fact]
    public async Task RedisDown_IsAMiss_NotAnError()
    {
        var config = ConfigurationOptions.Parse("127.0.0.1:1");
        config.AbortOnConnectFail = false;
        config.ConnectTimeout = 300;
        config.SyncTimeout = 300;
        config.AsyncTimeout = 300;
        config.ConnectRetry = 0;
        await using var redis = await ConnectionMultiplexer.ConnectAsync(config);
        var cache = new RedisLatestResultCache(redis, Options.Create(new RedisOptions()), NullLogger<RedisLatestResultCache>.Instance);

        var watch = Stopwatch.StartNew();
        await cache.SetAsync("u1", new FinancialIqResultResponse { UserId = "u1", FactorBreakdown = FactorBreakdownJson.ToElement("{}") });
        var read = await cache.GetAsync("u1");
        await cache.InvalidateAsync("u1");

        Assert.Null(read);
        Assert.True(watch.Elapsed < TimeSpan.FromSeconds(10), $"took {watch.Elapsed}");

        // and the query side then answers from SQL Server
        var readDal = new FakeReadDal();
        readDal.Latest["u1"] = new FinancialIqResultResponse { UserId = "u1", Score = 42 };
        var result = await new FinancialIqQueryManager(readDal, cache).GetLatestAsync("u1");
        Assert.Equal(42, result.Data!.Score);
    }

    [Fact]
    public void Key_IsPerUser()
        => Assert.NotEqual(RedisLatestResultCache.Key("a"), RedisLatestResultCache.Key("b"));
}
