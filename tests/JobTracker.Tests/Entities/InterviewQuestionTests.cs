using JobTracker.Domain.Entities;
using Xunit;

namespace JobTracker.Tests.Entities;

public class InterviewQuestionTests
{
    [Fact]
    public void InterviewQuestion_Creation_SetsDefaultValues()
    {
        // Arrange & Act
        var question = new InterviewQuestion
        {
            InterviewContextId = Guid.NewGuid(),
            Question = "Tell me about yourself",
            Answer = "I am a software engineer..."
        };

        // Assert
        Assert.NotEqual(Guid.Empty, question.Id);
        Assert.Equal(GeneratedBy.Human, question.GeneratedBy);
        Assert.Null(question.ConfidenceScore);
        Assert.Null(question.Notes);
    }

    [Fact]
    public void UpdateAnswer_UpdatesAnswerAndMetadata()
    {
        // Arrange
        var question = new InterviewQuestion
        {
            InterviewContextId = Guid.NewGuid(),
            Question = "Tell me about yourself",
            Answer = "Old answer"
        };
        var originalUpdatedAt = question.UpdatedAt;
        Thread.Sleep(10); // Ensure timestamp difference

        // Act
        question.UpdateAnswer("New answer", GeneratedBy.AI, 0.95m);

        // Assert
        Assert.Equal("New answer", question.Answer);
        Assert.Equal(GeneratedBy.AI, question.GeneratedBy);
        Assert.Equal(0.95m, question.ConfidenceScore);
        Assert.True(question.UpdatedAt > originalUpdatedAt);
    }

    [Fact]
    public void UpdateQuestion_UpdatesQuestionText()
    {
        // Arrange
        var question = new InterviewQuestion
        {
            InterviewContextId = Guid.NewGuid(),
            Question = "Old question",
            Answer = "Answer"
        };
        var originalUpdatedAt = question.UpdatedAt;
        Thread.Sleep(10); // Ensure timestamp difference

        // Act
        question.UpdateQuestion("New question");

        // Assert
        Assert.Equal("New question", question.Question);
        Assert.True(question.UpdatedAt > originalUpdatedAt);
    }

    [Fact]
    public void UpdateNotes_UpdatesNotesField()
    {
        // Arrange
        var question = new InterviewQuestion
        {
            InterviewContextId = Guid.NewGuid(),
            Question = "Question",
            Answer = "Answer"
        };
        var originalUpdatedAt = question.UpdatedAt;
        Thread.Sleep(10); // Ensure timestamp difference

        // Act
        question.UpdateNotes("Some notes");

        // Assert
        Assert.Equal("Some notes", question.Notes);
        Assert.True(question.UpdatedAt > originalUpdatedAt);
    }

    [Theory]
    [InlineData(GeneratedBy.Human, false)]
    [InlineData(GeneratedBy.AI, true)]
    public void IsAIGenerated_ReturnsCorrectValue(GeneratedBy generatedBy, bool expected)
    {
        // Arrange
        var question = new InterviewQuestion
        {
            InterviewContextId = Guid.NewGuid(),
            Question = "Question",
            Answer = "Answer",
            GeneratedBy = generatedBy
        };

        // Act
        var result = question.IsAIGenerated();

        // Assert
        Assert.Equal(expected, result);
    }

    [Theory]
    [InlineData("0.9", true)]
    [InlineData("0.8", true)]
    [InlineData("0.79", false)]
    [InlineData(null, false)]
    public void HasHighConfidence_ReturnsCorrectValue(string? confidenceScoreStr, bool expected)
    {
        // Arrange
        decimal? confidenceScore = confidenceScoreStr != null ? decimal.Parse(confidenceScoreStr) : null;
        var question = new InterviewQuestion
        {
            InterviewContextId = Guid.NewGuid(),
            Question = "Question",
            Answer = "Answer",
            ConfidenceScore = confidenceScore
        };

        // Act
        var result = question.HasHighConfidence();

        // Assert
        Assert.Equal(expected, result);
    }

    [Fact]
    public void Archive_SetsArchivedAt()
    {
        // Arrange
        var question = new InterviewQuestion
        {
            InterviewContextId = Guid.NewGuid(),
            Question = "Question",
            Answer = "Answer"
        };

        // Act
        question.Archive();

        // Assert
        Assert.NotNull(question.ArchivedAt);
    }

    [Fact]
    public void Touch_UpdatesTimestamp()
    {
        // Arrange
        var question = new InterviewQuestion
        {
            InterviewContextId = Guid.NewGuid(),
            Question = "Question",
            Answer = "Answer"
        };
        var originalUpdatedAt = question.UpdatedAt;
        Thread.Sleep(10); // Ensure timestamp difference

        // Act
        question.Touch();

        // Assert
        Assert.True(question.UpdatedAt > originalUpdatedAt);
    }
}
