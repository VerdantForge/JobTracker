using JobTracker.Domain.Entities;

namespace JobTracker.DTOs;

public record InterviewContextDto(
    Guid Id,
    Guid OrganizationId,
    Guid? JobPostingId,
    Guid? CompanyId,
    Guid? JobApplicationId,
    InterviewType InterviewType,
    string? Notes,
    JobPostingDto? JobPosting,
    CompanyDto? Company,
    JobApplicationDto? JobApplication,
    IReadOnlyCollection<InterviewQuestionDto> Questions,
    DateTimeOffset CreatedAt,
    DateTimeOffset UpdatedAt,
    DateTimeOffset? ArchivedAt
);

public record CreateInterviewContextDto(
    Guid OrganizationId,
    Guid? JobPostingId = null,
    Guid? CompanyId = null,
    Guid? JobApplicationId = null,
    InterviewType InterviewType = InterviewType.Simulated,
    string? Notes = null
);

public record UpdateInterviewContextDto(
    Guid? JobPostingId = null,
    Guid? CompanyId = null,
    Guid? JobApplicationId = null,
    InterviewType? InterviewType = null,
    string? Notes = null
);
