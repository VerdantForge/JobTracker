using JobTracker.Domain.Entities;

namespace JobTracker.DTOs;

public record UserDto(
    Guid Id,
    string DisplayName,
    UserType Type,
    bool Active,
    string? UserDescription,
    string? FullName,
    string? Email,
    string? Phone,
    string? MailingAddress,
    string? Nationalities,
    string? VehicleLicences,
    DateTimeOffset CreatedAt,
    DateTimeOffset UpdatedAt,
    DateTimeOffset? ArchivedAt
);

public record CreateUserDto(
    string DisplayName,
    UserType Type = UserType.Human,
    bool Active = true,
    string? UserDescription = null,
    string? FullName = null,
    string? Email = null,
    string? Phone = null,
    string? MailingAddress = null,
    string? Nationalities = null,
    string? VehicleLicences = null
);

public record UpdateUserDto(
    string? DisplayName = null,
    UserType? Type = null,
    bool? Active = null,
    string? UserDescription = null,
    string? FullName = null,
    string? Email = null,
    string? Phone = null,
    string? MailingAddress = null,
    string? Nationalities = null,
    string? VehicleLicences = null
);
