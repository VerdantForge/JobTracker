namespace JobTracker.Services;

/// <summary>
/// Service for verifying Clerk M2M tokens
/// </summary>
public interface IClerkM2MTokenService
{
    /// <summary>
    /// Verifies an M2M token with Clerk's API
    /// </summary>
    /// <param name="token">The M2M token to verify</param>
    /// <returns>True if token is valid, false otherwise</returns>
    Task<bool> VerifyTokenAsync(string token);

    /// <summary>
    /// Verifies an M2M token and returns token details
    /// </summary>
    /// <param name="token">The M2M token to verify</param>
    /// <returns>Token verification result with details</returns>
    Task<M2MTokenVerificationResult?> VerifyTokenWithDetailsAsync(string token);
}

/// <summary>
/// Result of M2M token verification
/// </summary>
public class M2MTokenVerificationResult
{
    public string Id { get; set; } = string.Empty;
    public string Subject { get; set; } = string.Empty;
    public List<string> Scopes { get; set; } = new();
    public bool Revoked { get; set; }
    public bool Expired { get; set; }
    public long? Expiration { get; set; }
}
