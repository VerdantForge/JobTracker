using JobTracker.Persistence;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.DependencyInjection.Extensions;

namespace JobTracker.Tests.Controllers;

public abstract class ControllerTestBase : IDisposable
{
    protected readonly WebApplicationFactory<Program> Factory;
    protected readonly JobTrackerDbContext Context;
    protected readonly HttpClient Client;
    private readonly IServiceScope _scope;
    private readonly string _databaseName;

    protected ControllerTestBase()
    {
        _databaseName = $"TestDb_{Guid.NewGuid()}";

        Factory = new WebApplicationFactory<Program>()
            .WithWebHostBuilder(builder =>
            {
                builder.ConfigureServices(services =>
                {
                    // Remove the existing DbContext registration
                    services.RemoveAll(typeof(DbContextOptions<JobTrackerDbContext>));
                    services.RemoveAll(typeof(JobTrackerDbContext));

                    // Add InMemory database for testing with shared database name
                    services.AddDbContext<JobTrackerDbContext>(options =>
                    {
                        options.UseInMemoryDatabase(_databaseName);
                        options.EnableSensitiveDataLogging();
                    });
                });
            });

        Client = Factory.CreateClient();
        _scope = Factory.Services.CreateScope();
        Context = _scope.ServiceProvider.GetRequiredService<JobTrackerDbContext>();

        // Ensure the database is created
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
        Context?.Dispose();
        _scope?.Dispose();
        Client?.Dispose();
        Factory?.Dispose();
    }
}
