using System;

namespace JobTracker.DTOs;

/// <summary>
/// Data transfer object for Organization.
/// </summary>
public class OrganizationDto
{
    public Guid Id { get; set; }
    public required string Name { get; set; }
    public DateTimeOffset CreatedAt { get; set; }
    public DateTimeOffset? ArchivedAt { get; set; }
}

/// <summary>
/// DTO for creating a new organization.
/// </summary>
public class CreateOrganizationDto
{
    public required string Name { get; set; }
}

/// <summary>
/// DTO for updating an organization.
/// </summary>
public class UpdateOrganizationDto
{
    public required string Name { get; set; }
}
