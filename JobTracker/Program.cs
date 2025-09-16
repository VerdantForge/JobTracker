using JobTracker.Persistence;
using Microsoft.EntityFrameworkCore;

var builder = WebApplication.CreateBuilder(args);

// Add services to the container.
builder.Services.AddControllers();
builder.Services.AddEndpointsApiExplorer();

// Add NSwag OpenAPI services
builder.Services.AddOpenApiDocument(config =>
{
    config.Title = "JobTracker API";
    config.Version = "v1";
    config.Description = "A .NET Web API for tracking job applications, companies, and user information";
});

builder.Services.AddDbContext<JobTrackerDbContext>(options =>
    options.UseInMemoryDatabase("JobTracker"));

var app = builder.Build();

// Configure the HTTP request pipeline.
if (app.Environment.IsDevelopment())
{
    app.UseOpenApi();
    app.UseSwaggerUi(config =>
    {
        config.DocumentTitle = "JobTracker API Documentation";
        config.Path = "/swagger";
        config.DocumentPath = "/swagger/v1/swagger.json";
    });
}

app.UseHttpsRedirection();
app.MapControllers();

app.Run();

// Make Program class accessible for testing
public partial class Program { }
