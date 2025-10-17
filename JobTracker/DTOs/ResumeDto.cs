namespace JobTracker.DTOs;

/// <summary>
/// Data transfer object for Resume entity.
/// </summary>
public class ResumeDto
{
    public Guid Id { get; set; }
    public Guid UserId { get; set; }
    public Guid OrganizationId { get; set; }
    public string FileName { get; set; } = string.Empty;
    public string ContentType { get; set; } = string.Empty;
    public long FileSizeBytes { get; set; }
    public bool IsDefault { get; set; }
    public DateTimeOffset CreatedAt { get; set; }
    public DateTimeOffset UpdatedAt { get; set; }
}

/// <summary>
/// Request DTO for uploading a resume.
/// Used with multipart/form-data requests.
/// </summary>
public class UploadResumeRequest
{
    public required Guid UserId { get; set; }
    public required Guid OrganizationId { get; set; }
    public bool SetAsDefault { get; set; } = false;
}
