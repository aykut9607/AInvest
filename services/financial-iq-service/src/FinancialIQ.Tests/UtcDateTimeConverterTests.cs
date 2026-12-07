using System.Text.Json;
using FinancialIQ.Api.Infrastructure.Json;

namespace FinancialIQ.Tests;

// SQL Server's datetime2 has no zone; a timestamp without one is read by browsers as local time (3 hours off in Turkey)
public class UtcDateTimeConverterTests
{
    private static readonly JsonSerializerOptions Options = new() { Converters = { new UtcDateTimeConverter() } };

    [Fact]
    public void ValueReadFromTheDatabase_IsWrittenAsUtc()
    {
        var fromDb = new DateTime(2026, 12, 7, 19, 59, 6, 551, DateTimeKind.Unspecified);

        Assert.Equal("\"2026-12-07T19:59:06.551Z\"", JsonSerializer.Serialize(fromDb, Options));
    }

    [Fact]
    public void UtcValue_IsWrittenUnchanged()
    {
        var utc = new DateTime(2026, 12, 7, 19, 59, 6, DateTimeKind.Utc);

        Assert.Equal("\"2026-12-07T19:59:06Z\"", JsonSerializer.Serialize(utc, Options));
    }

    [Fact]
    public void LocalValue_IsConvertedToUtc()
    {
        var local = new DateTime(2026, 12, 7, 22, 59, 6, DateTimeKind.Local);

        var written = JsonSerializer.Deserialize<DateTime>(JsonSerializer.Serialize(local, Options), Options);

        Assert.Equal(local.ToUniversalTime(), written);
        Assert.Equal(DateTimeKind.Utc, written.Kind);
    }

    [Theory]
    [InlineData("\"2026-12-07T19:59:06.551\"")]
    [InlineData("\"2026-12-07T19:59:06.551Z\"")]
    [InlineData("\"2026-12-07T22:59:06.551+03:00\"")]
    public void ReadValues_AreUtc_AndAZonelessOneIsTakenAsUtc(string json)
    {
        var read = JsonSerializer.Deserialize<DateTime>(json, Options);

        Assert.Equal(new DateTime(2026, 12, 7, 19, 59, 6, 551, DateTimeKind.Utc), read);
        Assert.Equal(DateTimeKind.Utc, read.Kind);
    }
}
