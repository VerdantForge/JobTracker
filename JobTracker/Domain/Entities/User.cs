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
    /// User's core values and beliefs.
    /// </summary>
    public string? ProfileValues { get; set; }

    /// <summary>
    /// User's skills, strengths, and areas of development.
    /// </summary>
    public string? ProfileSkillsAndStrengths { get; set; }

    /// <summary>
    /// User's industries and roles of interest.
    /// </summary>
    public string? ProfileIndustriesAndRoles { get; set; }

    /// <summary>
    /// User's career ambitions and goals.
    /// </summary>
    public string? ProfileCareerAmbitions { get; set; }

    /// <summary>
    /// Collection of organization memberships for this user.
    /// </summary>
    public ICollection<UserOrganization> UserOrganizations { get; set; } = new List<UserOrganization>();
}
