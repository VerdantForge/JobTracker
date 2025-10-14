using JobTracker.Domain.Entities;
using Xunit;

namespace JobTracker.Tests.Entities;

public class UserOrganizationTests
{
    [Fact]
    public void UserOrganization_Should_Initialize_With_Valid_Properties()
    {
        // Arrange
        var userId = Guid.NewGuid();
        var organizationId = Guid.NewGuid();

        // Act
        var membership = new UserOrganization
        {
            UserId = userId,
            OrganizationId = organizationId,
            Role = OrganizationRole.Member
        };

        // Assert
        Assert.Equal(userId, membership.UserId);
        Assert.Equal(organizationId, membership.OrganizationId);
        Assert.Equal(OrganizationRole.Member, membership.Role);
        Assert.True(membership.JoinedAt <= DateTime.UtcNow);
        Assert.Null(membership.ArchivedAt);
        Assert.True(membership.IsActive);
    }

    [Fact]
    public void UserOrganization_IsActive_Should_Return_True_When_Not_Archived()
    {
        // Arrange
        var membership = new UserOrganization
        {
            UserId = Guid.NewGuid(),
            OrganizationId = Guid.NewGuid(),
            Role = OrganizationRole.Member
        };

        // Assert
        Assert.True(membership.IsActive);
    }

    [Fact]
    public void UserOrganization_IsActive_Should_Return_False_When_Archived()
    {
        // Arrange
        var membership = new UserOrganization
        {
            UserId = Guid.NewGuid(),
            OrganizationId = Guid.NewGuid(),
            Role = OrganizationRole.Member,
            ArchivedAt = DateTime.UtcNow
        };

        // Assert
        Assert.False(membership.IsActive);
    }

    [Fact]
    public void UserOrganization_Should_Support_Owner_Role()
    {
        // Arrange & Act
        var membership = new UserOrganization
        {
            UserId = Guid.NewGuid(),
            OrganizationId = Guid.NewGuid(),
            Role = OrganizationRole.Owner
        };

        // Assert
        Assert.Equal(OrganizationRole.Owner, membership.Role);
    }

    [Fact]
    public void UserOrganization_Should_Support_Automation_Role()
    {
        // Arrange & Act
        var membership = new UserOrganization
        {
            UserId = Guid.NewGuid(),
            OrganizationId = Guid.NewGuid(),
            Role = OrganizationRole.Automation
        };

        // Assert
        Assert.Equal(OrganizationRole.Automation, membership.Role);
    }

    [Fact]
    public void UserOrganization_Should_Have_Navigation_Properties()
    {
        // Arrange
        var user = new User
        {
            DisplayName = "Test User",
            Type = UserType.Human,
            Active = true
        };

        var organization = new Organization
        {
            Name = "Test Org"
        };

        var membership = new UserOrganization
        {
            UserId = user.Id,
            OrganizationId = organization.Id,
            Role = OrganizationRole.Member,
            User = user,
            Organization = organization
        };

        // Assert
        Assert.NotNull(membership.User);
        Assert.NotNull(membership.Organization);
        Assert.Equal(user.DisplayName, membership.User.DisplayName);
        Assert.Equal(organization.Name, membership.Organization.Name);
    }

    [Fact]
    public void OrganizationRole_Enum_Should_Have_Expected_Values()
    {
        // Assert
        Assert.Equal(0, (int)OrganizationRole.Owner);
        Assert.Equal(1, (int)OrganizationRole.Member);
        Assert.Equal(2, (int)OrganizationRole.Automation);
    }
}
