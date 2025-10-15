using System;

namespace JobTracker.Domain.Entities;

/// <summary>
/// Junction entity representing many-to-many membership between Users and Organizations.
/// Supports role-based access within an organization.
/// </summary>
public class UserOrganization
{
    /// <summary>
    /// Foreign key to the User.
    /// </summary>
    public required Guid UserId { get; set; }

    /// <summary>
    /// Navigation property to the User.
    /// </summary>
    public User User { get; set; } = null!;

    /// <summary>
    /// Foreign key to the Organization.
    /// </summary>
    public required Guid OrganizationId { get; set; }

    /// <summary>
    /// Navigation property to the Organization.
    /// </summary>
    public Organization Organization { get; set; } = null!;

    /// <summary>
    /// The role of the user within this organization.
    /// </summary>
    public required OrganizationRole Role { get; set; }

    /// <summary>
    /// When the user joined this organization.
    /// </summary>
    public DateTime JoinedAt { get; set; } = DateTime.UtcNow;

    /// <summary>
    /// When the membership was archived (soft deletion).
    /// </summary>
    public DateTime? ArchivedAt { get; set; }

    /// <summary>
    /// Indicates whether this membership is currently active.
    /// </summary>
    public bool IsActive => ArchivedAt == null;
}

/// <summary>
/// Role of a user within an organization.
/// </summary>
public enum OrganizationRole
{
    /// <summary>
    /// Organization owner with full administrative privileges.
    /// </summary>
    Owner,

    /// <summary>
    /// Regular member with standard access rights.
    /// </summary>
    Member,

    /// <summary>
    /// Automated agent/bot with programmatic access.
    /// </summary>
    Automation
}
