using JobTracker.Domain.Entities;
using Xunit;

namespace JobTracker.Tests.Entities;

public class InterviewContextTests
{
    [Fact]
    public void InterviewContext_Creation_SetsDefaultValues()
    {
        // Arrange & Act
        var context = new InterviewContext
        {
            OrganizationId = Guid.NewGuid()
        };

        // Assert
        Assert.NotEqual(Guid.Empty, context.Id);
        Assert.Equal(InterviewType.Simulated, context.InterviewType);
        Assert.Empty(context.Questions);
        Assert.Null(context.JobPostingId);
        Assert.Null(context.CompanyId);
        Assert.Null(context.JobApplicationId);
    }

    [Fact]
    public void UpdateNotes_UpdatesNotesAndTimestamp()
    {
        // Arrange
        var context = new InterviewContext { OrganizationId = Guid.NewGuid() };
        var originalUpdatedAt = context.UpdatedAt;
        Thread.Sleep(10); // Ensure timestamp difference

        // Act
        context.UpdateNotes("New notes");

        // Assert
        Assert.Equal("New notes", context.Notes);
        Assert.True(context.UpdatedAt > originalUpdatedAt);
    }

    [Fact]
    public void AddQuestion_AddsQuestionToContext()
    {
        // Arrange
        var context = new InterviewContext { OrganizationId = Guid.NewGuid() };
        var question = new InterviewQuestion
        {
            InterviewContextId = context.Id,
            Question = "Tell me about yourself",
            Answer = "I am a software engineer..."
        };

        // Act
        context.AddQuestion(question);

        // Assert
        Assert.Single(context.Questions);
        Assert.Contains(question, context.Questions);
    }

    [Fact]
    public void AddQuestion_DoesNotAddDuplicateQuestion()
    {
        // Arrange
        var context = new InterviewContext { OrganizationId = Guid.NewGuid() };
        var question1 = new InterviewQuestion
        {
            InterviewContextId = context.Id,
            Question = "Tell me about yourself",
            Answer = "I am a software engineer..."
        };
        var question2 = new InterviewQuestion
        {
            InterviewContextId = context.Id,
            Question = "Tell me about yourself",
            Answer = "Different answer"
        };

        // Act
        context.AddQuestion(question1);
        context.AddQuestion(question2);

        // Assert
        Assert.Single(context.Questions);
    }

    [Fact]
    public void RemoveQuestion_ArchivesQuestion()
    {
        // Arrange
        var context = new InterviewContext { OrganizationId = Guid.NewGuid() };
        var question = new InterviewQuestion
        {
            InterviewContextId = context.Id,
            Question = "Tell me about yourself",
            Answer = "I am a software engineer..."
        };
        context.AddQuestion(question);

        // Act
        context.RemoveQuestion(question);

        // Assert
        Assert.NotNull(question.ArchivedAt);
    }

    [Theory]
    [InlineData(InterviewType.Simulated)]
    [InlineData(InterviewType.Real)]
    public void InterviewType_CanBeSet(InterviewType interviewType)
    {
        // Arrange & Act
        var context = new InterviewContext
        {
            OrganizationId = Guid.NewGuid(),
            InterviewType = interviewType
        };

        // Assert
        Assert.Equal(interviewType, context.InterviewType);
    }

    [Fact]
    public void Archive_SetsArchivedAt()
    {
        // Arrange
        var context = new InterviewContext { OrganizationId = Guid.NewGuid() };

        // Act
        context.Archive();

        // Assert
        Assert.NotNull(context.ArchivedAt);
    }
}
