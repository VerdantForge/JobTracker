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
    /// Collection of organization memberships for this user.
    /// </summary>
    public ICollection<UserOrganization> UserOrganizations { get; set; } = new List<UserOrganization>();
}
