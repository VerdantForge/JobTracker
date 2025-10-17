namespace JobTracker.Domain.Entities;

/// <summary>
/// Represents a resume/CV document uploaded by a user.
/// Files are stored in MinIO S3 storage with metadata tracked in the database.
/// </summary>
public class Resume : BaseEntity
{
    /// <summary>
    /// The user who owns this resume.
    /// </summary>
    public required Guid UserId { get; set; }

    /// <summary>
    /// The organization this resume belongs to (multi-tenant isolation).
    /// </summary>
    public required Guid OrganizationId { get; set; }

    /// <summary>
    /// Original filename as uploaded by the user.
    /// </summary>
    public required string FileName { get; set; }

    /// <summary>
    /// S3 storage path/key for the file.
    /// Format: {organization_id}/{user_id}/resumes/{uuid}.pdf
    /// </summary>
    public required string StoragePath { get; set; }

    /// <summary>
    /// MIME content type of the file (e.g., application/pdf).
    /// </summary>
    public required string ContentType { get; set; }

    /// <summary>
    /// File size in bytes.
    /// </summary>
    public required long FileSizeBytes { get; set; }

    /// <summary>
    /// SHA256 hash of the file content for integrity verification.
    /// </summary>
    public required string Hash { get; set; }

    /// <summary>
    /// Whether this is the user's default/primary resume.
    /// </summary>
    public bool IsDefault { get; set; } = false;

    /// <summary>
    /// Navigation property to the User entity.
    /// </summary>
    public User? User { get; set; }

    /// <summary>
    /// Navigation property to the Organization entity.
    /// </summary>
    public Organization? Organization { get; set; }
}
