namespace JobTracker.Domain.Entities;

public enum UserType
{
    Human = 0,
    AI = 1
}

public class User : BaseEntity
{
    /// <summary>
    /// Clerk user ID - links to Clerk authentication system.
    /// Nullable to support bot accounts that don't have Clerk authentication.
    /// </summary>
    public string? ClerkUserId { get; set; }

    /// <summary>
    /// User's email address, populated from Clerk claims.
    /// </summary>
    public string? Email { get; set; }

    public string DisplayName { get; set; } = string.Empty;
    public UserType Type { get; set; } = UserType.Human;
    public bool Active { get; set; } = true;

    /// <summary>
    /// Consolidated user profile information in YAML format.
    /// Contains values, skills and strengths, industries and roles, and career ambitions.
    /// This field is directly injected into bot services for prompt engineering.
    /// </summary>
    public string? UserDescription { get; set; }

    /// <summary>
    /// Collection of organization memberships for this user.
    /// </summary>
    public ICollection<UserOrganization> UserOrganizations { get; set; } = new List<UserOrganization>();
}
