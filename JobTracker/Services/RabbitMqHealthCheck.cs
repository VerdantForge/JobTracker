using Microsoft.Extensions.Diagnostics.HealthChecks;
using RabbitMQ.Client;

namespace JobTracker.Services;

/// <summary>
/// Health check for RabbitMQ connection.
/// Verifies that the application can connect to RabbitMQ and the connection is healthy.
/// </summary>
public class RabbitMqHealthCheck : IHealthCheck
{
    private readonly IConfiguration _configuration;

    public RabbitMqHealthCheck(IConfiguration configuration)
    {
        _configuration = configuration;
    }

    public async Task<HealthCheckResult> CheckHealthAsync(
        HealthCheckContext context,
        CancellationToken cancellationToken = default)
    {
        try
        {
            var factory = new ConnectionFactory
            {
                HostName = _configuration["RabbitMQ:Host"] ?? "localhost",
                Port = int.Parse(_configuration["RabbitMQ:Port"] ?? "5672"),
                UserName = _configuration["RabbitMQ:Username"] ?? "guest",
                Password = _configuration["RabbitMQ:Password"] ?? "guest",
                VirtualHost = _configuration["RabbitMQ:VirtualHost"] ?? "/",
                RequestedConnectionTimeout = TimeSpan.FromSeconds(5)
            };

            using var connection = await factory.CreateConnectionAsync(cancellationToken);

            if (connection.IsOpen)
            {
                return HealthCheckResult.Healthy("RabbitMQ connection is healthy");
            }

            return HealthCheckResult.Unhealthy("RabbitMQ connection is not open");
        }
        catch (Exception ex)
        {
            return HealthCheckResult.Unhealthy(
                "RabbitMQ connection failed",
                ex,
                new Dictionary<string, object>
                {
                    { "host", _configuration["RabbitMQ:Host"] ?? "localhost" },
                    { "port", _configuration["RabbitMQ:Port"] ?? "5672" }
                }
            );
        }
    }
}
