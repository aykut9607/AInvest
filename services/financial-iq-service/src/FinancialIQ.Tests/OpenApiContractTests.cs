using System.Runtime.CompilerServices;
using System.Text.Json;
using System.Text.Json.Nodes;
using Microsoft.AspNetCore.Mvc.Testing;

namespace FinancialIQ.Tests;

// contracts/openapi/financial-iq-service.yaml is the service's API as the code describes it (Swashbuckle), the same
// rule as Aykut's services: an endpoint or a field that changes without this file failing here would change the
// contract silently. After an intended change regenerate it and review the diff like any other change:
//
//   $env:OPENAPI_WRITE = "1"; dotnet test services/financial-iq-service/src/FinancialIQ.Tests --filter OpenApiContractTests; Remove-Item Env:OPENAPI_WRITE
//
// The file is JSON (sorted keys) under two comment lines; JSON is valid YAML, so no YAML library is needed.
public class OpenApiContractTests
{
    private const string Header =
        "# Generated from the code (Swashbuckle) by FinancialIQ.Tests/OpenApiContractTests.cs; do not edit by hand.\n" +
        "# Regenerate: $env:OPENAPI_WRITE = \"1\"; dotnet test services/financial-iq-service/src/FinancialIQ.Tests --filter OpenApiContractTests\n";

    [Fact]
    public async Task TheContractFile_IsTheApiOfTheCode()
    {
        await using var factory = new WebApplicationFactory<Program>();
        using var client = factory.CreateClient();
        var json = await client.GetStringAsync("/swagger/v1/swagger.json");
        // NewLine: the default is Environment.NewLine (\r\n on Windows); the file is \n on every machine
        var generated = Header + Sorted(JsonNode.Parse(json))!.ToJsonString(new JsonSerializerOptions { WriteIndented = true, NewLine = "\n" }) + "\n";

        var path = ContractPath();
        if (Environment.GetEnvironmentVariable("OPENAPI_WRITE") == "1")
        {
            await File.WriteAllTextAsync(path, generated);
            return;
        }

        var saved = (await File.ReadAllTextAsync(path)).Replace("\r\n", "\n");
        Assert.True(saved == generated,
            "contracts/openapi/financial-iq-service.yaml is not the API of the code. If the change is intended, "
            + "regenerate it with OPENAPI_WRITE=1 (see this file's comment)");
    }

    // the same document always gives the same text, whatever order the generator wrote the keys in
    private static JsonNode? Sorted(JsonNode? node) => node switch
    {
        JsonObject obj => new JsonObject(obj.OrderBy(p => p.Key, StringComparer.Ordinal)
            .Select(p => KeyValuePair.Create(p.Key, Sorted(p.Value)))),
        JsonArray array => new JsonArray(array.Select(Sorted).ToArray()),
        _ => node?.DeepClone()
    };

    // found from this source file, not from the test's output folder (which may be anywhere, e.g. --artifacts-path)
    private static string ContractPath([CallerFilePath] string thisFile = "")
        => Path.GetFullPath(Path.Combine(Path.GetDirectoryName(thisFile)!, "..", "..", "..", "..",
            "contracts", "openapi", "financial-iq-service.yaml"));
}
