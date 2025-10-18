using System.Text;
using JobTracker.Controllers;
using JobTracker.Domain.Entities;
using JobTracker.DTOs;
using JobTracker.Persistence;
using JobTracker.Services;
using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Logging;
using Moq;
using Xunit;

namespace JobTracker.Tests.Controllers;

public class ResumesControllerTests : IDisposable
{
    private readonly JobTrackerDbContext _context;
    private readonly Mock<IStorageService> _mockStorageService;
    private readonly Mock<ILogger<ResumesController>> _mockLogger;
    private readonly ResumesController _controller;

    public ResumesControllerTests()
    {
        var options = new DbContextOptionsBuilder<JobTrackerDbContext>()
            .UseInMemoryDatabase(databaseName: Guid.NewGuid().ToString())
            .Options;

        _context = new JobTrackerDbContext(options);
        _mockStorageService = new Mock<IStorageService>();
        _mockLogger = new Mock<ILogger<ResumesController>>();
        _controller = new ResumesController(_context, _mockStorageService.Object, _mockLogger.Object);
    }

    public void Dispose()
    {
        _context.Database.EnsureDeleted();
        _context.Dispose();
    }

    [Fact]
    public async Task UploadResume_WithValidPdf_ShouldReturnCreated()
    {
        // Arrange
        var userId = Guid.NewGuid();
        var organizationId = Guid.NewGuid();

        // Create organization in context
        var organization = new Organization { Id = organizationId, Name = "Test Organization" };
        _context.Organizations.Add(organization);
        await _context.SaveChangesAsync();

        var fileContent = "PDF content"u8.ToArray();
        var fileName = "test.pdf";

        var fileMock = new Mock<IFormFile>();
        var ms = new MemoryStream(fileContent);
        fileMock.Setup(f => f.OpenReadStream()).Returns(ms);
        fileMock.Setup(f => f.FileName).Returns(fileName);
        fileMock.Setup(f => f.Length).Returns(fileContent.Length);
        fileMock.Setup(f => f.ContentType).Returns("application/pdf");

        _mockStorageService
            .Setup(s => s.UploadFileAsync(It.IsAny<Stream>(), It.IsAny<string>(), It.IsAny<string>(), It.IsAny<CancellationToken>()))
            .ReturnsAsync((Stream s, string key, string ct, CancellationToken c) => key);

        // Act
        var result = await _controller.UploadResume(userId, organizationId, false, fileMock.Object);

        // Assert
        var createdResult = Assert.IsType<CreatedAtActionResult>(result.Result);
        var resumeDto = Assert.IsType<ResumeDto>(createdResult.Value);
        Assert.Equal(userId, resumeDto.UserId);
        Assert.Equal(organizationId, resumeDto.OrganizationId);
        Assert.Equal(fileName, resumeDto.FileName);
        Assert.False(resumeDto.IsDefault);
        _mockStorageService.Verify(s => s.UploadFileAsync(
            It.IsAny<Stream>(),
            It.IsAny<string>(),
            "application/pdf",
            It.IsAny<CancellationToken>()), Times.Once);
    }

    [Fact]
    public async Task UploadResume_WithNullFile_ShouldReturnBadRequest()
    {
        // Arrange
        var userId = Guid.NewGuid();
        var organizationId = Guid.NewGuid();

        // Act
        var result = await _controller.UploadResume(userId, organizationId, false, null!);

        // Assert
        var badRequestResult = Assert.IsType<BadRequestObjectResult>(result.Result);
        Assert.Equal("No file provided", badRequestResult.Value);
    }

    [Fact]
    public async Task UploadResume_WithEmptyFile_ShouldReturnBadRequest()
    {
        // Arrange
        var userId = Guid.NewGuid();
        var organizationId = Guid.NewGuid();
        var fileMock = new Mock<IFormFile>();
        fileMock.Setup(f => f.Length).Returns(0);

        // Act
        var result = await _controller.UploadResume(userId, organizationId, false, fileMock.Object);

        // Assert
        var badRequestResult = Assert.IsType<BadRequestObjectResult>(result.Result);
        Assert.Equal("No file provided", badRequestResult.Value);
    }

