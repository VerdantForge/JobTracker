using System.Text;
using System.Text.Json;
using RabbitMQ.Client;
using RabbitMQ.Client.Events;
using Testcontainers.RabbitMq;

namespace JobTracker.Tests.Infrastructure;

public class SharedRabbitMqFixture : IAsyncDisposable
{
    private readonly RabbitMqContainer _rabbitMqContainer;
    private bool _disposed = false;

    public SharedRabbitMqFixture()
    {
        _rabbitMqContainer = new RabbitMqBuilder()
            .WithUsername("test")
            .WithPassword("test")
            .Build();

        // Start the container synchronously during fixture creation
        _rabbitMqContainer.StartAsync().GetAwaiter().GetResult();
    }

    public string GetConnectionString() => _rabbitMqContainer.GetConnectionString();

    public async Task<List<T>> ConsumeMessagesAsync<T>(
        string queueName,
        int expectedCount,
        TimeSpan timeout)
    {
        var messages = new List<T>();
        var connectionString = GetConnectionString();

        var factory = new ConnectionFactory
        {
            Uri = new Uri(connectionString)
        };

        var connection = await factory.CreateConnectionAsync();
        var channel = await connection.CreateChannelAsync();

        try
        {
            // Declare queue to ensure it exists
            await channel.QueueDeclareAsync(
                queue: queueName,
                durable: true,
                exclusive: false,
                autoDelete: false,
                arguments: null
            );

            var consumer = new AsyncEventingBasicConsumer(channel);
            var tcs = new TaskCompletionSource<bool>();
            var consumerTag = string.Empty;

            consumer.ReceivedAsync += async (model, ea) =>
            {
                try
                {
                    var body = ea.Body.ToArray();
                    var messageJson = Encoding.UTF8.GetString(body);
                    var message = JsonSerializer.Deserialize<T>(messageJson);

                    if (message != null)
                    {
                        messages.Add(message);
                    }

                    await channel.BasicAckAsync(ea.DeliveryTag, false);

                    if (messages.Count >= expectedCount)
                    {
                        tcs.TrySetResult(true);
                    }
                }
                catch
                {
                    // Ignore errors during shutdown
                }
            };

            consumerTag = await channel.BasicConsumeAsync(
                queue: queueName,
                autoAck: false,
                consumer: consumer
            );

            // Wait for messages or timeout
            var timeoutTask = Task.Delay(timeout);
            var completedTask = await Task.WhenAny(tcs.Task, timeoutTask);

            // Cancel the consumer
            if (!string.IsNullOrEmpty(consumerTag))
            {
                await channel.BasicCancelAsync(consumerTag);
            }

            // Give a brief moment for cleanup
            await Task.Delay(100);

            return messages;
        }
        finally
        {
            // Properly close the channel and connection
            await channel.CloseAsync();
            await connection.CloseAsync();
            await channel.DisposeAsync();
            await connection.DisposeAsync();
        }
    }

    public async Task PurgeQueueAsync(string queueName)
    {
        var connectionString = GetConnectionString();
        var factory = new ConnectionFactory
        {
            Uri = new Uri(connectionString)
        };

        using var connection = await factory.CreateConnectionAsync();
        using var channel = await connection.CreateChannelAsync();

        // Declare queue to ensure it exists
        await channel.QueueDeclareAsync(
            queue: queueName,
            durable: true,
            exclusive: false,
            autoDelete: false,
            arguments: null
        );

        // Purge all messages
        await channel.QueuePurgeAsync(queueName);
    }

    public async ValueTask DisposeAsync()
    {
        if (!_disposed)
        {
            await _rabbitMqContainer.DisposeAsync();
            _disposed = true;
        }
    }
}

[CollectionDefinition("RabbitMQ")]
public class RabbitMqCollectionFixture : ICollectionFixture<SharedRabbitMqFixture>
{
    // This class has no code, and is never created. Its purpose is simply
    // to be the place to apply [CollectionDefinition] and all the
    // ICollectionFixture<> interfaces.
}
