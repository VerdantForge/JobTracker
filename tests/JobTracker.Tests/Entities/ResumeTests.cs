using JobTracker.Domain.Entities;
using Xunit;

namespace JobTracker.Tests.Entities;

public class ResumeTests
{
    [Fact]
    public void Resume_Creation_ShouldSetDefaultValues()
    {
        // Arrange & Act
        var userId = Guid.NewGuid();
        var organizationId = Guid.NewGuid();
        var resume = new Resume
        {
            UserId = userId,
            OrganizationId = organizationId,
            FileName = "test.pdf",
            StoragePath = "path/to/test.pdf",
            ContentType = "application/pdf",
            FileSizeBytes = 1024,
            Hash = "abcdef123456"
        };

        // Assert
        Assert.NotEqual(Guid.Empty, resume.Id);
        Assert.Equal(userId, resume.UserId);
        Assert.Equal(organizationId, resume.OrganizationId);
        Assert.Equal("test.pdf", resume.FileName);
        Assert.Equal("path/to/test.pdf", resume.StoragePath);
        Assert.Equal("application/pdf", resume.ContentType);
        Assert.Equal(1024, resume.FileSizeBytes);
        Assert.Equal("abcdef123456", resume.Hash);
        Assert.False(resume.IsDefault);
        Assert.NotEqual(DateTimeOffset.MinValue, resume.CreatedAt);
        Assert.NotEqual(DateTimeOffset.MinValue, resume.UpdatedAt);
        Assert.Null(resume.ArchivedAt);
    }

    [Fact]
    public void Resume_SetAsDefault_ShouldUpdateFlag()
    {
        // Arrange
        var resume = new Resume
        {
            UserId = Guid.NewGuid(),
            OrganizationId = Guid.NewGuid(),
            FileName = "test.pdf",
            StoragePath = "path/to/test.pdf",
            ContentType = "application/pdf",
            FileSizeBytes = 1024,
            Hash = "abcdef123456",
            IsDefault = false
        };

        // Act
        resume.IsDefault = true;

        // Assert
        Assert.True(resume.IsDefault);
    }

    [Fact]
    public void Resume_Touch_ShouldUpdateTimestamp()
    {
        // Arrange
        var resume = new Resume
        {
            UserId = Guid.NewGuid(),
            OrganizationId = Guid.NewGuid(),
            FileName = "test.pdf",
            StoragePath = "path/to/test.pdf",
            ContentType = "application/pdf",
            FileSizeBytes = 1024,
            Hash = "abcdef123456"
        };
        var originalUpdatedAt = resume.UpdatedAt;

        // Act
        Thread.Sleep(10); // Ensure time passes
        resume.Touch();

        // Assert
        Assert.True(resume.UpdatedAt > originalUpdatedAt);
    }

    [Fact]
    public void Resume_Archive_ShouldSetArchivedAt()
    {
        // Arrange
        var resume = new Resume
        {
            UserId = Guid.NewGuid(),
            OrganizationId = Guid.NewGuid(),
            FileName = "test.pdf",
            StoragePath = "path/to/test.pdf",
            ContentType = "application/pdf",
            FileSizeBytes = 1024,
            Hash = "abcdef123456"
        };

        // Act
        resume.Archive();

        // Assert
        Assert.NotNull(resume.ArchivedAt);
        Assert.True(resume.ArchivedAt <= DateTimeOffset.UtcNow);
    }

    [Fact]
    public void Resume_Archive_WhenAlreadyArchived_ShouldNotChangeTimestamp()
    {
        // Arrange
        var resume = new Resume
        {
            UserId = Guid.NewGuid(),
            OrganizationId = Guid.NewGuid(),
            FileName = "test.pdf",
            StoragePath = "path/to/test.pdf",
            ContentType = "application/pdf",
            FileSizeBytes = 1024,
            Hash = "abcdef123456"
        };
        resume.Archive();
        var firstArchivedAt = resume.ArchivedAt;

        // Act
        Thread.Sleep(10);
        resume.Archive();

        // Assert
        Assert.Equal(firstArchivedAt, resume.ArchivedAt);
    }

    [Fact]
    public void Resume_WithLargeFile_ShouldStoreCorrectSize()
    {
        // Arrange & Act
        var resume = new Resume
        {
            UserId = Guid.NewGuid(),
            OrganizationId = Guid.NewGuid(),
            FileName = "large.pdf",
            StoragePath = "path/to/large.pdf",
            ContentType = "application/pdf",
            FileSizeBytes = 10_000_000, // 10MB
            Hash = "abcdef123456"
        };

        // Assert
        Assert.Equal(10_000_000, resume.FileSizeBytes);
    }

    [Fact]
    public void Resume_WithComplexStoragePath_ShouldStoreCorrectly()
    {
        // Arrange
        var orgId = Guid.NewGuid();
        var userId = Guid.NewGuid();
        var fileId = Guid.NewGuid();
        var expectedPath = $"{orgId}/{userId}/resumes/{fileId}.pdf";

        // Act
        var resume = new Resume
        {
            UserId = userId,
            OrganizationId = orgId,
            FileName = "resume.pdf",
            StoragePath = expectedPath,
            ContentType = "application/pdf",
            FileSizeBytes = 1024,
            Hash = "abcdef123456"
        };

        // Assert
        Assert.Equal(expectedPath, resume.StoragePath);
        Assert.Contains(orgId.ToString(), resume.StoragePath);
        Assert.Contains(userId.ToString(), resume.StoragePath);
        Assert.Contains(fileId.ToString(), resume.StoragePath);
    }

    [Fact]
    public void Resume_Hash_ShouldStoreSHA256Format()
    {
        // Arrange & Act
        var sha256Hash = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855";
        var resume = new Resume
        {
            UserId = Guid.NewGuid(),
            OrganizationId = Guid.NewGuid(),
            FileName = "test.pdf",
            StoragePath = "path/to/test.pdf",
            ContentType = "application/pdf",
            FileSizeBytes = 1024,
            Hash = sha256Hash
        };

        // Assert
        Assert.Equal(64, resume.Hash.Length); // SHA256 is 64 hex characters
        Assert.Equal(sha256Hash, resume.Hash);
    }
}
