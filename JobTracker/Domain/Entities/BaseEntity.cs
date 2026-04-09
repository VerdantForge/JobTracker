namespace JobTracker.Domain.Entities;

public abstract class BaseEntity
{
    public Guid Id { get; set; } = Guid.NewGuid();
    public DateTimeOffset CreatedAt { get; set; } = DateTimeOffset.UtcNow;
    public DateTimeOffset UpdatedAt { get; set; } = DateTimeOffset.UtcNow;
    public DateTimeOffset? ArchivedAt { get; set; }

    public void Touch() => UpdatedAt = DateTimeOffset.UtcNow;
    public void Archive() => ArchivedAt ??= DateTimeOffset.UtcNow;
}
