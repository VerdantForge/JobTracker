using System;

namespace JobTracker.Domain.Entities;

/// <summary>
/// Represents an organization in the multi-tenant system.
/// Users can belong to multiple organizations via UserOrganization membership records.
/// </summary>
public class Organization : BaseEntity
{
    /// <summary>
    /// The name of the organization.
    /// </summary>
    public required string Name { get; set; }

    /// <summary>
    /// Collection of user memberships for this organization.
    /// </summary>
    public ICollection<UserOrganization> UserOrganizations { get; set; } = new List<UserOrganization>();
}
