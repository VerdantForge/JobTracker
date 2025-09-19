using Xunit;
using JobTracker.Domain.Entities;

namespace JobTracker.Tests.Entities;

public class JobApplicationTests
{
    [Fact]
    public void Constructor_SetsDefaults()
    {
        var jobApplication = new JobApplication();

        Assert.NotEqual(Guid.Empty, jobApplication.Id);
        Assert.Equal(Guid.Empty, jobApplication.UserId);
        Assert.Equal(Guid.Empty, jobApplication.JobPostingId);
        Assert.Equal(ApplicationStatus.Applied, jobApplication.Status);
        Assert.True(jobApplication.AppliedAt <= DateTimeOffset.UtcNow);
        Assert.Null(jobApplication.StatusUpdatedAt);
        Assert.Null(jobApplication.Notes);
        Assert.Null(jobApplication.CoverLetter);
        Assert.Null(jobApplication.Resume);
        Assert.Null(jobApplication.ApplicationSource);
        Assert.Null(jobApplication.ExpectedSalaryMin);
        Assert.Null(jobApplication.ExpectedSalaryMax);
        Assert.Null(jobApplication.SalaryCurrency);
        Assert.Null(jobApplication.LastFollowUpAt);
        Assert.Null(jobApplication.NextFollowUpAt);
        Assert.Null(jobApplication.InterviewDate);
        Assert.Null(jobApplication.InterviewNotes);
        Assert.Null(jobApplication.InterviewType);
        Assert.True(jobApplication.CreatedAt <= DateTimeOffset.UtcNow);
        Assert.True(jobApplication.UpdatedAt <= DateTimeOffset.UtcNow);
        Assert.Null(jobApplication.ArchivedAt);
    }

    [Fact]
    public void Properties_CanBeSet()
    {
        var userId = Guid.NewGuid();
        var jobPostingId = Guid.NewGuid();
        var appliedAt = DateTimeOffset.UtcNow.AddDays(-1);
        var interviewDate = DateTimeOffset.UtcNow.AddDays(7);

        var jobApplication = new JobApplication
        {
            UserId = userId,
            JobPostingId = jobPostingId,
            Status = ApplicationStatus.InReview,
            AppliedAt = appliedAt,
            Notes = "Initial notes",
            CoverLetter = "Cover letter content",
            Resume = "Resume content",
            ApplicationSource = "LinkedIn",
            ExpectedSalaryMin = 50000,
            ExpectedSalaryMax = 70000,
            SalaryCurrency = "USD",
            InterviewDate = interviewDate,
            InterviewNotes = "Interview notes",
            InterviewType = "Video"
        };

        Assert.Equal(userId, jobApplication.UserId);
        Assert.Equal(jobPostingId, jobApplication.JobPostingId);
        Assert.Equal(ApplicationStatus.InReview, jobApplication.Status);
        Assert.Equal(appliedAt, jobApplication.AppliedAt);
        Assert.Equal("Initial notes", jobApplication.Notes);
        Assert.Equal("Cover letter content", jobApplication.CoverLetter);
        Assert.Equal("Resume content", jobApplication.Resume);
        Assert.Equal("LinkedIn", jobApplication.ApplicationSource);
        Assert.Equal(50000, jobApplication.ExpectedSalaryMin);
        Assert.Equal(70000, jobApplication.ExpectedSalaryMax);
        Assert.Equal("USD", jobApplication.SalaryCurrency);
        Assert.Equal(interviewDate, jobApplication.InterviewDate);
        Assert.Equal("Interview notes", jobApplication.InterviewNotes);
        Assert.Equal("Video", jobApplication.InterviewType);
    }

    [Theory]
    [InlineData(ApplicationStatus.Applied)]
    [InlineData(ApplicationStatus.InReview)]
    [InlineData(ApplicationStatus.PhoneScreening)]
    [InlineData(ApplicationStatus.TechnicalInterview)]
    [InlineData(ApplicationStatus.OnSiteInterview)]
    [InlineData(ApplicationStatus.FinalInterview)]
    [InlineData(ApplicationStatus.Offered)]
    [InlineData(ApplicationStatus.Accepted)]
    [InlineData(ApplicationStatus.Rejected)]
    [InlineData(ApplicationStatus.Withdrawn)]
    public void UpdateStatus_SetsStatusAndTimestamp(ApplicationStatus newStatus)
    {
        var jobApplication = new JobApplication();
        var originalUpdatedAt = jobApplication.UpdatedAt;

        Thread.Sleep(5); // Ensure clock tick
        jobApplication.UpdateStatus(newStatus);

        Assert.Equal(newStatus, jobApplication.Status);
        Assert.NotNull(jobApplication.StatusUpdatedAt);
        Assert.True(jobApplication.StatusUpdatedAt <= DateTimeOffset.UtcNow);
        Assert.True(jobApplication.UpdatedAt > originalUpdatedAt);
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
}
