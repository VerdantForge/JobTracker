using Xunit;
using JobTracker.Domain.Entities;
using JobTracker.Domain.ValueObjects;

namespace JobTracker.Tests.Entities;

public class JobApplicationTests
{
    [Fact]
    public void Constructor_SetsDefaults()
    {
        var jobApplication = new JobApplication();

        Assert.NotEqual(Guid.Empty, jobApplication.Id);
        Assert.Equal(Guid.Empty, jobApplication.OrganizationId);
        Assert.Equal(Guid.Empty, jobApplication.JobPostingId);
        Assert.Equal(Guid.Empty, jobApplication.ApplicantUserId);
        Assert.Null(jobApplication.AssignedToUserId);
        Assert.Equal(string.Empty, jobApplication.Title);
        Assert.Equal(ApplicationStatus.Draft, jobApplication.Status);
        Assert.Null(jobApplication.StatusChangedAt);
        Assert.Null(jobApplication.SubmittedAt);
        Assert.Null(jobApplication.Notes);
        Assert.Null(jobApplication.CoverLetter);
        Assert.Null(jobApplication.ResumeId);
        Assert.Null(jobApplication.ApplicationSource);
        Assert.Null(jobApplication.ExpectedSalaryMin);
        Assert.Null(jobApplication.ExpectedSalaryMax);
        Assert.Null(jobApplication.SalaryCurrency);
        Assert.Null(jobApplication.LastFollowUpAt);
        Assert.Null(jobApplication.NextFollowUpAt);
        Assert.Null(jobApplication.InterviewDate);
        Assert.Null(jobApplication.InterviewNotes);
        Assert.Null(jobApplication.InterviewType);
        Assert.Empty(jobApplication.ExternalIds);
        Assert.True(jobApplication.CreatedAt <= DateTimeOffset.UtcNow);
        Assert.True(jobApplication.UpdatedAt <= DateTimeOffset.UtcNow);
        Assert.Null(jobApplication.ArchivedAt);
    }

    [Fact]
    public void Properties_CanBeSet()
    {
        var organizationId = Guid.NewGuid();
        var applicantUserId = Guid.NewGuid();
        var assignedToUserId = Guid.NewGuid();
        var jobPostingId = Guid.NewGuid();
        var resumeId = Guid.NewGuid();
        var interviewDate = DateTimeOffset.UtcNow.AddDays(7);

        var jobApplication = new JobApplication
        {
            OrganizationId = organizationId,
            JobPostingId = jobPostingId,
            ApplicantUserId = applicantUserId,
            AssignedToUserId = assignedToUserId,
            Title = "Software Engineer Application",
            Status = ApplicationStatus.Screening,
            Notes = "Initial notes",
            CoverLetter = "Cover letter content",
            ResumeId = resumeId,
            ApplicationSource = "LinkedIn",
            ExpectedSalaryMin = 50000,
            ExpectedSalaryMax = 70000,
            SalaryCurrency = "USD",
            InterviewDate = interviewDate,
            InterviewNotes = "Interview notes",
            InterviewType = "Video"
        };

        Assert.Equal(organizationId, jobApplication.OrganizationId);
        Assert.Equal(jobPostingId, jobApplication.JobPostingId);
        Assert.Equal(applicantUserId, jobApplication.ApplicantUserId);
        Assert.Equal(assignedToUserId, jobApplication.AssignedToUserId);
        Assert.Equal("Software Engineer Application", jobApplication.Title);
        Assert.Equal(ApplicationStatus.Screening, jobApplication.Status);
        Assert.Equal("Initial notes", jobApplication.Notes);
        Assert.Equal("Cover letter content", jobApplication.CoverLetter);
        Assert.Equal(resumeId, jobApplication.ResumeId);
        Assert.Equal("LinkedIn", jobApplication.ApplicationSource);
        Assert.Equal(50000, jobApplication.ExpectedSalaryMin);
        Assert.Equal(70000, jobApplication.ExpectedSalaryMax);
        Assert.Equal("USD", jobApplication.SalaryCurrency);
        Assert.Equal(interviewDate, jobApplication.InterviewDate);
        Assert.Equal("Interview notes", jobApplication.InterviewNotes);
        Assert.Equal("Video", jobApplication.InterviewType);
    }

