namespace JobTracker.Domain.Entities;

public enum UserType
{
    Human = 0,
    AI = 1
}

public class User : BaseEntity
{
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
    /// Full name of the user (optional).
    /// </summary>
    public string? FullName { get; set; }

    /// <summary>
    /// Email address of the user (optional).
    /// </summary>
    public string? Email { get; set; }

    /// <summary>
    /// Phone number of the user (optional).
    /// </summary>
    public string? Phone { get; set; }

    /// <summary>
    /// Mailing address of the user (optional).
    /// </summary>
    public string? MailingAddress { get; set; }

    /// <summary>
    /// Nationalities of the user (optional, comma-separated or formatted text).
    /// </summary>
    public string? Nationalities { get; set; }

    /// <summary>
    /// Vehicle licenses held by the user (optional, comma-separated or formatted text).
    /// </summary>
    public string? VehicleLicences { get; set; }

    /// <summary>
    /// Collection of organization memberships for this user.
    /// </summary>
    public ICollection<UserOrganization> UserOrganizations { get; set; } = new List<UserOrganization>();
}
