using JobTracker.Domain.Entities;
using JobTracker.Domain.ValueObjects;

namespace JobTracker.DTOs;

public record JobApplicationDto(
    Guid Id,
    Guid OrganizationId,
    Guid JobPostingId,
    Guid ApplicantUserId,
    Guid? AssignedToUserId,
    string Title,
    ApplicationStatus Status,
    DateTimeOffset? StatusChangedAt,
    DateTimeOffset? SubmittedAt,
    string? Notes,
    string? CoverLetter,
    Guid? ResumeId,
    string? ApplicationSource,
    decimal? ExpectedSalaryMin,
    decimal? ExpectedSalaryMax,
    string? SalaryCurrency,
    DateTimeOffset? LastFollowUpAt,
    DateTimeOffset? NextFollowUpAt,
    DateTimeOffset? InterviewDate,
    string? InterviewNotes,
    string? InterviewType,
    IReadOnlyCollection<ExternalIdDto> ExternalIds,
    UserDto? ApplicantUser,
    UserDto? AssignedToUser,
    JobPostingDto? JobPosting,
    ResumeDto? Resume,
    DateTimeOffset CreatedAt,
    DateTimeOffset UpdatedAt,
    DateTimeOffset? ArchivedAt
);

public record CreateJobApplicationDto(
    Guid OrganizationId,
    Guid JobPostingId,
    Guid ApplicantUserId,
    Guid? AssignedToUserId = null,
    string Title = "",
    ApplicationStatus Status = ApplicationStatus.Draft,
    string? Notes = null,
    string? CoverLetter = null,
    Guid? ResumeId = null,
    string? ApplicationSource = null,
    decimal? ExpectedSalaryMin = null,
    decimal? ExpectedSalaryMax = null,
    string? SalaryCurrency = null,
    DateTimeOffset? NextFollowUpAt = null,
    DateTimeOffset? InterviewDate = null,
    string? InterviewNotes = null,
    string? InterviewType = null,
    ICollection<ExternalIdDto>? ExternalIds = null
);

public record UpdateJobApplicationDto(
    ApplicationStatus? Status = null,
    string? Notes = null,
    string? CoverLetter = null,
    Guid? ResumeId = null,
    string? ApplicationSource = null,
    decimal? ExpectedSalaryMin = null,
    decimal? ExpectedSalaryMax = null,
    string? SalaryCurrency = null,
    DateTimeOffset? NextFollowUpAt = null,
    DateTimeOffset? InterviewDate = null,
    string? InterviewNotes = null,
    string? InterviewType = null
);

public record UpdateApplicationStatusDto(
    ApplicationStatus Status
);

public record AddApplicationNoteDto(
    string Note
);

public record ScheduleFollowUpDto(
    DateTimeOffset FollowUpDate
);

public record RecordFollowUpDto(
    string? Notes = null
);
