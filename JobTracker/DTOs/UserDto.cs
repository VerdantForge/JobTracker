using JobTracker.Domain.Entities;

namespace JobTracker.DTOs;

public record UserDto(
    Guid Id,
    string DisplayName,
    UserType Type,
    bool Active,
    string? ProfileValues,
    string? ProfileSkillsAndStrengths,
    string? ProfileIndustriesAndRoles,
    string? ProfileCareerAmbitions,
    DateTimeOffset CreatedAt,
    DateTimeOffset UpdatedAt,
    DateTimeOffset? ArchivedAt
);

public record CreateUserDto(
    string DisplayName,
    UserType Type = UserType.Human,
    bool Active = true,
    string? ProfileValues = null,
    string? ProfileSkillsAndStrengths = null,
    string? ProfileIndustriesAndRoles = null,
    string? ProfileCareerAmbitions = null
);

public record UpdateUserDto(
    string? DisplayName = null,
    UserType? Type = null,
    bool? Active = null,
    string? ProfileValues = null,
    string? ProfileSkillsAndStrengths = null,
    string? ProfileIndustriesAndRoles = null,
    string? ProfileCareerAmbitions = null
);
