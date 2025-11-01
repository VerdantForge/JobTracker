using System.Net;
using System.Net.Http.Json;
using JobTracker.Domain.Entities;
using JobTracker.DTOs;
using JobTracker.Persistence;
using JobTracker.Services;
using JobTracker.Tests.Infrastructure;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.DependencyInjection.Extensions;

namespace JobTracker.Tests.Controllers;

[Collection("RabbitMQ")]
public class JobApplicationAssignmentMessagingTests : IAsyncLifetime
{
    private readonly SharedRabbitMqFixture _rabbitMqFixture;
    private readonly SharedPostgreSqlFixture _postgresFixture;
    private readonly WebApplicationFactory<Program> _factory;
    private readonly HttpClient _client;
    private readonly string _queueName = "job-application-assigned-to-ai";

    private Guid _organizationId;
    private Guid _humanUserId;
    private Guid _aiUserId;
    private Guid _jobPostingId;
    private Guid _jobApplicationId;

    public JobApplicationAssignmentMessagingTests(SharedRabbitMqFixture rabbitMqFixture)
    {
        _rabbitMqFixture = rabbitMqFixture;
        _postgresFixture = new SharedPostgreSqlFixture();

        _factory = new WebApplicationFactory<Program>()
            .WithWebHostBuilder(builder =>
            {
                builder.ConfigureAppConfiguration((context, config) =>
                {
                    // Override configuration for tests
                    var inMemorySettings = new Dictionary<string, string>
                    {
                        {"ConnectionStrings:DefaultConnection", _postgresFixture.GetConnectionString()},
                        {"RabbitMQ:Host", "localhost"},
                        {"RabbitMQ:Port", "5672"},
                        {"RabbitMQ:Username", "test"},
                        {"RabbitMQ:Password", "test"},
                        {"RabbitMQ:VirtualHost", "/"},
                        {"RabbitMQ:Queues:JobApplicationAssignedToAi", _queueName}
                    };

                    // Parse RabbitMQ connection string to extract host and port
                    var rabbitConnectionString = _rabbitMqFixture.GetConnectionString();
                    var uri = new Uri(rabbitConnectionString);
                    inMemorySettings["RabbitMQ:Host"] = uri.Host;
                    inMemorySettings["RabbitMQ:Port"] = uri.Port.ToString();

                    config.AddInMemoryCollection(inMemorySettings!);
                });

                builder.ConfigureServices(services =>
                {
                    // Add test authentication
                    services.RemoveAll(typeof(Microsoft.AspNetCore.Authentication.IAuthenticationService));
                    services.AddTestAuthentication();

                    // Re-register RabbitMQ publisher to pick up new configuration
                    var publisherDescriptor = services.SingleOrDefault(
                        d => d.ServiceType == typeof(IMessagePublisher));
                    if (publisherDescriptor != null)
                    {
                        services.Remove(publisherDescriptor);
                    }
                    services.AddSingleton<IMessagePublisher, RabbitMqPublisher>();
                });
            });

        _client = _factory.CreateClient();

        // Run migrations on the test database
        using var scope = _factory.Services.CreateScope();
        var context = scope.ServiceProvider.GetRequiredService<JobTrackerDbContext>();
        context.Database.Migrate();
    }

    public async Task InitializeAsync()
    {
        // Purge queue before each test
        await _rabbitMqFixture.PurgeQueueAsync(_queueName);

        // Seed test data
        using var scope = _factory.Services.CreateScope();
        var context = scope.ServiceProvider.GetRequiredService<JobTrackerDbContext>();

        // Seed the test user that matches test authentication claims
        var testUser = new User
        {
            ClerkUserId = TestAuthHandler.DefaultClerkUserId,
            Email = TestAuthHandler.DefaultEmail,
            DisplayName = TestAuthHandler.DefaultDisplayName,
            Type = UserType.Human,
            Active = true
        };
        context.Users.Add(testUser);
        await context.SaveChangesAsync();

        // Create organization
        var organization = new Organization { Name = "Test Org" };
        context.Organizations.Add(organization);
        await context.SaveChangesAsync();
        _organizationId = organization.Id;

        // Create human user
        var humanUser = new User
        {
            DisplayName = "Human User",
            Type = UserType.Human
        };
        context.Users.Add(humanUser);
        await context.SaveChangesAsync();
        _humanUserId = humanUser.Id;

        // Create AI user
        var aiUser = new User
        {
            DisplayName = "AI Agent",
            Type = UserType.AI
        };
        context.Users.Add(aiUser);
        await context.SaveChangesAsync();
        _aiUserId = aiUser.Id;

        // Create company
        var company = new Company
        {
            Name = "Test Company",
            Description = "Test Description"
        };
        context.Companies.Add(company);
        await context.SaveChangesAsync();

        // Create job posting
        var jobPosting = new JobPosting
        {
            Title = "Software Engineer",
            CompanyId = company.Id,
            Description = "Test job"
        };
        context.JobPostings.Add(jobPosting);
        await context.SaveChangesAsync();
        _jobPostingId = jobPosting.Id;

        // Create job application
        var jobApplication = new JobApplication
        {
            OrganizationId = _organizationId,
            JobPostingId = _jobPostingId,
            ApplicantUserId = _humanUserId,
            Title = "Application for Software Engineer"
        };
        context.JobApplications.Add(jobApplication);
        await context.SaveChangesAsync();
        _jobApplicationId = jobApplication.Id;
    }

