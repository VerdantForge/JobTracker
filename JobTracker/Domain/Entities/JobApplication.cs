namespace JobTracker.Domain.Entities;

public enum ApplicationStatus
{
    Applied = 0,
    InReview = 1,
    PhoneScreening = 2,
    TechnicalInterview = 3,
    OnSiteInterview = 4,
    FinalInterview = 5,
    Offered = 6,
    Accepted = 7,
    Rejected = 8,
    Withdrawn = 9
}

public class JobApplication : BaseEntity
{
    public Guid UserId { get; set; }
    public Guid JobPostingId { get; set; }

    public ApplicationStatus Status { get; set; } = ApplicationStatus.Applied;
    public DateTimeOffset AppliedAt { get; set; } = DateTimeOffset.UtcNow;
    public DateTimeOffset? StatusUpdatedAt { get; set; }

    public string? Notes { get; set; }
    public string? CoverLetter { get; set; }
    public string? Resume { get; set; } // Could be file path or content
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

    // Navigation properties
    public User? User { get; set; }
    public JobPosting? JobPosting { get; set; }

    public void UpdateStatus(ApplicationStatus newStatus)
    {
        Status = newStatus;
        StatusUpdatedAt = DateTimeOffset.UtcNow;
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
}
