using JobTracker.Domain.ValueObjects;

namespace JobTracker.Domain.Entities;

public enum ApplicationStatus
{
    Draft = 0,
    Preparing = 1,
    Submitted = 2,
    Screening = 3,
    Interviewing = 4,
    Offer = 5,
    Hired = 6,
    Rejected = 7,
    Withdrawn = 8
}

public class JobApplication : BaseEntity
{
    public Guid OrganizationId { get; set; }
    public Guid JobPostingId { get; set; }
    public Guid ApplicantUserId { get; set; }
    public Guid? AssignedToUserId { get; set; }

    public string Title { get; set; } = string.Empty;
    public ApplicationStatus Status { get; set; } = ApplicationStatus.Draft;
    public DateTimeOffset? StatusChangedAt { get; set; }
    public DateTimeOffset? SubmittedAt { get; set; }

    public string? Notes { get; set; }
    public string? CoverLetter { get; set; }
    public Guid? ResumeId { get; set; }
    public string? ApplicationSource { get; set; } // LinkedIn, Company Website, etc.

    // Salary expectations for this specific application
    public decimal? ExpectedSalaryMin { get; set; }
    public decimal? ExpectedSalaryMax { get; set; }
    public string? SalaryCurrency { get; set; }

    // Follow-up tracking
    public DateTimeOffset? LastFollowUpAt { get; set; }
    public DateTimeOffset? NextFollowUpAt { get; set; }

    // Interview details
    public DateTimeOffset? InterviewDate { get; set; }
    public string? InterviewNotes { get; set; }
    public string? InterviewType { get; set; } // Phone, Video, In-Person

    private readonly List<ExternalId> _externalIds = new();
    public IReadOnlyCollection<ExternalId> ExternalIds => _externalIds.AsReadOnly();

    // Navigation properties
    public User? ApplicantUser { get; set; }
    public User? AssignedToUser { get; set; }
    public JobPosting? JobPosting { get; set; }
    public Resume? Resume { get; set; }

    public void UpdateStatus(ApplicationStatus newStatus)
    {
        Status = newStatus;
        StatusChangedAt = DateTimeOffset.UtcNow;

        // Automatically set SubmittedAt when status changes to Submitted
        if (newStatus == ApplicationStatus.Submitted && SubmittedAt == null)
        {
            SubmittedAt = DateTimeOffset.UtcNow;
        }

        Touch();
    }

    public void AssignTo(Guid? userId)
    {
        AssignedToUserId = userId;
        Touch();
    }

    public void Submit()
    {
        if (Status == ApplicationStatus.Draft || Status == ApplicationStatus.Preparing)
        {
            UpdateStatus(ApplicationStatus.Submitted);
        }
    }

    public void AddExternalId(ExternalId externalId)
    {
        if (_externalIds.Any(e => e.System == externalId.System && e.Value == externalId.Value)) return;
        _externalIds.Add(externalId);
        Touch();
    }

    public void AddNote(string note)
    {
        if (string.IsNullOrWhiteSpace(Notes))
        {
            Notes = note;
        }
        else
        {
            Notes += Environment.NewLine + $"[{DateTimeOffset.UtcNow:yyyy-MM-dd HH:mm}] {note}";
        }
        Touch();
    }

    public void ScheduleFollowUp(DateTimeOffset followUpDate)
    {
        NextFollowUpAt = followUpDate;
        Touch();
    }

    public void RecordFollowUp(string? notes = null)
    {
        LastFollowUpAt = DateTimeOffset.UtcNow;
        NextFollowUpAt = null;

        if (!string.IsNullOrWhiteSpace(notes))
        {
            AddNote($"Follow-up: {notes}");
        }

        Touch();
    }

    /// <summary>
    /// Validates that the applicant user is of type Human.
    /// AI users cannot be applicants.
    /// </summary>
    public static void ValidateApplicantUserType(User user)
    {
        if (user.Type != UserType.Human)
        {
            throw new InvalidOperationException($"Only Human users can be applicants. User '{user.DisplayName}' (ID: {user.Id}) is of type {user.Type}.");
        }
    }
}