    [Theory]
    [InlineData(ApplicationStatus.Draft)]
    [InlineData(ApplicationStatus.Preparing)]
    [InlineData(ApplicationStatus.Submitted)]
    [InlineData(ApplicationStatus.Screening)]
    [InlineData(ApplicationStatus.Interviewing)]
    [InlineData(ApplicationStatus.Offer)]
    [InlineData(ApplicationStatus.Hired)]
    [InlineData(ApplicationStatus.Rejected)]
    [InlineData(ApplicationStatus.Withdrawn)]
    public void UpdateStatus_SetsStatusAndTimestamp(ApplicationStatus newStatus)
    {
        var jobApplication = new JobApplication();
        var originalUpdatedAt = jobApplication.UpdatedAt;

        Thread.Sleep(5); // Ensure clock tick
        jobApplication.UpdateStatus(newStatus);

        Assert.Equal(newStatus, jobApplication.Status);
        Assert.NotNull(jobApplication.StatusChangedAt);
        Assert.True(jobApplication.StatusChangedAt <= DateTimeOffset.UtcNow);
        Assert.True(jobApplication.UpdatedAt > originalUpdatedAt);
    }

    [Fact]
    public void UpdateStatus_ToSubmitted_SetsSubmittedAt()
    {
        var jobApplication = new JobApplication();
        Assert.Null(jobApplication.SubmittedAt);

        jobApplication.UpdateStatus(ApplicationStatus.Submitted);

        Assert.NotNull(jobApplication.SubmittedAt);
        Assert.True(jobApplication.SubmittedAt <= DateTimeOffset.UtcNow);
    }

    [Fact]
    public void UpdateStatus_ToSubmitted_DoesNotOverrideExistingSubmittedAt()
    {
        var jobApplication = new JobApplication();
        var existingSubmittedAt = DateTimeOffset.UtcNow.AddDays(-1);

        // Manually set SubmittedAt to simulate it was already submitted
        jobApplication.GetType().GetProperty("SubmittedAt")!.SetValue(jobApplication, existingSubmittedAt);

        jobApplication.UpdateStatus(ApplicationStatus.Submitted);

        Assert.Equal(existingSubmittedAt, jobApplication.SubmittedAt);
    }

    [Fact]
    public void AssignTo_SetsAssignedToUserId()
    {
        var jobApplication = new JobApplication();
        var userId = Guid.NewGuid();
        var originalUpdatedAt = jobApplication.UpdatedAt;

        Thread.Sleep(5); // Ensure clock tick
        jobApplication.AssignTo(userId);

        Assert.Equal(userId, jobApplication.AssignedToUserId);
        Assert.True(jobApplication.UpdatedAt > originalUpdatedAt);
    }

    [Fact]
    public void AssignTo_WithNull_ClearsAssignment()
    {
        var jobApplication = new JobApplication();
        var userId = Guid.NewGuid();

        jobApplication.AssignTo(userId);
        Assert.Equal(userId, jobApplication.AssignedToUserId);

        jobApplication.AssignTo(null);
        Assert.Null(jobApplication.AssignedToUserId);
    }

    [Theory]
    [InlineData(ApplicationStatus.Draft)]
    [InlineData(ApplicationStatus.Preparing)]
    public void Submit_FromDraftOrPreparing_ChangesToSubmitted(ApplicationStatus initialStatus)
    {
        var jobApplication = new JobApplication();
        jobApplication.GetType().GetProperty("Status")!.SetValue(jobApplication, initialStatus);

        jobApplication.Submit();

        Assert.Equal(ApplicationStatus.Submitted, jobApplication.Status);
        Assert.NotNull(jobApplication.SubmittedAt);
    }

    [Theory]
    [InlineData(ApplicationStatus.Submitted)]
    [InlineData(ApplicationStatus.Screening)]
    [InlineData(ApplicationStatus.Interviewing)]
    public void Submit_FromOtherStatuses_DoesNotChange(ApplicationStatus initialStatus)
    {
        var jobApplication = new JobApplication();
        jobApplication.GetType().GetProperty("Status")!.SetValue(jobApplication, initialStatus);

        jobApplication.Submit();

        Assert.Equal(initialStatus, jobApplication.Status);
    }

    [Fact]
    public void AddExternalId_AddsNewExternalId()
    {
        var jobApplication = new JobApplication();
        var externalId = ExternalId.Create("LinkedIn", "12345");

        jobApplication.AddExternalId(externalId);

        Assert.Single(jobApplication.ExternalIds);
        Assert.Contains(externalId, jobApplication.ExternalIds);
    }

    [Fact]
    public void AddExternalId_PreventsDuplicates()
    {
        var jobApplication = new JobApplication();
        var externalId1 = ExternalId.Create("LinkedIn", "12345");
        var externalId2 = ExternalId.Create("LinkedIn", "12345");

        jobApplication.AddExternalId(externalId1);
        jobApplication.AddExternalId(externalId2);

        Assert.Single(jobApplication.ExternalIds);
    }

    [Fact]
    public void AddNote_AddsFirstNote()
    {
        var jobApplication = new JobApplication();
        var note = "This is a test note";

        jobApplication.AddNote(note);

        Assert.Equal(note, jobApplication.Notes);
    }

