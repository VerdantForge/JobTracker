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
    private readonly PostgreSqlContainer _postgresContainer;

    protected ControllerTestBase()
    {
        // Set up PostgreSQL test container
        _postgresContainer = new PostgreSqlBuilder()
            .WithDatabase("jobtracker_test")
            .WithUsername("jobtracker_test")
            .WithPassword("test_password")
            .WithCleanUp(true)
            .Build();

        // Start the container
        _postgresContainer.StartAsync().GetAwaiter().GetResult();

        Factory = new WebApplicationFactory<Program>()
            .WithWebHostBuilder(builder =>
            {
                builder.ConfigureServices(services =>
                {
                    // Remove the existing DbContext registration
                    services.RemoveAll(typeof(DbContextOptions<JobTrackerDbContext>));
                    services.RemoveAll(typeof(JobTrackerDbContext));

                    // Add PostgreSQL database for testing using the container
                    services.AddDbContext<JobTrackerDbContext>(options =>
                    {
                        options.UseNpgsql(_postgresContainer.GetConnectionString());
                        options.EnableSensitiveDataLogging();
                    });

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
