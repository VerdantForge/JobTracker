using JobTracker.Persistence;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using Testcontainers.PostgreSql;

namespace JobTracker.Tests.Infrastructure;

public class SharedPostgreSqlFixture : IAsyncDisposable
{
    private readonly PostgreSqlContainer _postgresContainer;
    private bool _disposed = false;

    public SharedPostgreSqlFixture()
    {
        _postgresContainer = new PostgreSqlBuilder()
            .WithDatabase("jobtracker_test")
            .WithUsername("jobtracker_test")
            .WithPassword("test_password")
            .WithCleanUp(true)
            .Build();

        // Start the container synchronously during fixture creation
        _postgresContainer.StartAsync().GetAwaiter().GetResult();
    }

    public string GetConnectionString() => _postgresContainer.GetConnectionString();

    public JobTrackerDbContext CreateDbContext()
    {
        var options = new DbContextOptionsBuilder<JobTrackerDbContext>()
            .UseNpgsql(GetConnectionString())
            .EnableSensitiveDataLogging()
            .Options;

        return new JobTrackerDbContext(options);
    }

    public async Task ResetDatabaseAsync()
    {
        using var context = CreateDbContext();

        // Remove all data from tables in the correct order (respecting foreign keys)
        await context.Database.ExecuteSqlRawAsync(@"
            TRUNCATE TABLE ""JobApplications_ExternalIds"" CASCADE;
            TRUNCATE TABLE ""JobPostingLanguageRequirements"" CASCADE;
            TRUNCATE TABLE ""JobPostingExternalIds"" CASCADE;
            TRUNCATE TABLE ""CompanyExternalIds"" CASCADE;
            TRUNCATE TABLE ""JobApplications"" CASCADE;
            TRUNCATE TABLE ""JobPostings"" CASCADE;
            TRUNCATE TABLE ""Companies"" CASCADE;
            TRUNCATE TABLE ""Users"" CASCADE;
        ");
    }

    public async ValueTask DisposeAsync()
    {
        if (!_disposed)
        {
            await _postgresContainer.DisposeAsync();
            _disposed = true;
        }
    }
}

[CollectionDefinition("PostgreSQL")]
public class PostgreSqlCollectionFixture : ICollectionFixture<SharedPostgreSqlFixture>
{
    // This class has no code, and is never created. Its purpose is simply
    // to be the place to apply [CollectionDefinition] and all the
    // ICollectionFixture<> interfaces.
}