    [Fact]
    public void AddNote_AppendsToExistingNotes()
    {
        var jobApplication = new JobApplication();
        var firstNote = "First note";
        var secondNote = "Second note";

        jobApplication.AddNote(firstNote);
        jobApplication.AddNote(secondNote);

        Assert.Contains(firstNote, jobApplication.Notes);
        Assert.Contains(secondNote, jobApplication.Notes);
        Assert.Contains(Environment.NewLine, jobApplication.Notes);
    }

    [Fact]
    public void AddNote_UpdatesTimestamp()
    {
        var jobApplication = new JobApplication();
        var originalUpdatedAt = jobApplication.UpdatedAt;

        Thread.Sleep(5); // Ensure clock tick
        jobApplication.AddNote("Test note");

        Assert.True(jobApplication.UpdatedAt > originalUpdatedAt);
    }

    [Fact]
    public void ScheduleFollowUp_SetsNextFollowUpAt()
    {
        var jobApplication = new JobApplication();
        var followUpDate = DateTimeOffset.UtcNow.AddDays(7);
        var originalUpdatedAt = jobApplication.UpdatedAt;

        Thread.Sleep(5); // Ensure clock tick
        jobApplication.ScheduleFollowUp(followUpDate);

        Assert.Equal(followUpDate, jobApplication.NextFollowUpAt);
        Assert.True(jobApplication.UpdatedAt > originalUpdatedAt);
    }

    [Fact]
    public void RecordFollowUp_ClearsNextFollowUpAndSetsLast()
    {
        var jobApplication = new JobApplication();
        var followUpDate = DateTimeOffset.UtcNow.AddDays(7);
        jobApplication.ScheduleFollowUp(followUpDate);

        var originalUpdatedAt = jobApplication.UpdatedAt;
        Thread.Sleep(5); // Ensure clock tick

        jobApplication.RecordFollowUp();

        Assert.Null(jobApplication.NextFollowUpAt);
        Assert.NotNull(jobApplication.LastFollowUpAt);
        Assert.True(jobApplication.LastFollowUpAt <= DateTimeOffset.UtcNow);
        Assert.True(jobApplication.UpdatedAt > originalUpdatedAt);
    }

    [Fact]
    public void RecordFollowUp_WithNotes_AddsNotesToNotes()
    {
        var jobApplication = new JobApplication();
        var followUpNotes = "Called and left voicemail";

        jobApplication.RecordFollowUp(followUpNotes);

        Assert.Contains("Follow-up:", jobApplication.Notes);
        Assert.Contains(followUpNotes, jobApplication.Notes);
    }

    [Fact]
    public void RecordFollowUp_WithoutNotes_DoesNotAddToNotes()
    {
        var jobApplication = new JobApplication();

        jobApplication.RecordFollowUp();

        Assert.Null(jobApplication.Notes);
    }

    [Fact]
    public void RecordFollowUp_WithEmptyNotes_DoesNotAddToNotes()
    {
        var jobApplication = new JobApplication();

        jobApplication.RecordFollowUp(string.Empty);

        Assert.Null(jobApplication.Notes);
    }

    [Fact]
    public void RecordFollowUp_WithWhitespaceNotes_DoesNotAddToNotes()
    {
        var jobApplication = new JobApplication();

        jobApplication.RecordFollowUp("   ");

        Assert.Null(jobApplication.Notes);
    }

    [Fact]
    public void Touch_UpdatesTimestamp()
    {
        var jobApplication = new JobApplication();
        var originalUpdatedAt = jobApplication.UpdatedAt;

        Thread.Sleep(5); // Ensure clock tick
        jobApplication.Touch();

        Assert.True(jobApplication.UpdatedAt > originalUpdatedAt);
    }

    [Fact]
    public void Archive_SetsArchivedAt()
    {
        var jobApplication = new JobApplication();
        Assert.Null(jobApplication.ArchivedAt);

        jobApplication.Archive();

        Assert.NotNull(jobApplication.ArchivedAt);
        Assert.True(jobApplication.ArchivedAt <= DateTimeOffset.UtcNow);
    }

    [Fact]
    public void ValidateApplicantUserType_WithHumanUser_DoesNotThrow()
    {
        var humanUser = new User
        {
            DisplayName = "John Doe",
            Type = UserType.Human
        };

        var exception = Record.Exception(() => JobApplication.ValidateApplicantUserType(humanUser));

        Assert.Null(exception);
    }

    [Fact]
    public void ValidateApplicantUserType_WithAIUser_ThrowsInvalidOperationException()
    {
        var aiUser = new User
        {
            DisplayName = "AI Assistant",
            Type = UserType.AI
        };

        var exception = Assert.Throws<InvalidOperationException>(
            () => JobApplication.ValidateApplicantUserType(aiUser));

        Assert.Contains("Only Human users can be applicants", exception.Message);
        Assert.Contains("AI Assistant", exception.Message);
        Assert.Contains(aiUser.Id.ToString(), exception.Message);
    }
}
