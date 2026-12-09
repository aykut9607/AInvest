using System.Diagnostics;

namespace FinanceProfile.Tests.Integration;

// a test against real containers (Testcontainers: Postgres + Kafka). Opt-in so "dotnet test" and CI stay as fast and
// as Docker-free as before: runs only with AINVEST_INTEGRATION_TESTS=1 AND a reachable Docker, otherwise it is
// reported as skipped with the reason. Filter: --filter "Category=Integration" (or "Category!=Integration")
public sealed class IntegrationFactAttribute : FactAttribute
{
    public const string EnvironmentVariable = "AINVEST_INTEGRATION_TESTS";

    public IntegrationFactAttribute()
    {
        if (!IntegrationEnvironment.Requested)
            Skip = $"integration test (Docker): set {EnvironmentVariable}=1 to run it";
        else if (!IntegrationEnvironment.DockerAvailable)
            Skip = "integration test: Docker is not reachable (start Docker Desktop)";
    }
}

public static class IntegrationEnvironment
{
    public static bool Requested
        => Environment.GetEnvironmentVariable(IntegrationFactAttribute.EnvironmentVariable) == "1";

    public static bool CanRun => Requested && DockerAvailable;

    private static readonly Lazy<bool> Docker = new(() =>
    {
        // "docker info" succeeds only when the daemon answers (an installed but stopped Docker Desktop fails it)
        try
        {
            using var process = Process.Start(new ProcessStartInfo("docker", "info --format {{.ServerVersion}}")
            {
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                UseShellExecute = false
            });
            if (process == null) return false;
            if (!process.WaitForExit(TimeSpan.FromSeconds(20)))
            {
                process.Kill(entireProcessTree: true);
                return false;
            }
            return process.ExitCode == 0;
        }
        catch (Exception)
        {
            return false; // no docker CLI
        }
    });

    public static bool DockerAvailable => Docker.Value;
}
