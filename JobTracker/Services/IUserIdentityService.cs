using JobTracker.Domain.Entities;

namespace JobTracker.Services;

/// <summary>
/// Service for managing user identity and Just-In-Time (JIT) provisioning from Clerk authentication.
/// </summary>
public interface IUserIdentityService
{
    /// <summary>
    /// Gets or creates a user based on Clerk user ID from JWT claims.
    /// Implements Just-In-Time provisioning for first-time authenticated users.
    /// </summary>
    /// <param name="clerkUserId">The Clerk user ID from the 'sub' claim</param>
    /// <param name="email">The user's email from claims</param>
    /// <param name="displayName">The user's display name from claims (optional)</param>
    /// <returns>The existing or newly created User entity</returns>
    Task<User> GetOrCreateUserAsync(string clerkUserId, string? email, string? displayName);

    /// <summary>
    /// Gets a user by their Clerk user ID.
    /// </summary>
    /// <param name="clerkUserId">The Clerk user ID</param>
    /// <returns>The User entity if found, null otherwise</returns>
    Task<User?> GetUserByClerkIdAsync(string clerkUserId);
}
