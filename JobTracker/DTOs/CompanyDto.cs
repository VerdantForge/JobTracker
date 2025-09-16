using JobTracker.Domain.ValueObjects;

namespace JobTracker.DTOs;

public record ExternalIdDto(
    string System,
    string Value
);

public record CompanyDto(
    Guid Id,
    string Name,
    string? Description,
    string? Location,
    int? EmployeeCount,
    IReadOnlyCollection<ExternalIdDto> ExternalIds,
    DateTimeOffset CreatedAt,
    DateTimeOffset UpdatedAt,
    DateTimeOffset? ArchivedAt
);

public record CreateCompanyDto(
    string Name,
    string? Description = null,
    string? Location = null,
    int? EmployeeCount = null,
    ICollection<ExternalIdDto>? ExternalIds = null
);

public record UpdateCompanyDto(
    string? Name = null,
    string? Description = null,
    string? Location = null,
    int? EmployeeCount = null
);

public record AddExternalIdDto(
    string System,
    string Value
);
