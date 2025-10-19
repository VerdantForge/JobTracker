namespace JobTracker.Services;

/// <summary>
/// Interface for publishing messages to a message broker.
/// Allows for testability and flexibility in choosing message broker implementations.
/// </summary>
public interface IMessagePublisher
{
    /// <summary>
    /// Publishes a message to the specified queue.
    /// </summary>
    /// <typeparam name="T">The type of message to publish.</typeparam>
    /// <param name="queueName">The name of the queue to publish to.</param>
    /// <param name="message">The message to publish.</param>
    /// <param name="cancellationToken">Cancellation token.</param>
    /// <returns>A task representing the asynchronous operation.</returns>
    Task PublishAsync<T>(string queueName, T message, CancellationToken cancellationToken = default);
}
