namespace JobTracker.DTOs;

/// <summary>
/// Message published when a job application is assigned to an AI user.
/// This triggers AI agents in the hub-and-spoke model to process the application.
/// </summary>
public record JobApplicationAssignedMessage(
    Guid JobApplicationId,
    Guid AssignedToUserId,
    DateTimeOffset AssignedAt
);
