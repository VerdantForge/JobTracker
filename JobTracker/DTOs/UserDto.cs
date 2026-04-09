using JobTracker.Domain.Entities;

namespace JobTracker.DTOs;

public record UserDto(
    Guid Id,
    string DisplayName,
    UserType Type,
    bool Active,
    string? UserDescription,
    DateTimeOffset CreatedAt,
    DateTimeOffset UpdatedAt,
    DateTimeOffset? ArchivedAt
);

public record CreateUserDto(
    string DisplayName,
    UserType Type = UserType.Human,
    bool Active = true,
    string? UserDescription = null
);

public record UpdateUserDto(
    string? DisplayName = null,
    UserType? Type = null,
    bool? Active = null,
    string? UserDescription = null
);
