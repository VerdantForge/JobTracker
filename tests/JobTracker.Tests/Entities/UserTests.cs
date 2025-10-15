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
    public void ProfileValues_DefaultsToNull()
    {
        var user = new User();
        Assert.Null(user.ProfileValues);
    }

    [Fact]
    public void ProfileValues_CanBeSet()
    {
        var values = "I believe in authenticity and being true to myself.";
        var user = new User { ProfileValues = values };
        Assert.Equal(values, user.ProfileValues);
    }

    [Fact]
    public void ProfileSkillsAndStrengths_DefaultsToNull()
    {
        var user = new User();
        Assert.Null(user.ProfileSkillsAndStrengths);
    }

    [Fact]
    public void ProfileSkillsAndStrengths_CanBeSet()
    {
        var skills = "My core strengths are relationship building and communication.";
        var user = new User { ProfileSkillsAndStrengths = skills };
        Assert.Equal(skills, user.ProfileSkillsAndStrengths);
    }

    [Fact]
    public void ProfileIndustriesAndRoles_DefaultsToNull()
    {
        var user = new User();
        Assert.Null(user.ProfileIndustriesAndRoles);
    }

    [Fact]
    public void ProfileIndustriesAndRoles_CanBeSet()
    {
        var industries = "I am drawn to technical sectors with B2B sales cycles.";
        var user = new User { ProfileIndustriesAndRoles = industries };
        Assert.Equal(industries, user.ProfileIndustriesAndRoles);
    }

    [Fact]
    public void ProfileFields_CanStoreLongText()
    {
        var longText = string.Join(" ", Enumerable.Repeat("Lorem ipsum dolor sit amet.", 100));
        var user = new User
        {
            ProfileValues = longText,
            ProfileSkillsAndStrengths = longText,
            ProfileIndustriesAndRoles = longText
        };

        Assert.Equal(longText, user.ProfileValues);
        Assert.Equal(longText, user.ProfileSkillsAndStrengths);
        Assert.Equal(longText, user.ProfileIndustriesAndRoles);
    }

    [Fact]
    public void ProfileFields_CanBeSetIndependently()
    {
        var user = new User
        {
            DisplayName = "Jane Doe",
            ProfileValues = "My core values",
            ProfileSkillsAndStrengths = null,
            ProfileIndustriesAndRoles = "Tech industry"
        };

        Assert.Equal("My core values", user.ProfileValues);
        Assert.Null(user.ProfileSkillsAndStrengths);
        Assert.Equal("Tech industry", user.ProfileIndustriesAndRoles);
    }

    [Fact]
    public void ProfileCareerAmbitions_DefaultsToNull()
    {
        var user = new User();
        Assert.Null(user.ProfileCareerAmbitions);
    }

    [Fact]
    public void ProfileCareerAmbitions_CanBeSet()
    {
        var ambitions = "I aim to become a leader in my field and make meaningful impact.";
        var user = new User { ProfileCareerAmbitions = ambitions };
        Assert.Equal(ambitions, user.ProfileCareerAmbitions);
    }

    [Fact]
    public void AllProfileFields_CanBeSetTogether()
    {
        var user = new User
        {
            DisplayName = "Complete Profile User",
            ProfileValues = "Authenticity and empowerment",
            ProfileSkillsAndStrengths = "Relationship building and analysis",
            ProfileIndustriesAndRoles = "Technical B2B sectors",
            ProfileCareerAmbitions = "Leadership and impact"
        };

        Assert.Equal("Authenticity and empowerment", user.ProfileValues);
        Assert.Equal("Relationship building and analysis", user.ProfileSkillsAndStrengths);
        Assert.Equal("Technical B2B sectors", user.ProfileIndustriesAndRoles);
        Assert.Equal("Leadership and impact", user.ProfileCareerAmbitions);
    }
}
