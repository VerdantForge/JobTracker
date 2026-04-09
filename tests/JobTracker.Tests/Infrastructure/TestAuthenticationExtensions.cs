using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authorization;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Logging;
using Microsoft.Extensions.Options;
using System.Text.Encodings.Web;

namespace JobTracker.Tests.Infrastructure;

/// <summary>
/// Extension methods for configuring test authentication in integration tests.
/// </summary>
public static class TestAuthenticationExtensions
{
    /// <summary>
    /// Adds test authentication that replaces real JWT Bearer authentication.
    /// All requests will be authenticated with default test user claims.
    /// </summary>
    public static IServiceCollection AddTestAuthentication(this IServiceCollection services)
    {
        return services.AddTestAuthentication(
            TestAuthHandler.DefaultClerkUserId,
            TestAuthHandler.DefaultEmail,
            TestAuthHandler.DefaultDisplayName);
    }

    /// <summary>
    /// Adds test authentication with custom user claims.
    /// </summary>
    public static IServiceCollection AddTestAuthentication(
        this IServiceCollection services,
        string clerkUserId,
        string email,
        string displayName)
    {
        services.AddAuthentication(TestAuthHandler.AuthenticationScheme)
            .AddScheme<TestAuthenticationOptions, ConfigurableTestAuthHandler>(
                TestAuthHandler.AuthenticationScheme,
                options =>
                {
                    options.ClerkUserId = clerkUserId;
                    options.Email = email;
                    options.DisplayName = displayName;
                });

        services.AddAuthorization(options =>
        {
            // Update default policy to use test authentication scheme
            options.DefaultPolicy = new AuthorizationPolicyBuilder()
                .AddAuthenticationSchemes(TestAuthHandler.AuthenticationScheme)
                .RequireAuthenticatedUser()
                .Build();

            // Update fallback policy for all endpoints
            options.FallbackPolicy = options.DefaultPolicy;
        });

        return services;
    }

    /// <summary>
    /// Configures anonymous authentication for testing unauthorized access.
    /// Use this when you need to test that endpoints properly reject unauthenticated requests.
    /// </summary>
    public static IServiceCollection AddAnonymousTestAuthentication(this IServiceCollection services)
    {
        services.AddAuthentication("Anonymous")
            .AddScheme<AuthenticationSchemeOptions, AnonymousTestAuthHandler>("Anonymous", _ => { });

        services.AddAuthorization(options =>
        {
            // Keep the same authorization policies, but use anonymous auth
            options.DefaultPolicy = new AuthorizationPolicyBuilder()
                .AddAuthenticationSchemes("Anonymous")
                .RequireAuthenticatedUser()
                .Build();

            options.FallbackPolicy = options.DefaultPolicy;
        });

        return services;
    }
}

/// <summary>
/// Authentication handler that always fails authentication.
/// Used for testing unauthorized access scenarios.
/// </summary>
public class AnonymousTestAuthHandler : AuthenticationHandler<AuthenticationSchemeOptions>
{
    public AnonymousTestAuthHandler(
        IOptionsMonitor<AuthenticationSchemeOptions> options,
        ILoggerFactory logger,
        UrlEncoder encoder)
        : base(options, logger, encoder)
    {
    }

    protected override Task<AuthenticateResult> HandleAuthenticateAsync()
    {
        // Return no result, simulating an unauthenticated request
        return Task.FromResult(AuthenticateResult.NoResult());
    }
}
