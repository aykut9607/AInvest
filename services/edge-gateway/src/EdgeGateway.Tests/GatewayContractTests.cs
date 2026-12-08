using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;

namespace EdgeGateway.Tests;

// contracts/openapi/edge-gateway.yaml is written by hand; every route the gateway really has (appsettings.json) must
// be listed in its x-routes, so a new or renamed route cannot leave the published contract behind
public class GatewayContractTests : IClassFixture<GatewayFactory>
{
    private readonly GatewayFactory _factory;

    public GatewayContractTests(GatewayFactory factory)
    {
        _factory = factory;
    }

    [Fact]
    public void EveryRoute_IsInTheContractFile()
    {
        var contract = File.ReadAllText(ContractPath());
        var routes = _factory.Services.GetRequiredService<IConfiguration>().GetSection("ReverseProxy:Routes").GetChildren().ToList();

        Assert.NotEmpty(routes);
        foreach (var route in routes)
        {
            Assert.Contains($"- id: {route.Key}\n", contract.ReplaceLineEndings("\n"));
            Assert.Contains($"path: {route["Match:Path"]}\n", contract.ReplaceLineEndings("\n"));
        }
    }

    // from the test's bin folder up to the repository root
    private static string ContractPath()
    {
        for (var dir = new DirectoryInfo(AppContext.BaseDirectory); dir is not null; dir = dir.Parent)
        {
            var candidate = Path.Combine(dir.FullName, "contracts", "openapi", "edge-gateway.yaml");
            if (File.Exists(candidate))
                return candidate;
        }
        throw new FileNotFoundException("contracts/openapi/edge-gateway.yaml not found above " + AppContext.BaseDirectory);
    }
}
