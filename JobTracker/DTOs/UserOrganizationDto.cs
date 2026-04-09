using System;
using JobTracker.Domain.Entities;

namespace JobTracker.DTOs;

/// <summary>
/// Data transfer object for UserOrganization membership.
/// </summary>
public class UserOrganizationDto
{
    public Guid UserId { get; set; }
    public Guid OrganizationId { get; set; }
    public OrganizationRole Role { get; set; }
    public DateTime JoinedAt { get; set; }
    public DateTime? ArchivedAt { get; set; }
    public bool IsActive { get; set; }
}

/// <summary>
/// DTO for creating a new user-organization membership.
/// </summary>
public class CreateUserOrganizationDto
{
    public required Guid UserId { get; set; }
    public required Guid OrganizationId { get; set; }
    public required OrganizationRole Role { get; set; }
}

/// <summary>
/// DTO for updating a user-organization membership.
/// </summary>
public class UpdateUserOrganizationDto
{
    public required OrganizationRole Role { get; set; }
}

/// <summary>
/// Extended DTO including user and organization details.
/// </summary>
public class UserOrganizationDetailDto
{
    public Guid UserId { get; set; }
    public string UserDisplayName { get; set; } = string.Empty;
    public UserType UserType { get; set; }
    public Guid OrganizationId { get; set; }
    public string OrganizationName { get; set; } = string.Empty;
    public OrganizationRole Role { get; set; }
    public DateTime JoinedAt { get; set; }
    public DateTime? ArchivedAt { get; set; }
    public bool IsActive { get; set; }
}