    public async Task DisposeAsync()
    {
        _client?.Dispose();
        _factory?.Dispose();
        await _postgresFixture.DisposeAsync();
    }

    [Fact]
    public async Task AssignToAiUser_ShouldPublishMessage()
    {
        // Act - Assign to AI user
        var response = await _client.PutAsJsonAsync(
            $"/api/jobapplications/{_jobApplicationId}/assign",
            _aiUserId
        );

        // Assert - Assignment succeeded
        Assert.Equal(HttpStatusCode.NoContent, response.StatusCode);

        // Assert - Message was published
        var messages = await _rabbitMqFixture.ConsumeMessagesAsync<JobApplicationAssignedMessage>(
            _queueName,
            expectedCount: 1,
            timeout: TimeSpan.FromSeconds(5)
        );

        Assert.Single(messages);
        var message = messages[0];
        Assert.Equal(_jobApplicationId, message.JobApplicationId);
        Assert.Equal(_aiUserId, message.AssignedToUserId);
        Assert.True(message.AssignedAt <= DateTimeOffset.UtcNow);
        Assert.True(message.AssignedAt >= DateTimeOffset.UtcNow.AddSeconds(-5));
    }

    [Fact]
    public async Task AssignToHumanUser_ShouldNotPublishMessage()
    {
        // Create another human user to assign to
        using var scope = _factory.Services.CreateScope();
        var context = scope.ServiceProvider.GetRequiredService<JobTrackerDbContext>();
        var anotherHumanUser = new User
        {
            DisplayName = "Another Human",
            Type = UserType.Human
        };
        context.Users.Add(anotherHumanUser);
        await context.SaveChangesAsync();

        // Act - Assign to Human user
        var response = await _client.PutAsJsonAsync(
            $"/api/jobapplications/{_jobApplicationId}/assign",
            anotherHumanUser.Id
        );

        // Assert - Assignment succeeded
        Assert.Equal(HttpStatusCode.NoContent, response.StatusCode);

        // Assert - No message was published
        var messages = await _rabbitMqFixture.ConsumeMessagesAsync<JobApplicationAssignedMessage>(
            _queueName,
            expectedCount: 1,
            timeout: TimeSpan.FromSeconds(2)
        );

        Assert.Empty(messages);
    }

    [Fact]
    public async Task UnassignApplication_ShouldNotPublishMessage()
    {
        // First assign to AI user
        await _client.PutAsJsonAsync(
            $"/api/jobapplications/{_jobApplicationId}/assign",
            _aiUserId
        );

        // Consume the first message
        await _rabbitMqFixture.ConsumeMessagesAsync<JobApplicationAssignedMessage>(
            _queueName,
            expectedCount: 1,
            timeout: TimeSpan.FromSeconds(5)
        );

        // Act - Unassign (set to null)
        var response = await _client.PutAsJsonAsync(
            $"/api/jobapplications/{_jobApplicationId}/assign",
            (Guid?)null
        );

        // Assert - Unassignment succeeded
        Assert.Equal(HttpStatusCode.NoContent, response.StatusCode);

        // Assert - No new message was published
        var messages = await _rabbitMqFixture.ConsumeMessagesAsync<JobApplicationAssignedMessage>(
            _queueName,
            expectedCount: 1,
            timeout: TimeSpan.FromSeconds(2)
        );

        Assert.Empty(messages);
    }

    [Fact]
    public async Task AssignToNonExistentUser_ShouldReturnBadRequest()
    {
        // Act - Try to assign to non-existent user
        var nonExistentUserId = Guid.NewGuid();
        var response = await _client.PutAsJsonAsync(
            $"/api/jobapplications/{_jobApplicationId}/assign",
            nonExistentUserId
        );

        // Assert - Request failed
        Assert.Equal(HttpStatusCode.BadRequest, response.StatusCode);

        // Assert - No message was published
        var messages = await _rabbitMqFixture.ConsumeMessagesAsync<JobApplicationAssignedMessage>(
            _queueName,
            expectedCount: 1,
            timeout: TimeSpan.FromSeconds(2)
        );

        Assert.Empty(messages);
    }

    [Fact]
    public async Task AssignToAiUser_MultipleTimes_ShouldPublishMultipleMessages()
    {
        // Act - Assign to AI user twice
        await _client.PutAsJsonAsync(
            $"/api/jobapplications/{_jobApplicationId}/assign",
            _aiUserId
        );

        // Unassign
        await _client.PutAsJsonAsync(
            $"/api/jobapplications/{_jobApplicationId}/assign",
            (Guid?)null
        );

        // Assign again
        await _client.PutAsJsonAsync(
            $"/api/jobapplications/{_jobApplicationId}/assign",
            _aiUserId
        );

        // Assert - Two messages were published (one for each AI assignment)
        var messages = await _rabbitMqFixture.ConsumeMessagesAsync<JobApplicationAssignedMessage>(
            _queueName,
            expectedCount: 2,
            timeout: TimeSpan.FromSeconds(5)
        );

        Assert.Equal(2, messages.Count);
        Assert.All(messages, m =>
        {
            Assert.Equal(_jobApplicationId, m.JobApplicationId);
            Assert.Equal(_aiUserId, m.AssignedToUserId);
        });
    }
}
