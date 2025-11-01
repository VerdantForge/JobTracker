using JobTracker.Domain.Entities;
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

                    // Replace JWT authentication with test authentication
                    // This must be done after removing existing authentication services
                    services.RemoveAll(typeof(Microsoft.AspNetCore.Authentication.IAuthenticationService));
                    services.AddTestAuthentication();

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

        // Seed the default test user that matches test authentication claims
        SeedTestUser().GetAwaiter().GetResult();
    }

    /// <summary>
    /// Seeds the default test user that matches the test authentication claims.
    /// This user will be found by ClerkUserMiddleware during test execution.
    /// </summary>
    private async Task SeedTestUser()
    {
        // Check if test user already exists
        var existingUser = await Context.Users
            .FirstOrDefaultAsync(u => u.ClerkUserId == TestAuthHandler.DefaultClerkUserId);

        if (existingUser == null)
        {
            var testUser = new User
            {
                ClerkUserId = TestAuthHandler.DefaultClerkUserId,
                Email = TestAuthHandler.DefaultEmail,
                DisplayName = TestAuthHandler.DefaultDisplayName,
                Type = UserType.Human,
                Active = true
            };

            Context.Users.Add(testUser);
            await Context.SaveChangesAsync();
        }

        Context.ChangeTracker.Clear();
    }

    protected async Task SeedDatabase()
    {
        // Reset the database using the shared fixture
        await _fixture.ResetDatabaseAsync();

        // Clear any tracked entities to ensure clean state
        Context.ChangeTracker.Clear();

        // Re-seed the test user after database reset
        await SeedTestUser();
    }

    /// <summary>
    /// Creates an HTTP client that simulates an unauthenticated request.
    /// Use this to test that endpoints properly reject unauthorized access.
    /// </summary>
    protected HttpClient CreateAnonymousClient()
    {
        var anonymousFactory = new WebApplicationFactory<Program>()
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

                    // Configure anonymous authentication (will fail authorization)
                    services.RemoveAll(typeof(Microsoft.AspNetCore.Authentication.IAuthenticationService));
                    services.AddAnonymousTestAuthentication();

                    // Set environment to Testing
                    services.Configure<Microsoft.AspNetCore.Hosting.IWebHostEnvironment>(env =>
                    {
                        env.EnvironmentName = "Testing";
                    });
                });
            });

        return anonymousFactory.CreateClient();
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
