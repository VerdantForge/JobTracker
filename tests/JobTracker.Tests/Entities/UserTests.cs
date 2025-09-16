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
}
