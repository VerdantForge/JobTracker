using System.Security.Claims;
using System.Text.Encodings.Web;
using Microsoft.AspNetCore.Authentication;
using Microsoft.Extensions.Logging;
using Microsoft.Extensions.Options;

namespace JobTracker.Tests.Infrastructure;

/// <summary>
/// Mock authentication handler for integration tests.
/// Simulates Clerk JWT authentication without requiring real tokens.
/// </summary>
public class TestAuthHandler : AuthenticationHandler<AuthenticationSchemeOptions>
{
    public const string AuthenticationScheme = "TestScheme";
    public const string DefaultClerkUserId = "test_clerk_user_id";
    public const string DefaultEmail = "test@jobtracker.test";
    public const string DefaultDisplayName = "Test User";

    private readonly string _clerkUserId;
    private readonly string _email;
    private readonly string _displayName;

    public TestAuthHandler(
        IOptionsMonitor<AuthenticationSchemeOptions> options,
        ILoggerFactory logger,
        UrlEncoder encoder)
        : base(options, logger, encoder)
    {
        _clerkUserId = DefaultClerkUserId;
        _email = DefaultEmail;
        _displayName = DefaultDisplayName;
    }

    /// <summary>
    /// Creates an authenticated test user with default claims.
    /// Always succeeds to simulate a successfully authenticated request.
    /// </summary>
    protected override Task<AuthenticateResult> HandleAuthenticateAsync()
    {
        var claims = new[]
        {
            new Claim("sub", _clerkUserId),              // Clerk user ID
            new Claim("email", _email),                   // User email
            new Claim("name", _displayName),              // Display name
            new Claim("email_verified", "true"),          // Email verified
        };

        var identity = new ClaimsIdentity(claims, AuthenticationScheme);
        var principal = new ClaimsPrincipal(identity);
        var ticket = new AuthenticationTicket(principal, AuthenticationScheme);

        return Task.FromResult(AuthenticateResult.Success(ticket));
    }
}

/// <summary>
/// Configurable authentication handler that allows custom user claims per test.
/// </summary>
public class ConfigurableTestAuthHandler : AuthenticationHandler<TestAuthenticationOptions>
{
    public const string AuthenticationScheme = "TestScheme";

    public ConfigurableTestAuthHandler(
        IOptionsMonitor<TestAuthenticationOptions> options,
        ILoggerFactory logger,
        UrlEncoder encoder)
        : base(options, logger, encoder)
    {
    }

    protected override Task<AuthenticateResult> HandleAuthenticateAsync()
    {
        var claims = new[]
        {
            new Claim("sub", Options.ClerkUserId ?? TestAuthHandler.DefaultClerkUserId),
            new Claim("email", Options.Email ?? TestAuthHandler.DefaultEmail),
            new Claim("name", Options.DisplayName ?? TestAuthHandler.DefaultDisplayName),
            new Claim("email_verified", "true"),
        };

        var identity = new ClaimsIdentity(claims, AuthenticationScheme);
        var principal = new ClaimsPrincipal(identity);
        var ticket = new AuthenticationTicket(principal, AuthenticationScheme);

        return Task.FromResult(AuthenticateResult.Success(ticket));
    }
}

/// <summary>
/// Options for configurable test authentication.
/// </summary>
public class TestAuthenticationOptions : AuthenticationSchemeOptions
{
    public string? ClerkUserId { get; set; }
    public string? Email { get; set; }
    public string? DisplayName { get; set; }
}
