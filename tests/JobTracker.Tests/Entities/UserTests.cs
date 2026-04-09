using Xunit;
using JobTracker.Domain.Entities;

namespace JobTracker.Tests.Entities;

public class UserTests
{
    [Fact]
    public void Constructor_SetsDefaults()
    {
        var user = new User();

        Assert.NotEqual(Guid.Empty, user.Id);
        Assert.Equal(string.Empty, user.DisplayName);
        Assert.Equal(UserType.Human, user.Type);
        Assert.True(user.Active);
        Assert.True(user.CreatedAt <= DateTimeOffset.UtcNow);
        Assert.True(user.UpdatedAt <= DateTimeOffset.UtcNow);
        Assert.Null(user.ArchivedAt);
    }

    [Fact]
    public void DisplayName_CanBeSet()
    {
        var user = new User { DisplayName = "John Doe" };
        Assert.Equal("John Doe", user.DisplayName);
    }

    [Theory]
    [InlineData(UserType.Human)]
    [InlineData(UserType.AI)]
    public void Type_CanBeSet(UserType userType)
    {
        var user = new User { Type = userType };
        Assert.Equal(userType, user.Type);
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void Active_CanBeSet(bool active)
    {
        var user = new User { Active = active };
        Assert.Equal(active, user.Active);
    }

    [Fact]
    public void Touch_UpdatesTimestamp()
    {
        var user = new User();
        var originalUpdatedAt = user.UpdatedAt;

        Thread.Sleep(5); // Ensure clock tick
        user.Touch();

        Assert.True(user.UpdatedAt > originalUpdatedAt);
    }

    [Fact]
    public void Archive_SetsArchivedAt()
    {
        var user = new User();
        Assert.Null(user.ArchivedAt);

        user.Archive();

        Assert.NotNull(user.ArchivedAt);
        Assert.True(user.ArchivedAt <= DateTimeOffset.UtcNow);
    }

    [Fact]
    public void UserDescription_DefaultsToNull()
    {
        var user = new User();
        Assert.Null(user.UserDescription);
    }

    [Fact]
    public void UserDescription_CanBeSet()
    {
        var description = @"
values: |
  I believe in authenticity and being true to myself.
  Empowerment and continuous learning are core to who I am.

skills_and_strengths: |
  My core strengths are relationship building and communication.
  I excel at analytical thinking and problem-solving.

industries_and_roles: |
  I am drawn to technical sectors with B2B sales cycles.
  Leadership roles in software development appeal to me.

career_ambitions: |
  I aim to become a leader in my field and make meaningful impact.
  Building innovative solutions that solve real problems drives me.
";
        var user = new User { UserDescription = description };
        Assert.Equal(description, user.UserDescription);
    }

    [Fact]
    public void UserDescription_CanStoreLongText()
    {
        var longText = string.Join(" ", Enumerable.Repeat("Lorem ipsum dolor sit amet.", 100));
        var user = new User { UserDescription = longText };

        Assert.Equal(longText, user.UserDescription);
    }

    [Fact]
    public void UserDescription_CanBeSetToEmptyString()
    {
        var user = new User { UserDescription = "" };
        Assert.Equal("", user.UserDescription);
    }

    [Fact]
    public void UserDescription_SupportsYamlFormat()
    {
        var yamlDescription = @"
values: |
  Authenticity and empowerment
skills_and_strengths: |
  Relationship building and analysis
industries_and_roles: |
  Technical B2B sectors
career_ambitions: |
  Leadership and impact
";
        var user = new User
        {
            DisplayName = "YAML Profile User",
            UserDescription = yamlDescription
        };

        Assert.Equal(yamlDescription, user.UserDescription);
        Assert.Contains("values:", user.UserDescription);
        Assert.Contains("skills_and_strengths:", user.UserDescription);
        Assert.Contains("industries_and_roles:", user.UserDescription);
        Assert.Contains("career_ambitions:", user.UserDescription);
    }
}
