using System.Security.Cryptography;
using JobTracker.Domain.Entities;
using JobTracker.DTOs;
using JobTracker.Mappings;
using JobTracker.Persistence;
using JobTracker.Services;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace JobTracker.Controllers;

[ApiController]
[Route("api/[controller]")]
public class ResumesController : ControllerBase
{
    private readonly JobTrackerDbContext _context;
    private readonly IStorageService _storageService;
    private readonly ILogger<ResumesController> _logger;

    public ResumesController(
        JobTrackerDbContext context,
        IStorageService storageService,
        ILogger<ResumesController> logger)
    {
        _context = context;
        _storageService = storageService;
        _logger = logger;
    }

    /// <summary>
    /// Upload a resume file for a user.
    /// </summary>
    /// <param name="userId">The user ID</param>
    /// <param name="organizationId">The organization ID</param>
    /// <param name="setAsDefault">Whether to set this as the default resume</param>
    /// <param name="file">The resume file (PDF)</param>
    /// <returns>The created resume metadata</returns>
    [HttpPost("upload")]
    [Consumes("multipart/form-data")]
    [ProducesResponseType(typeof(ResumeDto), StatusCodes.Status201Created)]
    [ProducesResponseType(StatusCodes.Status400BadRequest)]
    public async Task<ActionResult<ResumeDto>> UploadResume(
        [FromForm] Guid userId,
        [FromForm] Guid organizationId,
        [FromForm] bool setAsDefault,
        IFormFile file)
    {
        if (file == null || file.Length == 0)
        {
            return BadRequest("No file provided");
        }

        // Validate that Organization exists
        var organizationExists = await _context.Organizations
            .AnyAsync(o => o.Id == organizationId && o.ArchivedAt == null);
        if (!organizationExists)
        {
            return BadRequest("Organization not found or archived.");
        }

        // Validate file type
        var allowedContentTypes = new[] { "application/pdf" };
        if (!allowedContentTypes.Contains(file.ContentType.ToLower()))
        {
            return BadRequest("Only PDF files are allowed");
        }

        // Validate file size (10MB max)
        const long maxFileSize = 10 * 1024 * 1024;
        if (file.Length > maxFileSize)
        {
            return BadRequest("File size exceeds 10MB limit");
        }

        try
        {
            // Generate unique storage path: {organization_id}/{user_id}/resumes/{uuid}.pdf
            var fileId = Guid.NewGuid();
            var storagePath = $"{organizationId}/{userId}/resumes/{fileId}.pdf";

            // Calculate SHA256 hash
            string hash;
            using (var stream = file.OpenReadStream())
            {
                using var sha256 = SHA256.Create();
                var hashBytes = await sha256.ComputeHashAsync(stream);
                hash = BitConverter.ToString(hashBytes).Replace("-", "").ToLower();
            }

            // Upload to S3
            using (var stream = file.OpenReadStream())
            {
                await _storageService.UploadFileAsync(stream, storagePath, file.ContentType);
            }

            // If setting as default, unset other default resumes for this user
            if (setAsDefault)
            {
                var existingDefaults = await _context.Resumes
                    .Where(r => r.UserId == userId
                        && r.OrganizationId == organizationId
                        && r.IsDefault
                        && r.ArchivedAt == null)
                    .ToListAsync();

                foreach (var existingDefault in existingDefaults)
                {
                    existingDefault.IsDefault = false;
                    existingDefault.Touch();
                }
            }

            // Create resume metadata
            var resume = new Resume
            {
                UserId = userId,
                OrganizationId = organizationId,
                FileName = file.FileName,
                StoragePath = storagePath,
                ContentType = file.ContentType,
                FileSizeBytes = file.Length,
                Hash = hash,
                IsDefault = setAsDefault
            };

            _context.Resumes.Add(resume);
            await _context.SaveChangesAsync();

            _logger.LogInformation(
                "Resume uploaded successfully. ID: {ResumeId}, User: {UserId}, Organization: {OrganizationId}",
                resume.Id, userId, organizationId);

            return CreatedAtAction(
                nameof(GetResume),
                new { id = resume.Id },
                resume.ToDto());
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error uploading resume for user {UserId}", userId);
            return StatusCode(500, "An error occurred while uploading the resume");
        }
    }