    [Fact]
    public async Task UploadResume_WithNonPdfFile_ShouldReturnBadRequest()
    {
        // Arrange
        var userId = Guid.NewGuid();
        var organizationId = Guid.NewGuid();

        // Create organization in context
        var organization = new Organization { Id = organizationId, Name = "Test Organization" };
        _context.Organizations.Add(organization);
        await _context.SaveChangesAsync();

        var fileMock = new Mock<IFormFile>();
        fileMock.Setup(f => f.Length).Returns(1024);
        fileMock.Setup(f => f.ContentType).Returns("application/msword");

        // Act
        var result = await _controller.UploadResume(userId, organizationId, false, fileMock.Object);

        // Assert
        var badRequestResult = Assert.IsType<BadRequestObjectResult>(result.Result);
        Assert.Equal("Only PDF files are allowed", badRequestResult.Value);
    }

    [Fact]
    public async Task UploadResume_WithOversizedFile_ShouldReturnBadRequest()
    {
        // Arrange
        var userId = Guid.NewGuid();
        var organizationId = Guid.NewGuid();

        // Create organization in context
        var organization = new Organization { Id = organizationId, Name = "Test Organization" };
        _context.Organizations.Add(organization);
        await _context.SaveChangesAsync();

        var fileMock = new Mock<IFormFile>();
        fileMock.Setup(f => f.Length).Returns(11 * 1024 * 1024); // 11MB
        fileMock.Setup(f => f.ContentType).Returns("application/pdf");

        // Act
        var result = await _controller.UploadResume(userId, organizationId, false, fileMock.Object);

        // Assert
        var badRequestResult = Assert.IsType<BadRequestObjectResult>(result.Result);
        Assert.Equal("File size exceeds 10MB limit", badRequestResult.Value);
    }

    [Fact]
    public async Task UploadResume_WithSetAsDefault_ShouldUnsetOtherDefaults()
    {
        // Arrange
        var userId = Guid.NewGuid();
        var organizationId = Guid.NewGuid();

        // Create organization in context
        var organization = new Organization { Id = organizationId, Name = "Test Organization" };
        _context.Organizations.Add(organization);
        await _context.SaveChangesAsync();

        // Create existing default resume
        var existingResume = new Resume
        {
            UserId = userId,
            OrganizationId = organizationId,
            FileName = "old.pdf",
            StoragePath = "old/path.pdf",
            ContentType = "application/pdf",
            FileSizeBytes = 1024,
            Hash = "oldhash",
            IsDefault = true
        };
        _context.Resumes.Add(existingResume);
        await _context.SaveChangesAsync();

        var fileContent = "PDF content"u8.ToArray();
        var fileMock = new Mock<IFormFile>();
        var ms = new MemoryStream(fileContent);
        fileMock.Setup(f => f.OpenReadStream()).Returns(ms);
        fileMock.Setup(f => f.FileName).Returns("new.pdf");
        fileMock.Setup(f => f.Length).Returns(fileContent.Length);
        fileMock.Setup(f => f.ContentType).Returns("application/pdf");

        _mockStorageService
            .Setup(s => s.UploadFileAsync(It.IsAny<Stream>(), It.IsAny<string>(), It.IsAny<string>(), It.IsAny<CancellationToken>()))
            .ReturnsAsync((Stream s, string key, string ct, CancellationToken c) => key);

        // Act
        var result = await _controller.UploadResume(userId, organizationId, true, fileMock.Object);

        // Assert
        var createdResult = Assert.IsType<CreatedAtActionResult>(result.Result);
        var resumeDto = Assert.IsType<ResumeDto>(createdResult.Value);
        Assert.True(resumeDto.IsDefault);

        // Check old resume is no longer default
        var oldResume = await _context.Resumes.FindAsync(existingResume.Id);
        Assert.NotNull(oldResume);
        Assert.False(oldResume.IsDefault);
    }

