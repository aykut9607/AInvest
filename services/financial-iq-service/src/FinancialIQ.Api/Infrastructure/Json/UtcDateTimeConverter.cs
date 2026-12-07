using System.Globalization;
using System.Text.Json;
using System.Text.Json.Serialization;

namespace FinancialIQ.Api.Infrastructure.Json;

// Every timestamp in financial_iq_db is written with SYSUTCDATETIME() or DateTime.UtcNow, but SQL Server's datetime2
// has no zone, so values read back have Kind = Unspecified and System.Text.Json wrote them without one
// ("2026-12-07T19:59:06.55"). Browsers read such a string as LOCAL time, so the web showed 19:59 for a score calculated
// at 22:59 in Turkey. This converter marks them as UTC on the way out ("…Z"), the same form Finance and Portfolio use
public sealed class UtcDateTimeConverter : JsonConverter<DateTime>
{
    public override DateTime Read(ref Utf8JsonReader reader, Type typeToConvert, JsonSerializerOptions options)
    {
        var text = reader.GetString() ?? throw new JsonException("A date is required.");
        // a value without a zone is taken as UTC, like the values this service writes
        return DateTime.Parse(text, CultureInfo.InvariantCulture,
            DateTimeStyles.AssumeUniversal | DateTimeStyles.AdjustToUniversal);
    }

    public override void Write(Utf8JsonWriter writer, DateTime value, JsonSerializerOptions options)
    {
        var utc = value.Kind switch
        {
            DateTimeKind.Local => value.ToUniversalTime(),
            DateTimeKind.Unspecified => DateTime.SpecifyKind(value, DateTimeKind.Utc),
            _ => value
        };
        writer.WriteStringValue(utc);
    }
}
