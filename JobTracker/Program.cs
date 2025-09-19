using JobTracker.Middleware;
using JobTracker.Persistence;
using Microsoft.EntityFrameworkCore;
using Microsoft.OpenApi.Models;

var builder = WebApplication.CreateBuilder(args);

// Configure logging to capture more detailed information
builder.Logging.ClearProviders();
builder.Logging.AddConsole();
builder.Logging.AddDebug();
if (builder.Environment.IsDevelopment())
{
    builder.Logging.SetMinimumLevel(LogLevel.Debug);
}

// Add services to the container.
builder.Services.AddControllers()
    .AddJsonOptions(options =>
    {
        options.JsonSerializerOptions.PropertyNamingPolicy = System.Text.Json.JsonNamingPolicy.CamelCase;
    });
builder.Services.AddEndpointsApiExplorer();

// Add CORS services
builder.Services.AddCors(options =>
{
    options.AddDefaultPolicy(policy =>
    {
        if (builder.Environment.IsDevelopment())
        {
            // Allow any origin in development
            policy.AllowAnyOrigin()
                  .AllowAnyMethod()
                  .AllowAnyHeader();
        }
        else
        {
            // Restrict to specific origins in production
            policy.WithOrigins("http://localhost:5173")
                  .AllowAnyMethod()
                  .AllowAnyHeader();
        }
    });
});

// Add Swashbuckle OpenAPI services
builder.Services.AddSwaggerGen(config =>
{
    config.SwaggerDoc("v1", new OpenApiInfo
    {
        Title = "JobTracker API",
        Version = "v1",
        Description = "A .NET Web API for tracking job applications, companies, and user information"
    });
});

// Configure database
builder.Services.AddDbContext<JobTrackerDbContext>(options =>
{
    if (builder.Environment.IsEnvironment("Testing"))
    {
        // Use InMemory database for testing
        options.UseInMemoryDatabase("JobTracker");
    }
    else
    {
        // Use PostgreSQL for development and production
        var connectionString = builder.Configuration.GetConnectionString("DefaultConnection");
        options.UseNpgsql(connectionString);
    }
});

var app = builder.Build();

// Add exception logging middleware early in the pipeline
app.UseMiddleware<ExceptionLoggingMiddleware>();

// Configure the HTTP request pipeline.
if (app.Environment.IsDevelopment())
{
    app.UseSwagger();
    app.UseSwaggerUI(config =>
    {
        config.SwaggerEndpoint("/swagger/v1/swagger.json", "JobTracker API v1");
        config.RoutePrefix = "swagger";
        config.DocumentTitle = "JobTracker API Documentation";
    });
}

app.UseHttpsRedirection();

// Enable CORS
app.UseCors();

app.MapControllers();

app.Run();

// Make Program class accessible for testing
public partial class Program { }
