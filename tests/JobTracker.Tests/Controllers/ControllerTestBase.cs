using JobTracker.Persistence;
using JobTracker.Tests.Infrastructure;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.DependencyInjection.Extensions;

namespace JobTracker.Tests.Controllers;

[Collection("PostgreSQL")]
public abstract class ControllerTestBase : IAsyncDisposable, IDisposable
{
    protected readonly WebApplicationFactory<Program> Factory;
    protected readonly JobTrackerDbContext Context;
    protected readonly HttpClient Client;
    private readonly IServiceScope _scope;
    private readonly SharedPostgreSqlFixture _fixture;

    protected ControllerTestBase(SharedPostgreSqlFixture fixture)
    {
        _fixture = fixture;

        Factory = new WebApplicationFactory<Program>()
            .WithWebHostBuilder(builder =>
            {
                builder.ConfigureServices(services =>
                {
                    // Remove the existing DbContext registration
                    services.RemoveAll(typeof(DbContextOptions<JobTrackerDbContext>));
                    services.RemoveAll(typeof(JobTrackerDbContext));

                    // Add PostgreSQL database for testing using the shared container
                    services.AddDbContext<JobTrackerDbContext>(options =>
                    {
                        options.UseNpgsql(_fixture.GetConnectionString());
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

        // Ensure the database is created and migrations are applied (only once per container)
        Context.Database.EnsureCreated();
    }

    protected async Task SeedDatabase()
    {
        // Reset the database using the shared fixture
        await _fixture.ResetDatabaseAsync();

        // Clear any tracked entities to ensure clean state
        Context.ChangeTracker.Clear();
    }

    public void Dispose()
    {
        DisposeAsync().AsTask().GetAwaiter().GetResult();
    }

    public ValueTask DisposeAsync()
    {
        Context?.Dispose();
        _scope?.Dispose();
        Client?.Dispose();
        Factory?.Dispose();

        // Container disposal is handled by the shared fixture
        return ValueTask.CompletedTask;
    }
}
