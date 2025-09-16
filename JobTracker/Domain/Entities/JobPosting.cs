using JobTracker.Domain.ValueObjects;

namespace JobTracker.Domain.Entities;

public enum ApplicationType
{
    LinkedInEasyApply,
    ExternalPortal,
    InternalATS,
    GenericForm
}

public enum ContractType
{
    Permanent,
    Internship,
    Contractor,
    FixedTerm
}

public class JobPosting : BaseEntity
{
    public Guid? OrganizationId { get; set; } // null => public
    public Guid CompanyId { get; set; }
    public string Title { get; set; } = string.Empty;
    public string? Description { get; set; }
    public string? DescriptionLanguageCode { get; set; }

    // Application procedure (simplified for now)
    public string? ApplicationLink { get; set; }
    public ApplicationType? ApplicationType { get; set; }

    public string? Location { get; set; }
    public decimal? WorkloadFte { get; set; }
    public ContractType? ContractType { get; set; }

    private readonly List<LanguageRequirement> _spokenLanguageRequirements = new();
    public IReadOnlyCollection<LanguageRequirement> SpokenLanguageRequirements => _spokenLanguageRequirements.AsReadOnly();

    public DateTimeOffset? PublishedAt { get; set; }

    public SalaryRange? SalaryRange { get; private set; }

    private readonly List<ExternalId> _externalIds = new();
    public IReadOnlyCollection<ExternalId> ExternalIds => _externalIds.AsReadOnly();

    // Navigation
    public Company? Company { get; set; }

    public void AddExternalId(ExternalId externalId)
    {
        if (_externalIds.Any(e => e.System == externalId.System && e.Value == externalId.Value)) return;
        _externalIds.Add(externalId);
        Touch();
    }

    public void SetSalaryRange(SalaryRange range)
    {
        SalaryRange = range;
        Touch();
    }

    public void AddLanguageRequirement(LanguageRequirement requirement)
    {
        if (_spokenLanguageRequirements.Any(r => r.LanguageCode == requirement.LanguageCode)) return;
        _spokenLanguageRequirements.Add(requirement);
        Touch();
    }
}