    /// <summary>
    /// Get all resumes for a specific user.
    /// </summary>
    /// <param name="userId">The user ID</param>
    /// <param name="organizationId">The organization ID</param>
    /// <returns>List of resumes</returns>
    [HttpGet("user/{userId}")]
    [ProducesResponseType(typeof(IEnumerable<ResumeDto>), StatusCodes.Status200OK)]
    public async Task<ActionResult<IEnumerable<ResumeDto>>> GetUserResumes(
        Guid userId,
        [FromQuery] Guid organizationId)
    {
        var resumes = await _context.Resumes
            .Where(r => r.UserId == userId
                && r.OrganizationId == organizationId
                && r.ArchivedAt == null)
            .OrderByDescending(r => r.IsDefault)
            .ThenByDescending(r => r.CreatedAt)
            .ToListAsync();

        return Ok(resumes.Select(r => r.ToDto()));
    }

    /// <summary>
    /// Get a specific resume by ID.
    /// </summary>
    /// <param name="id">The resume ID</param>
    /// <returns>Resume metadata</returns>
    [HttpGet("{id}")]
    [ProducesResponseType(typeof(ResumeDto), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status404NotFound)]
    public async Task<ActionResult<ResumeDto>> GetResume(Guid id)
    {
        var resume = await _context.Resumes
            .Where(r => r.Id == id && r.ArchivedAt == null)
            .FirstOrDefaultAsync();

        if (resume == null)
        {
            return NotFound();
        }

        return Ok(resume.ToDto());
    }

    /// <summary>
    /// Download a resume file.
    /// </summary>
    /// <param name="id">The resume ID</param>
    /// <returns>The resume file</returns>
    [HttpGet("{id}/download")]
    [ProducesResponseType(typeof(FileStreamResult), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status404NotFound)]
    public async Task<IActionResult> DownloadResume(Guid id)
    {
        var resume = await _context.Resumes
            .Where(r => r.Id == id && r.ArchivedAt == null)
            .FirstOrDefaultAsync();

        if (resume == null)
        {
            return NotFound();
        }

        try
        {
            var (stream, contentType) = await _storageService.DownloadFileAsync(resume.StoragePath);

            return File(stream, contentType, resume.FileName);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error downloading resume {ResumeId}", id);
            return StatusCode(500, "An error occurred while downloading the resume");
        }
    }

    /// <summary>
    /// Delete a resume.
    /// </summary>
    /// <param name="id">The resume ID</param>
    /// <returns>No content</returns>
    [HttpDelete("{id}")]
    [ProducesResponseType(StatusCodes.Status204NoContent)]
    [ProducesResponseType(StatusCodes.Status404NotFound)]
    public async Task<IActionResult> DeleteResume(Guid id)
    {
        var resume = await _context.Resumes
            .Where(r => r.Id == id && r.ArchivedAt == null)
            .FirstOrDefaultAsync();

        if (resume == null)
        {
            return NotFound();
        }

        try
        {
            // If deleting the default resume, promote another one to default
            if (resume.IsDefault)
            {
                var nextDefaultResume = await _context.Resumes
                    .Where(r => r.UserId == resume.UserId
                        && r.OrganizationId == resume.OrganizationId
                        && r.Id != id
                        && r.ArchivedAt == null)
                    .OrderByDescending(r => r.CreatedAt)
                    .FirstOrDefaultAsync();

                if (nextDefaultResume != null)
                {
                    nextDefaultResume.IsDefault = true;
                    nextDefaultResume.Touch();
                }
            }

            // Soft delete in database
            resume.Archive();
            await _context.SaveChangesAsync();

            // Delete from S3 storage
            await _storageService.DeleteFileAsync(resume.StoragePath);

            _logger.LogInformation("Resume deleted successfully. ID: {ResumeId}", id);

            return NoContent();
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error deleting resume {ResumeId}", id);
            return StatusCode(500, "An error occurred while deleting the resume");
        }
    }

    /// <summary>
    /// Set a resume as the default for a user.
    /// </summary>
    /// <param name="id">The resume ID</param>
    /// <returns>Updated resume metadata</returns>
    [HttpPatch("{id}/set-default")]
    [ProducesResponseType(typeof(ResumeDto), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status404NotFound)]
    public async Task<ActionResult<ResumeDto>> SetAsDefault(Guid id)
    {
        var resume = await _context.Resumes
            .Where(r => r.Id == id && r.ArchivedAt == null)
            .FirstOrDefaultAsync();

        if (resume == null)
        {
            return NotFound();
        }

        // Unset other default resumes for this user
        var existingDefaults = await _context.Resumes
            .Where(r => r.UserId == resume.UserId
                && r.OrganizationId == resume.OrganizationId
                && r.IsDefault
                && r.Id != id
                && r.ArchivedAt == null)
            .ToListAsync();

        foreach (var existingDefault in existingDefaults)
        {
            existingDefault.IsDefault = false;
            existingDefault.Touch();
        }

        resume.IsDefault = true;
        resume.Touch();

        await _context.SaveChangesAsync();

        return Ok(resume.ToDto());
    }
}
