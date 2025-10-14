using JobTracker.Domain.Entities;
using Xunit;

namespace JobTracker.Tests.Entities;

public class OrganizationTests
{
    [Fact]
    public void Organization_Should_Initialize_With_Valid_Properties()
    {
        // Arrange & Act
        var organization = new Organization
        {
            Name = "Acme Corp"
        };

        // Assert
        Assert.NotEqual(Guid.Empty, organization.Id);
        Assert.Equal("Acme Corp", organization.Name);
        Assert.True(organization.CreatedAt <= DateTimeOffset.UtcNow);
        Assert.True(organization.UpdatedAt <= DateTimeOffset.UtcNow);
        Assert.Null(organization.ArchivedAt);
    }

    [Fact]
    public void Organization_Should_Support_User_Memberships()
    {
        // Arrange
        var organization = new Organization
        {
            Name = "Tech Solutions"
        };

        var user = new User
        {
            DisplayName = "John Doe",
            Type = UserType.Human,
            Active = true
        };

        var membership = new UserOrganization
        {
            UserId = user.Id,
            OrganizationId = organization.Id,
            Role = OrganizationRole.Member
        };

        // Act
        organization.UserOrganizations.Add(membership);

        // Assert
        Assert.Single(organization.UserOrganizations);
        Assert.Equal(membership.OrganizationId, organization.Id);
    }

    [Fact]
    public void Organization_Should_Support_Archive()
    {
        // Arrange
        var organization = new Organization
        {
            Name = "Test Org"
        };

        // Act
        organization.Archive();

        // Assert
        Assert.NotNull(organization.ArchivedAt);
        Assert.True(organization.ArchivedAt <= DateTimeOffset.UtcNow);
    }

    [Fact]
    public void Organization_Should_Support_Touch()
    {
        // Arrange
        var organization = new Organization
        {
            Name = "Test Org"
        };
        var originalUpdateTime = organization.UpdatedAt;

        // Wait a tiny bit to ensure time difference
        Thread.Sleep(10);

        // Act
        organization.Touch();

        // Assert
        Assert.True(organization.UpdatedAt > originalUpdateTime);
    }

    [Fact]
    public void Organization_Should_Have_Empty_Members_Collection_By_Default()
    {
        // Arrange & Act
        var organization = new Organization
        {
            Name = "New Org"
        };

        // Assert
        Assert.NotNull(organization.UserOrganizations);
        Assert.Empty(organization.UserOrganizations);
    }
}
