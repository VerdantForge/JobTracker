using JobTracker.Domain.Entities;
using JobTracker.Persistence;
using Microsoft.EntityFrameworkCore;

namespace JobTracker.Services;

/// <summary>
/// Implementation of user identity service with Just-In-Time (JIT) provisioning.
/// </summary>
public class UserIdentityService : IUserIdentityService
{
    private readonly JobTrackerDbContext _context;
    private readonly ILogger<UserIdentityService> _logger;

    public UserIdentityService(JobTrackerDbContext context, ILogger<UserIdentityService> logger)
    {
        _context = context;
        _logger = logger;
    }

    /// <inheritdoc/>
    public async Task<User> GetOrCreateUserAsync(string clerkUserId, string? email, string? displayName)
    {
        if (string.IsNullOrWhiteSpace(clerkUserId))
        {
            throw new ArgumentException("Clerk user ID cannot be null or empty", nameof(clerkUserId));
        }

        // Try to find existing user by Clerk ID
        var existingUser = await _context.Users
            .FirstOrDefaultAsync(u => u.ClerkUserId == clerkUserId);

        if (existingUser != null)
        {
            _logger.LogDebug("Found existing user {UserId} for Clerk ID {ClerkUserId}",
                existingUser.Id, clerkUserId);
            return existingUser;
        }

        // JIT Provisioning: Create new user
        var newUser = new User
        {
            ClerkUserId = clerkUserId,
            Email = email,
            DisplayName = displayName ?? email ?? "User",
            Type = UserType.Human,
            Active = true,
            CreatedAt = DateTime.UtcNow,
            UpdatedAt = DateTime.UtcNow
        };

        _context.Users.Add(newUser);
        await _context.SaveChangesAsync();

        _logger.LogInformation("Created new user {UserId} for Clerk ID {ClerkUserId} via JIT provisioning",
            newUser.Id, clerkUserId);

        return newUser;
    }

    /// <inheritdoc/>
    public async Task<User?> GetUserByClerkIdAsync(string clerkUserId)
    {
        if (string.IsNullOrWhiteSpace(clerkUserId))
        {
            return null;
        }

        return await _context.Users
            .FirstOrDefaultAsync(u => u.ClerkUserId == clerkUserId);
    }
}
