using JobTracker.Domain.Entities;
using JobTracker.Domain.ValueObjects;

namespace JobTracker.DTOs;

public record SalaryRangeDto(
    decimal Min,
    decimal Max,
    string Currency,
    SalaryPeriod Period
);

public record LanguageRequirementDto(
    string LanguageCode,
    LanguageLevel Level
);

public record JobPostingDto(
    Guid Id,
    Guid? OrganizationId,
    Guid CompanyId,
    string Title,
    string? Description,
    string? DescriptionLanguageCode,
    string? ApplicationLink,
    ApplicationType? ApplicationType,
    string? Location,
    decimal? WorkloadFte,
    ContractType? ContractType,
    IReadOnlyCollection<LanguageRequirementDto> SpokenLanguageRequirements,
    DateTimeOffset? PublishedAt,
    SalaryRangeDto? SalaryRange,
    IReadOnlyCollection<ExternalIdDto> ExternalIds,
    CompanyDto? Company,
    DateTimeOffset CreatedAt,
    DateTimeOffset UpdatedAt,
    DateTimeOffset? ArchivedAt
);

public record CreateJobPostingDto(
    Guid? OrganizationId = null,
    Guid? CompanyId = null,
    string Title = "",
    string? Description = null,
    string? DescriptionLanguageCode = null,
    string? ApplicationLink = null,
    ApplicationType? ApplicationType = null,
    string? Location = null,
    decimal? WorkloadFte = null,
    ContractType? ContractType = null,
    ICollection<LanguageRequirementDto>? SpokenLanguageRequirements = null,
    DateTimeOffset? PublishedAt = null,
    SalaryRangeDto? SalaryRange = null,
    ICollection<ExternalIdDto>? ExternalIds = null
);

public record UpdateJobPostingDto(
    Guid? OrganizationId = null,
    Guid? CompanyId = null,
    string? Title = null,
    string? Description = null,
    string? DescriptionLanguageCode = null,
    string? ApplicationLink = null,
    ApplicationType? ApplicationType = null,
    string? Location = null,
    decimal? WorkloadFte = null,
    ContractType? ContractType = null,
    DateTimeOffset? PublishedAt = null
);

public record AddLanguageRequirementDto(
    string LanguageCode,
    LanguageLevel Level
);

public record SetSalaryRangeDto(
    decimal Min,
    decimal Max,
    string Currency,
    SalaryPeriod Period = SalaryPeriod.Annual
);
