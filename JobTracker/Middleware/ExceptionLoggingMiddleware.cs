using System.Net;
using System.Text.Json;

namespace JobTracker.Middleware;

public class ExceptionLoggingMiddleware
{
    private readonly RequestDelegate _next;
    private readonly ILogger<ExceptionLoggingMiddleware> _logger;

    public ExceptionLoggingMiddleware(RequestDelegate next, ILogger<ExceptionLoggingMiddleware> logger)
    {
        _next = next;
        _logger = logger;
    }

    public async Task InvokeAsync(HttpContext context)
    {
        try
        {
            await _next(context);
        }
        catch (Exception ex)
        {
            await LogAndHandleExceptionAsync(context, ex);
        }
    }

    private async Task LogAndHandleExceptionAsync(HttpContext context, Exception exception)
    {
        // Log the exception with full details
        _logger.LogError(exception,
            "Unhandled exception occurred. Request: {Method} {Path} {QueryString}. " +
            "User: {User}. TraceId: {TraceId}. RemoteIP: {RemoteIP}",
            context.Request.Method,
            context.Request.Path,
            context.Request.QueryString,
            context.User?.Identity?.Name ?? "Anonymous",
            context.TraceIdentifier,
            context.Connection.RemoteIpAddress);

        // Set response details
        context.Response.StatusCode = GetStatusCode(exception);
        context.Response.ContentType = "application/json";

        // Create error response
        var response = new
        {
            error = new
            {
                message = GetUserFriendlyMessage(exception),
                traceId = context.TraceIdentifier,
                statusCode = context.Response.StatusCode,
                timestamp = DateTime.UtcNow
            }
        };

        // Serialize and write response
        var jsonResponse = JsonSerializer.Serialize(response, new JsonSerializerOptions
        {
            PropertyNamingPolicy = JsonNamingPolicy.CamelCase
        });

        await context.Response.WriteAsync(jsonResponse);
    }

    private static int GetStatusCode(Exception exception)
    {
        return exception switch
        {
            ArgumentNullException => (int)HttpStatusCode.BadRequest,
            ArgumentException => (int)HttpStatusCode.BadRequest,
            InvalidOperationException => (int)HttpStatusCode.BadRequest,
            UnauthorizedAccessException => (int)HttpStatusCode.Unauthorized,
            NotImplementedException => (int)HttpStatusCode.NotImplemented,
            TimeoutException => (int)HttpStatusCode.RequestTimeout,
            _ => (int)HttpStatusCode.InternalServerError
        };
    }

    private static string GetUserFriendlyMessage(Exception exception)
    {
        return exception switch
        {
            ArgumentNullException => "Required parameter is missing.",
            ArgumentException => "Invalid request parameters.",
            InvalidOperationException => "The requested operation cannot be completed.",
            UnauthorizedAccessException => "Access denied.",
            NotImplementedException => "This feature is not yet implemented.",
            TimeoutException => "The request timed out.",
            _ => "An error occurred while processing your request."
        };
    }
}
