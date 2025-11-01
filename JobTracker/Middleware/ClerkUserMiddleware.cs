using System.Security.Claims;
using JobTracker.Domain.Entities;
using JobTracker.Services;

namespace JobTracker.Middleware;

/// <summary>
/// Middleware that processes authenticated Clerk users and performs Just-In-Time provisioning.
/// Attaches the User entity to HttpContext for use in controllers.
/// </summary>
public class ClerkUserMiddleware
{
    private readonly RequestDelegate _next;
    private readonly ILogger<ClerkUserMiddleware> _logger;

    public ClerkUserMiddleware(RequestDelegate next, ILogger<ClerkUserMiddleware> logger)
    {
        _next = next;
        _logger = logger;
    }

    public async Task InvokeAsync(HttpContext context, IUserIdentityService userIdentityService)
    {
        // Only process if user is authenticated
        if (context.User.Identity?.IsAuthenticated == true)
        {
            try
            {
                // Extract Clerk user ID from 'sub' claim
                var clerkUserId = context.User.FindFirst(ClaimTypes.NameIdentifier)?.Value
                    ?? context.User.FindFirst("sub")?.Value;

                if (!string.IsNullOrEmpty(clerkUserId))
                {
                    // Extract additional claims
                    var email = context.User.FindFirst(ClaimTypes.Email)?.Value
                        ?? context.User.FindFirst("email")?.Value;

                    var name = context.User.FindFirst(ClaimTypes.Name)?.Value
                        ?? context.User.FindFirst("name")?.Value;

                    // Get or create user (JIT provisioning)
                    var user = await userIdentityService.GetOrCreateUserAsync(clerkUserId, email, name);

                    // Attach user to HttpContext for controllers
                    context.Items["CurrentUser"] = user;
                    context.Items["CurrentUserId"] = user.Id;

                    _logger.LogDebug("Attached user {UserId} (Clerk: {ClerkUserId}) to request context",
                        user.Id, clerkUserId);
                }
                else
                {
                    _logger.LogWarning("Authenticated request missing 'sub' claim");
                }
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error processing Clerk user authentication");
                // Continue processing - don't fail the request
            }
        }

        await _next(context);
    }
}

/// <summary>
/// Extension methods for adding ClerkUserMiddleware to the pipeline.
/// </summary>
public static class ClerkUserMiddlewareExtensions
{
    public static IApplicationBuilder UseClerkUser(this IApplicationBuilder builder)
    {
        return builder.UseMiddleware<ClerkUserMiddleware>();
    }
}
