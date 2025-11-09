using Amazon.S3;
using Amazon.Runtime;
using JobTracker.Middleware;
using JobTracker.Persistence;
using JobTracker.Services;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.JwtBearer;
using Microsoft.EntityFrameworkCore;
using Microsoft.IdentityModel.Tokens;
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

// Register Clerk M2M token service
builder.Services.AddHttpClient<IClerkM2MTokenService, ClerkM2MTokenService>((sp, client) =>
{
    client.BaseAddress = new Uri("https://api.clerk.com/v1/");
    client.Timeout = TimeSpan.FromSeconds(10);
});

// Configure Clerk authentication with PolicyScheme to route between JWT and M2M handlers
builder.Services.AddAuthentication(options =>
{
    // Set PolicyScheme as the default scheme
    options.DefaultScheme = "SmartBearer";
    options.DefaultChallengeScheme = "SmartBearer";
})
.AddPolicyScheme("SmartBearer", "Smart Bearer Token Router", options =>
{
    options.ForwardDefaultSelector = context =>
    {
        // Extract token from Authorization header
        var authHeader = context.Request.Headers.Authorization.FirstOrDefault();
        if (string.IsNullOrEmpty(authHeader))
        {
            return JwtBearerDefaults.AuthenticationScheme; // Default to JWT
        }

        var token = authHeader.StartsWith("Bearer ", StringComparison.OrdinalIgnoreCase)
            ? authHeader.Substring("Bearer ".Length).Trim()
            : authHeader;

        // Route based on token prefix
        if (token.StartsWith("mt_", StringComparison.OrdinalIgnoreCase))
        {
            var logger = context.RequestServices.GetRequiredService<ILogger<Program>>();
            logger.LogDebug("Routing to ClerkM2M handler for M2M token");
            return "ClerkM2M";
        }

        var jwtLogger = context.RequestServices.GetRequiredService<ILogger<Program>>();
        jwtLogger.LogDebug("Routing to JWT Bearer handler for user token");
        return JwtBearerDefaults.AuthenticationScheme;
    };
})
.AddJwtBearer(options =>
{
    var authority = builder.Configuration["Clerk:Authority"];
    options.Authority = authority;

    options.TokenValidationParameters = new TokenValidationParameters
    {
        ValidateIssuer = true,
        ValidIssuer = authority,
        ValidateAudience = false, // Clerk doesn't use audience by default
        ValidAlgorithms = new[] { "RS256" }, // Explicit algorithm as recommended by Clerk
        ValidateLifetime = true,
        ValidateIssuerSigningKey = true,
        NameClaimType = "name",
        RoleClaimType = "role"
    };

    options.Events = new JwtBearerEvents
    {
        OnAuthenticationFailed = context =>
        {
            var logger = context.HttpContext.RequestServices.GetRequiredService<ILogger<Program>>();
            logger.LogError(context.Exception, "JWT authentication failed");
            return Task.CompletedTask;
        },
        OnTokenValidated = context =>
        {
            var logger = context.HttpContext.RequestServices.GetRequiredService<ILogger<Program>>();
            var config = context.HttpContext.RequestServices.GetRequiredService<IConfiguration>();
            var env = context.HttpContext.RequestServices.GetRequiredService<IWebHostEnvironment>();

            // Validate azp (authorized parties) claim for CSRF protection
            // Only enforced in production or when explicitly configured
            var enforceAzp = config.GetValue<bool>("Clerk:EnforceAuthorizedParties", !env.IsDevelopment());

            if (enforceAzp)
            {
                var authorizedParties = config.GetSection("Clerk:AuthorizedParties").Get<string[]>() ?? Array.Empty<string>();
                var azp = context.Principal?.FindFirst("azp")?.Value;

                if (azp != null && authorizedParties.Length > 0 && !authorizedParties.Contains(azp))
                {
                    logger.LogWarning("Token rejected: Invalid azp claim '{Azp}'. Allowed parties: {AllowedParties}",
                        azp, string.Join(", ", authorizedParties));
                    context.Fail($"Invalid authorized party: {azp}");
                    return Task.CompletedTask;
                }

                if (authorizedParties.Length > 0)
                {
                    logger.LogDebug("Token azp claim validated: {Azp}", azp ?? "(none)");
                }
            }

            logger.LogInformation("JWT token validated for user: {UserId}",
                context.Principal?.FindFirst("sub")?.Value ?? "Unknown");
            return Task.CompletedTask;
        }
    };
})
.AddScheme<AuthenticationSchemeOptions, ClerkM2MAuthenticationHandler>(
    "ClerkM2M",
    options => { });

builder.Services.AddAuthorization(options =>
{
    // Require authentication by default for all endpoints
    options.FallbackPolicy = options.DefaultPolicy;
});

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

    // Define JWT Bearer authentication for user tokens
    config.AddSecurityDefinition("Bearer", new OpenApiSecurityScheme
    {
        Description = "JWT Authorization header for user authentication. Enter your JWT token from Clerk (without 'Bearer' prefix).",
        Name = "Authorization",
        In = ParameterLocation.Header,
        Type = SecuritySchemeType.Http,
        Scheme = "bearer",
        BearerFormat = "JWT"
    });

    // Define M2M token authentication for service-to-service communication
    config.AddSecurityDefinition("M2M", new OpenApiSecurityScheme
    {
        Description = "M2M token for service-to-service authentication. Enter your M2M token from Clerk (starts with 'mt_', without 'Bearer' prefix).",
        Name = "Authorization",
        In = ParameterLocation.Header,
        Type = SecuritySchemeType.Http,
        Scheme = "bearer",
        BearerFormat = "M2M Token"
    });

    // Configure security requirement to accept either JWT or M2M authentication
    config.AddSecurityRequirement(new OpenApiSecurityRequirement
    {
        {
            new OpenApiSecurityScheme
            {
                Reference = new OpenApiReference
                {
                    Type = ReferenceType.SecurityScheme,
                    Id = "Bearer"
                }
            },
            Array.Empty<string>()
        },
        {
            new OpenApiSecurityScheme
            {
                Reference = new OpenApiReference
                {
                    Type = ReferenceType.SecurityScheme,
                    Id = "M2M"
                }
            },
            Array.Empty<string>()
        }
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

// Register Clerk user identity service for JIT provisioning
builder.Services.AddScoped<IUserIdentityService, UserIdentityService>();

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

// Enable authentication and authorization
app.UseAuthentication();
app.UseAuthorization();

// Add Clerk user middleware for JIT provisioning (after authentication)
app.UseClerkUser();

// Map health check endpoint
app.MapHealthChecks("/health");

app.MapControllers();

app.Run();

// Make Program class accessible for testing
public partial class Program { }
