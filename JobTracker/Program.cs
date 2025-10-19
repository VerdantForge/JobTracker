using Amazon.S3;
using Amazon.Runtime;
using JobTracker.Middleware;
using JobTracker.Persistence;
using JobTracker.Services;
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
    // Use PostgreSQL for all environments (tests use testcontainers)
    var connectionString = builder.Configuration.GetConnectionString("DefaultConnection");
    options.UseNpgsql(connectionString);
});

// Configure S3 client for MinIO
builder.Services.AddSingleton<IAmazonS3>(sp =>
{
    var config = sp.GetRequiredService<IConfiguration>();
    var s3Config = new AmazonS3Config
    {
        ServiceURL = config["S3:ServiceUrl"],
        ForcePathStyle = bool.Parse(config["S3:ForcePathStyle"] ?? "true")
    };

    var credentials = new BasicAWSCredentials(
        config["S3:AccessKey"],
        config["S3:SecretKey"]
    );

    return new AmazonS3Client(credentials, s3Config);
});

// Register storage service
builder.Services.AddScoped<IStorageService, S3StorageService>();

// Register RabbitMQ message publisher as singleton (maintains single connection)
builder.Services.AddSingleton<IMessagePublisher, RabbitMqPublisher>();

// Add health checks
builder.Services.AddHealthChecks()
    .AddCheck<RabbitMqHealthCheck>("rabbitmq", tags: new[] { "messaging", "rabbitmq" });

var app = builder.Build();

// Run migrations automatically in Development
if (app.Environment.IsDevelopment())
{
    using (var scope = app.Services.CreateScope())
    {
        var db = scope.ServiceProvider.GetRequiredService<JobTrackerDbContext>();
        db.Database.Migrate();
    }
}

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

// Map health check endpoint
app.MapHealthChecks("/health");

app.MapControllers();

app.Run();

// Make Program class accessible for testing
public partial class Program { }
