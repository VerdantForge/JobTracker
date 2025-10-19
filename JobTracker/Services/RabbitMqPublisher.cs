using System.Text;
using System.Text.Json;
using RabbitMQ.Client;

namespace JobTracker.Services;

/// <summary>
/// RabbitMQ implementation of the message publisher.
/// Uses a singleton connection and manages channels for publishing messages.
/// </summary>
public class RabbitMqPublisher : IMessagePublisher, IDisposable
{
    private readonly IConnection _connection;
    private readonly ILogger<RabbitMqPublisher> _logger;
    private bool _disposed;

    public RabbitMqPublisher(IConfiguration configuration, ILogger<RabbitMqPublisher> logger)
    {
        _logger = logger;

        var factory = new ConnectionFactory
        {
            HostName = configuration["RabbitMQ:Host"] ?? "localhost",
            Port = int.Parse(configuration["RabbitMQ:Port"] ?? "5672"),
            UserName = configuration["RabbitMQ:Username"] ?? "guest",
            Password = configuration["RabbitMQ:Password"] ?? "guest",
            VirtualHost = configuration["RabbitMQ:VirtualHost"] ?? "/",
            AutomaticRecoveryEnabled = true,
            NetworkRecoveryInterval = TimeSpan.FromSeconds(10)
        };

        try
        {
            _connection = factory.CreateConnectionAsync().GetAwaiter().GetResult();
            _logger.LogInformation("Successfully connected to RabbitMQ at {Host}:{Port}", factory.HostName, factory.Port);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Failed to connect to RabbitMQ at {Host}:{Port}", factory.HostName, factory.Port);
            throw;
        }
    }

    public async Task PublishAsync<T>(string queueName, T message, CancellationToken cancellationToken = default)
    {
        if (_disposed)
        {
            throw new ObjectDisposedException(nameof(RabbitMqPublisher));
        }

        try
        {
            using var channel = await _connection.CreateChannelAsync(cancellationToken: cancellationToken);

            // Declare queue as durable (survives broker restart)
            await channel.QueueDeclareAsync(
                queue: queueName,
                durable: true,
                exclusive: false,
                autoDelete: false,
                arguments: null,
                cancellationToken: cancellationToken
            );

            // Serialize message to JSON
            var messageJson = JsonSerializer.Serialize(message);
            var body = Encoding.UTF8.GetBytes(messageJson);

            // Create properties for persistent messages
            var properties = new BasicProperties
            {
                Persistent = true,
                ContentType = "application/json"
            };

            // Publish message
            await channel.BasicPublishAsync(
                exchange: string.Empty,
                routingKey: queueName,
                mandatory: false,
                basicProperties: properties,
                body: body,
                cancellationToken: cancellationToken
            );

            _logger.LogInformation(
                "Published message to queue {QueueName}: {MessageType}",
                queueName,
                typeof(T).Name
            );
        }
        catch (Exception ex)
        {
            _logger.LogError(
                ex,
                "Failed to publish message to queue {QueueName}: {MessageType}",
                queueName,
                typeof(T).Name
            );

            // Fire-and-forget: We don't throw, so the operation that triggered this message succeeds
            // even if message publishing fails. This prevents RabbitMQ outages from breaking the application.
            // However, we do log the error for monitoring and debugging.
        }
    }

    public void Dispose()
    {
        if (_disposed)
        {
            return;
        }

        _connection?.Dispose();
        _disposed = true;
    }
}
