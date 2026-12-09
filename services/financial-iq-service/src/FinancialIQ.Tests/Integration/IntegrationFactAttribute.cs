using DotNet.Testcontainers.Configurations;

namespace FinancialIQ.Tests.Integration;

// A [Fact] that only runs on request: AINVEST_INTEGRATION_TESTS=1 and a reachable Docker. Otherwise it is reported as
// skipped (never failed), so `dotnet test` on a machine or CI job without Docker, or without the variable, stays green
// and as fast as before. Run them with:
//   $env:AINVEST_INTEGRATION_TESTS = "1"; dotnet test --filter "Category=Integration"
public sealed class IntegrationFactAttribute : FactAttribute
{
    public const string EnvironmentVariable = "AINVEST_INTEGRATION_TESTS";

    public IntegrationFactAttribute()
    {
        if (Environment.GetEnvironmentVariable(EnvironmentVariable) != "1")
            Skip = $"Integration test (SQL Server + Kafka in Docker): set {EnvironmentVariable}=1 to run it.";
        else if (!DockerIsAvailable())
            Skip = "Integration test: Docker is not available.";
    }

    private static bool DockerIsAvailable()
    {
        try
        {
            // Testcontainers' own endpoint discovery; null when no Docker endpoint answers
            return TestcontainersSettings.OS.DockerEndpointAuthConfig != null;
        }
        catch (Exception)
        {
            return false;
        }
    }
}
