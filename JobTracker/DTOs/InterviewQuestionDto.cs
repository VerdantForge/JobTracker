using JobTracker.Domain.Entities;

namespace JobTracker.DTOs;

public record InterviewQuestionDto(
    Guid Id,
    Guid InterviewContextId,
    string Question,
    string Answer,
    GeneratedBy GeneratedBy,
    decimal? ConfidenceScore,
    string? Notes,
    DateTimeOffset CreatedAt,
    DateTimeOffset UpdatedAt,
    DateTimeOffset? ArchivedAt
);

public record CreateInterviewQuestionDto(
    Guid InterviewContextId,
    string Question,
    string Answer,
    GeneratedBy GeneratedBy = GeneratedBy.Human,
    decimal? ConfidenceScore = null,
    string? Notes = null
);

public record UpdateInterviewQuestionDto(
    string? Question = null,
    string? Answer = null,
    GeneratedBy? GeneratedBy = null,
    decimal? ConfidenceScore = null,
    string? Notes = null
);
