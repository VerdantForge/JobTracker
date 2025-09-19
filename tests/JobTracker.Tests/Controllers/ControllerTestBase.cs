using JobTracker.Persistence;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.DependencyInjection.Extensions;
using Testcontainers.PostgreSql;

namespace JobTracker.Tests.Controllers;

public abstract class ControllerTestBase : IAsyncDisposable, IDisposable
{
    protected readonly WebApplicationFactory<Program> Factory;
    protected readonly JobTrackerDbContext Context;
    protected readonly HttpClient Client;
    private readonly IServiceScope _scope;
    private readonly PostgreSqlContainer? _postgresContainer;
    private readonly string _databaseName;
    private readonly bool _useTestcontainers;

    protected ControllerTestBase()
    {
        _databaseName = $"TestDb_{Guid.NewGuid()}";
        _useTestcontainers = IsDockerAvailable();

        if (_useTestcontainers)
        {
            // Set up PostgreSQL test container if Docker is available
            _postgresContainer = new PostgreSqlBuilder()
                .WithDatabase("jobtracker_test")
                .WithUsername("jobtracker_test")
                .WithPassword("test_password")
                .WithCleanUp(true)
                .Build();

            // Start the container
            _postgresContainer.StartAsync().GetAwaiter().GetResult();
        }

        Factory = new WebApplicationFactory<Program>()
            .WithWebHostBuilder(builder =>
            {
                builder.ConfigureServices(services =>
                {
                    // Remove the existing DbContext registration
                    services.RemoveAll(typeof(DbContextOptions<JobTrackerDbContext>));
                    services.RemoveAll(typeof(JobTrackerDbContext));

                    if (_useTestcontainers && _postgresContainer != null)
                    {
                        // Add PostgreSQL database for testing using the container
                        services.AddDbContext<JobTrackerDbContext>(options =>
                        {
                            options.UseNpgsql(_postgresContainer.GetConnectionString());
                            options.EnableSensitiveDataLogging();
                        });
                    }
                    else
                    {
                        // Fallback to InMemory database when Docker is not available
                        services.AddDbContext<JobTrackerDbContext>(options =>
                        {
                            options.UseInMemoryDatabase(_databaseName);
                            options.EnableSensitiveDataLogging();
                        });
                    }

                    // Set environment to Testing to ensure proper configuration
                    services.Configure<Microsoft.AspNetCore.Hosting.IWebHostEnvironment>(env =>
                    {
                        env.EnvironmentName = "Testing";
                    });
                });
            });

        Client = Factory.CreateClient();
        _scope = Factory.Services.CreateScope();
        Context = _scope.ServiceProvider.GetRequiredService<JobTrackerDbContext>();

        // Ensure the database is created and migrations are applied
        Context.Database.EnsureCreated();
    }

    private static bool IsDockerAvailable()
    {
        try
        {
            // Try to create a test container to check if Docker is available
            var testContainer = new PostgreSqlBuilder()
                .WithDatabase("test")
                .WithUsername("test")
                .WithPassword("test")
                .Build();
            return true;
        }
        catch
        {
            return false;
        }
    }

    protected async Task SeedDatabase()
    {
        // Clear any existing data
        Context.Users.RemoveRange(Context.Users);
        Context.Companies.RemoveRange(Context.Companies);
        Context.JobPostings.RemoveRange(Context.JobPostings);
        await Context.SaveChangesAsync();

        // Detach all tracked entities to ensure clean state
        Context.ChangeTracker.Clear();
    }

    public void Dispose()
    {
        DisposeAsync().AsTask().GetAwaiter().GetResult();
    }

    public async ValueTask DisposeAsync()
    {
        Context?.Dispose();
        _scope?.Dispose();
        Client?.Dispose();
        Factory?.Dispose();

        if (_postgresContainer != null)
        {
            await _postgresContainer.DisposeAsync();
        }
    }
}
