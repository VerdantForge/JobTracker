using JobTracker.Domain.ValueObjects;

namespace JobTracker.Domain.Entities;

public class Company : BaseEntity
{
    public string Name { get; set; } = string.Empty;
    public string? Description { get; set; }
    public string? Location { get; set; }
    public int? EmployeeCount { get; set; }

    private readonly List<ExternalId> _externalIds = new();
    public IReadOnlyCollection<ExternalId> ExternalIds => _externalIds.AsReadOnly();

    // Navigation
    public ICollection<JobPosting> JobPostings { get; set; } = new List<JobPosting>();

    public void AddExternalId(ExternalId externalId)
    {
        if (_externalIds.Any(e => e.System == externalId.System && e.Value == externalId.Value)) return; // idempotent
        _externalIds.Add(externalId);
        Touch();
    }
}