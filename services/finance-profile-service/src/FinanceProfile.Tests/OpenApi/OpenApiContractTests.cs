using System.Runtime.CompilerServices;
using System.Text.Json;
using System.Text.Json.Nodes;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.OpenApi;
using Swashbuckle.AspNetCore.Swagger;

namespace FinanceProfile.Tests.OpenApi;

// contracts/openapi/finance-profile-service.yaml is the service's API as the code describes it (Swashbuckle, the same
// document /swagger/v1/swagger.json serves in development). An endpoint or a field that changes without this test
// failing would change the contract silently. After an intended change regenerate the file and review the diff:
//
//   $env:OPENAPI_WRITE = "1"; dotnet test services\finance-profile-service\src\FinanceProfile.Tests --filter "FullyQualifiedName~OpenApiContract"; Remove-Item Env:OPENAPI_WRITE
//
// Same format as the Portfolio Service's file: JSON (sorted keys, 2 spaces) under two comment lines; JSON is valid YAML.
public class OpenApiContractTests
{
    private const string Header =
        "# Generated from the code (Swashbuckle) by FinanceProfile.Tests/OpenApi/OpenApiContractTests.cs; do not edit by hand.\n" +
        "# Regenerate: $env:OPENAPI_WRITE = \"1\"; dotnet test services/finance-profile-service/src/FinanceProfile.Tests " +
        "--filter \"FullyQualifiedName~OpenApiContract\"\n";

    [Fact]
    public async Task TheContractFile_IsTheApiOfTheCode()
    {
        var generated = await GenerateAsync();
        var contract = ContractPath();

        if (Environment.GetEnvironmentVariable("OPENAPI_WRITE") == "1")
        {
            await File.WriteAllTextAsync(contract, generated);
            return;
        }

        var saved = (await File.ReadAllTextAsync(contract)).Replace("\r\n", "\n");
        Assert.True(saved == generated,
            "contracts/openapi/finance-profile-service.yaml is not the API of the code. If the change is intended, " +
            "regenerate it with OPENAPI_WRITE=1 (see the comment at the top of this test)");
    }

    private static async Task<string> GenerateAsync()
    {
        // the real application in memory (no server, no database: building the document touches neither)
        await using var factory = new WebApplicationFactory<Program>().WithWebHostBuilder(builder =>
        {
            builder.UseEnvironment("Testing");
            builder.UseSetting("ConnectionStrings:FinanceDb", "Host=unused;Database=unused");
        });
        var document = factory.Services.GetRequiredService<ISwaggerProvider>().GetSwagger("v1");
        var json = await document.SerializeAsJsonAsync(OpenApiSpecVersion.OpenApi3_0);

        var sorted = Sort(JsonNode.Parse(json));
        return Header + sorted!.ToJsonString(new JsonSerializerOptions { WriteIndented = true }).Replace("\r\n", "\n") + "\n";
    }

    // keys in ordinal order at every level, so the file does not change when the generator reorders things
    private static JsonNode? Sort(JsonNode? node) => node switch
    {
        JsonObject obj => new JsonObject(obj.OrderBy(p => p.Key, StringComparer.Ordinal)
            .Select(p => KeyValuePair.Create(p.Key, Sort(p.Value?.DeepClone())))),
        JsonArray array => new JsonArray(array.Select(item => Sort(item?.DeepClone())).ToArray()),
        _ => node?.DeepClone()
    };

    // the repository path of this source file (fixed at compile time), so it works whatever the build output folder
    private static string ContractPath([CallerFilePath] string thisFile = "")
        => Path.GetFullPath(Path.Combine(Path.GetDirectoryName(thisFile)!, "..", "..", "..", "..", "..",
            "contracts", "openapi", "finance-profile-service.yaml"));
}