    [Fact]
    public async Task GetUserResumes_WithExistingResumes_ShouldReturnOrderedList()
    {
        // Arrange
        var userId = Guid.NewGuid();
        var organizationId = Guid.NewGuid();

        var resume1 = new Resume
        {
            UserId = userId,
            OrganizationId = organizationId,
            FileName = "resume1.pdf",
            StoragePath = "path1.pdf",
            ContentType = "application/pdf",
            FileSizeBytes = 1024,
            Hash = "hash1",
            IsDefault = false,
            CreatedAt = DateTimeOffset.UtcNow.AddDays(-2)
        };

        var resume2 = new Resume
        {
            UserId = userId,
            OrganizationId = organizationId,
            FileName = "resume2.pdf",
            StoragePath = "path2.pdf",
            ContentType = "application/pdf",
            FileSizeBytes = 2048,
            Hash = "hash2",
            IsDefault = true,
            CreatedAt = DateTimeOffset.UtcNow.AddDays(-1)
        };

        _context.Resumes.AddRange(resume1, resume2);
        await _context.SaveChangesAsync();

        // Act
        var result = await _controller.GetUserResumes(userId, organizationId);

        // Assert
        var okResult = Assert.IsType<OkObjectResult>(result.Result);
        var resumes = Assert.IsAssignableFrom<IEnumerable<ResumeDto>>(okResult.Value);
        var resumeList = resumes.ToList();
        Assert.Equal(2, resumeList.Count);
        Assert.True(resumeList[0].IsDefault); // Default should be first
        Assert.False(resumeList[1].IsDefault);
    }

    [Fact]
    public async Task GetUserResumes_WithNoResumes_ShouldReturnEmptyList()
    {
        // Arrange
        var userId = Guid.NewGuid();
        var organizationId = Guid.NewGuid();

        // Act
        var result = await _controller.GetUserResumes(userId, organizationId);

        // Assert
        var okResult = Assert.IsType<OkObjectResult>(result.Result);
        var resumes = Assert.IsAssignableFrom<IEnumerable<ResumeDto>>(okResult.Value);
        Assert.Empty(resumes);
    }

    [Fact]
    public async Task GetUserResumes_ShouldNotReturnArchivedResumes()
    {
        // Arrange
        var userId = Guid.NewGuid();
        var organizationId = Guid.NewGuid();

        var activeResume = new Resume
        {
            UserId = userId,
            OrganizationId = organizationId,
            FileName = "active.pdf",
            StoragePath = "active.pdf",
            ContentType = "application/pdf",
            FileSizeBytes = 1024,
            Hash = "hash1"
        };

        var archivedResume = new Resume
        {
            UserId = userId,
            OrganizationId = organizationId,
            FileName = "archived.pdf",
            StoragePath = "archived.pdf",
            ContentType = "application/pdf",
            FileSizeBytes = 1024,
            Hash = "hash2",
            ArchivedAt = DateTimeOffset.UtcNow
        };

        _context.Resumes.AddRange(activeResume, archivedResume);
        await _context.SaveChangesAsync();

        // Act
        var result = await _controller.GetUserResumes(userId, organizationId);

        // Assert
        var okResult = Assert.IsType<OkObjectResult>(result.Result);
        var resumes = Assert.IsAssignableFrom<IEnumerable<ResumeDto>>(okResult.Value);
        Assert.Single(resumes);
        Assert.Equal(activeResume.Id, resumes.First().Id);
    }

    [Fact]
    public async Task GetResume_WithExistingId_ShouldReturnResume()
    {
        // Arrange
        var resume = new Resume
        {
            UserId = Guid.NewGuid(),
            OrganizationId = Guid.NewGuid(),
            FileName = "test.pdf",
            StoragePath = "path.pdf",
            ContentType = "application/pdf",
            FileSizeBytes = 1024,
            Hash = "hash"
        };
        _context.Resumes.Add(resume);
        await _context.SaveChangesAsync();

        // Act
        var result = await _controller.GetResume(resume.Id);

        // Assert
        var okResult = Assert.IsType<OkObjectResult>(result.Result);
        var resumeDto = Assert.IsType<ResumeDto>(okResult.Value);
        Assert.Equal(resume.Id, resumeDto.Id);
        Assert.Equal(resume.FileName, resumeDto.FileName);
    }

    [Fact]
    public async Task GetResume_WithNonExistingId_ShouldReturnNotFound()
    {
        // Arrange
        var nonExistingId = Guid.NewGuid();

        // Act
        var result = await _controller.GetResume(nonExistingId);

        // Assert
        Assert.IsType<NotFoundResult>(result.Result);
    }

