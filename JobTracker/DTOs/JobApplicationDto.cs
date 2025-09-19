using JobTracker.Domain.Entities;

namespace JobTracker.DTOs;

public record JobApplicationDto(
    Guid Id,
    Guid UserId,
    Guid JobPostingId,
    ApplicationStatus Status,
    DateTimeOffset AppliedAt,
    DateTimeOffset? StatusUpdatedAt,
    string? Notes,
    string? CoverLetter,
    string? Resume,
    string? ApplicationSource,
    decimal? ExpectedSalaryMin,
    decimal? ExpectedSalaryMax,
    string? SalaryCurrency,
    DateTimeOffset? LastFollowUpAt,
    DateTimeOffset? NextFollowUpAt,
    DateTimeOffset? InterviewDate,
    string? InterviewNotes,
    string? InterviewType,
    UserDto? User,
    JobPostingDto? JobPosting,
    DateTimeOffset CreatedAt,
    DateTimeOffset UpdatedAt,
    DateTimeOffset? ArchivedAt
);

public record CreateJobApplicationDto(
    Guid UserId,
    Guid JobPostingId,
    ApplicationStatus Status = ApplicationStatus.Applied,
    DateTimeOffset? AppliedAt = null,
    string? Notes = null,
    string? CoverLetter = null,
    string? Resume = null,
    string? ApplicationSource = null,
    decimal? ExpectedSalaryMin = null,
    decimal? ExpectedSalaryMax = null,
    string? SalaryCurrency = null,
    DateTimeOffset? NextFollowUpAt = null,
    DateTimeOffset? InterviewDate = null,
    string? InterviewNotes = null,
    string? InterviewType = null
);

public record UpdateJobApplicationDto(
    ApplicationStatus? Status = null,
    string? Notes = null,
    string? CoverLetter = null,
    string? Resume = null,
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
