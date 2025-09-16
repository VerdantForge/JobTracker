using Xunit;
using JobTracker.Domain.Entities;

namespace JobTracker.Tests.Entities;

// Concrete test implementation of BaseEntity
public class TestEntity : BaseEntity
{
    public string Name { get; set; } = string.Empty;
}

public class BaseEntityTests
{
    [Fact]
    public void Constructor_SetsDefaults()
    {
        var entity = new TestEntity();
        
        Assert.NotEqual(Guid.Empty, entity.Id);
        Assert.True(entity.CreatedAt <= DateTimeOffset.UtcNow);
        Assert.True(entity.UpdatedAt <= DateTimeOffset.UtcNow);
        Assert.Null(entity.ArchivedAt);
        
        // CreatedAt and UpdatedAt should be very close to each other on creation
        var timeDifference = entity.UpdatedAt - entity.CreatedAt;
        Assert.True(timeDifference.TotalMilliseconds < 100);
    }

    [Fact]
    public void Touch_UpdatesTimestamp()
    {
        var entity = new TestEntity();
        var originalUpdatedAt = entity.UpdatedAt;
        var originalCreatedAt = entity.CreatedAt;
        
        Thread.Sleep(5); // Ensure clock tick
        entity.Touch();
        
        Assert.True(entity.UpdatedAt > originalUpdatedAt);
        Assert.Equal(originalCreatedAt, entity.CreatedAt); // CreatedAt should not change
        Assert.Null(entity.ArchivedAt); // ArchivedAt should remain null
    }

    [Fact]
    public void Archive_SetsArchivedAt()
    {
        var entity = new TestEntity();
        var originalUpdatedAt = entity.UpdatedAt;
        var originalCreatedAt = entity.CreatedAt;
        
        Assert.Null(entity.ArchivedAt);
        
        entity.Archive();
        
        Assert.NotNull(entity.ArchivedAt);
        Assert.True(entity.ArchivedAt <= DateTimeOffset.UtcNow);
        Assert.Equal(originalCreatedAt, entity.CreatedAt); // CreatedAt should not change
        Assert.Equal(originalUpdatedAt, entity.UpdatedAt); // UpdatedAt should not change
    }

    [Fact]
    public void MultipleTouch_UpdatesTimestamp()
    {
        var entity = new TestEntity();
        var timestamps = new List<DateTimeOffset>();
        
        timestamps.Add(entity.UpdatedAt);
        
        for (int i = 0; i < 3; i++)
        {
            Thread.Sleep(5);
            entity.Touch();
            timestamps.Add(entity.UpdatedAt);
        }
        
        // Each timestamp should be greater than the previous
        for (int i = 1; i < timestamps.Count; i++)
        {
            Assert.True(timestamps[i] > timestamps[i - 1]);
        }
    }

    [Fact]
    public void Archive_Multiple_DoesNotChange()
    {
        var entity = new TestEntity();
        
        entity.Archive();
        var firstArchiveTime = entity.ArchivedAt;
        
        Thread.Sleep(5);
        entity.Archive(); // Archive again
        
        Assert.Equal(firstArchiveTime, entity.ArchivedAt); // Should remain the same
    }

    [Fact]
    public void Id_IsUnique()
    {
        var entity1 = new TestEntity();
        var entity2 = new TestEntity();
        
        Assert.NotEqual(entity1.Id, entity2.Id);
    }
}
