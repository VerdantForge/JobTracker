using System.Security.Claims;
using System.Text.Encodings.Web;
using Microsoft.AspNetCore.Authentication;
using Microsoft.Extensions.Options;
using JobTracker.Services;

namespace JobTracker.Middleware;

/// <summary>
/// Authentication handler for Clerk M2M tokens
/// </summary>
public class ClerkM2MAuthenticationHandler : AuthenticationHandler<AuthenticationSchemeOptions>
{
    private readonly IClerkM2MTokenService _m2mTokenService;
    private readonly IConfiguration _configuration;

    public ClerkM2MAuthenticationHandler(
        IOptionsMonitor<AuthenticationSchemeOptions> options,
        ILoggerFactory logger,
        UrlEncoder encoder,
        IClerkM2MTokenService m2mTokenService,
        IConfiguration configuration)
        : base(options, logger, encoder)
    {
        _m2mTokenService = m2mTokenService;
        _configuration = configuration;
    }

    protected override async Task<AuthenticateResult> HandleAuthenticateAsync()
    {
        // Check if M2M authentication is enabled
        var m2mEnabled = _configuration.GetValue<bool>("Clerk:M2M:Enabled", true);
        if (!m2mEnabled)
        {
            return AuthenticateResult.NoResult();
        }

        // Extract token from Authorization header
        if (!Request.Headers.TryGetValue("Authorization", out var authHeaderValues))
        {
            return AuthenticateResult.NoResult();
        }

        var authHeader = authHeaderValues.FirstOrDefault();
        if (string.IsNullOrEmpty(authHeader) || !authHeader.StartsWith("Bearer ", StringComparison.OrdinalIgnoreCase))
        {
            return AuthenticateResult.NoResult();
        }

        var token = authHeader.Substring("Bearer ".Length).Trim();

        // Only handle M2M tokens (prefixed with "mt_")
        if (!token.StartsWith("mt_", StringComparison.OrdinalIgnoreCase))
        {
            return AuthenticateResult.NoResult();
        }

        Logger.LogDebug("Detected M2M token, attempting verification");

        try
        {
            var verificationResult = await _m2mTokenService.VerifyTokenWithDetailsAsync(token);

            if (verificationResult == null)
            {
                Logger.LogWarning("M2M token verification returned null result");
                return AuthenticateResult.Fail("Invalid M2M token");
            }

            if (verificationResult.Expired)
            {
                Logger.LogWarning("M2M token has expired");
                return AuthenticateResult.Fail("M2M token has expired");
            }

            if (verificationResult.Revoked)
            {
                Logger.LogWarning("M2M token has been revoked");
                return AuthenticateResult.Fail("M2M token has been revoked");
            }

            // Create claims for the authenticated machine
            var claims = new List<Claim>
            {
                new Claim(ClaimTypes.NameIdentifier, verificationResult.Subject),
                new Claim("sub", verificationResult.Subject),
                new Claim("token_id", verificationResult.Id),
                new Claim("auth_type", "m2m")
            };

            // Add scope claims
            foreach (var scope in verificationResult.Scopes)
            {
                claims.Add(new Claim("scope", scope));
            }

            var identity = new ClaimsIdentity(claims, Scheme.Name);
            var principal = new ClaimsPrincipal(identity);
            var ticket = new AuthenticationTicket(principal, Scheme.Name);

            Logger.LogInformation(
                "M2M authentication successful. Machine: {Subject}, Scopes: {Scopes}",
                verificationResult.Subject,
                string.Join(", ", verificationResult.Scopes));

            return AuthenticateResult.Success(ticket);
        }
        catch (Exception ex)
        {
            Logger.LogError(ex, "Error authenticating M2M token");
            return AuthenticateResult.Fail($"M2M authentication failed: {ex.Message}");
        }
    }
}