    [Fact]
    public async Task DownloadResume_WithExistingId_ShouldReturnFile()
    {
        // Arrange
        var resume = new Resume
        {
            UserId = Guid.NewGuid(),
            OrganizationId = Guid.NewGuid(),
            FileName = "test.pdf",
            StoragePath = "path.pdf",
            ContentType = "application/pdf",
            FileSizeBytes = 1024,
            Hash = "hash"
        };
        _context.Resumes.Add(resume);
        await _context.SaveChangesAsync();

        var fileContent = "PDF content"u8.ToArray();
        var fileStream = new MemoryStream(fileContent);
        _mockStorageService
            .Setup(s => s.DownloadFileAsync(resume.StoragePath, It.IsAny<CancellationToken>()))
            .ReturnsAsync((fileStream, "application/pdf"));

        // Act
        var result = await _controller.DownloadResume(resume.Id);

        // Assert
        var fileResult = Assert.IsType<FileStreamResult>(result);
        Assert.Equal("application/pdf", fileResult.ContentType);
        Assert.Equal(resume.FileName, fileResult.FileDownloadName);
    }

    [Fact]
    public async Task DownloadResume_WithNonExistingId_ShouldReturnNotFound()
    {
        // Arrange
        var nonExistingId = Guid.NewGuid();

        // Act
        var result = await _controller.DownloadResume(nonExistingId);

        // Assert
        Assert.IsType<NotFoundResult>(result);
    }

    [Fact]
    public async Task DeleteResume_WithExistingId_ShouldArchiveAndDeleteFromStorage()
    {
        // Arrange
        var resume = new Resume
        {
            UserId = Guid.NewGuid(),
            OrganizationId = Guid.NewGuid(),
            FileName = "test.pdf",
            StoragePath = "path.pdf",
            ContentType = "application/pdf",
            FileSizeBytes = 1024,
            Hash = "hash"
        };
        _context.Resumes.Add(resume);
        await _context.SaveChangesAsync();

        _mockStorageService
            .Setup(s => s.DeleteFileAsync(resume.StoragePath, It.IsAny<CancellationToken>()))
            .Returns(Task.CompletedTask);

        // Act
        var result = await _controller.DeleteResume(resume.Id);

        // Assert
        Assert.IsType<NoContentResult>(result);
        var deletedResume = await _context.Resumes.FindAsync(resume.Id);
        Assert.NotNull(deletedResume);
        Assert.NotNull(deletedResume.ArchivedAt);
        _mockStorageService.Verify(s => s.DeleteFileAsync(resume.StoragePath, It.IsAny<CancellationToken>()), Times.Once);
    }

    [Fact]
    public async Task DeleteResume_WithNonExistingId_ShouldReturnNotFound()
    {
        // Arrange
        var nonExistingId = Guid.NewGuid();

        // Act
        var result = await _controller.DeleteResume(nonExistingId);

        // Assert
        Assert.IsType<NotFoundResult>(result);
    }

    [Fact]
    public async Task SetAsDefault_WithExistingId_ShouldUpdateDefaultFlag()
    {
        // Arrange
        var userId = Guid.NewGuid();
        var organizationId = Guid.NewGuid();

        var resume1 = new Resume
        {
            UserId = userId,
            OrganizationId = organizationId,
            FileName = "resume1.pdf",
            StoragePath = "path1.pdf",
            ContentType = "application/pdf",
            FileSizeBytes = 1024,
            Hash = "hash1",
            IsDefault = true
        };

        var resume2 = new Resume
        {
            UserId = userId,
            OrganizationId = organizationId,
            FileName = "resume2.pdf",
            StoragePath = "path2.pdf",
            ContentType = "application/pdf",
            FileSizeBytes = 2048,
            Hash = "hash2",
            IsDefault = false
        };

        _context.Resumes.AddRange(resume1, resume2);
        await _context.SaveChangesAsync();

        // Act
        var result = await _controller.SetAsDefault(resume2.Id);

        // Assert
        var okResult = Assert.IsType<OkObjectResult>(result.Result);
        var resumeDto = Assert.IsType<ResumeDto>(okResult.Value);
        Assert.True(resumeDto.IsDefault);

        // Check old default is unset
        var oldDefault = await _context.Resumes.FindAsync(resume1.Id);
        Assert.NotNull(oldDefault);
        Assert.False(oldDefault.IsDefault);
    }

    [Fact]
    public async Task SetAsDefault_WithNonExistingId_ShouldReturnNotFound()
    {
        // Arrange
        var nonExistingId = Guid.NewGuid();

        // Act
        var result = await _controller.SetAsDefault(nonExistingId);

        // Assert
        Assert.IsType<NotFoundResult>(result.Result);
    }
}
