# Clerk Backend Authentication Integration

This document describes the Clerk authentication integration implemented in the JobTracker backend API.

## Overview

The JobTracker API now requires Clerk JWT authentication for all endpoints. The system implements Just-In-Time (JIT) user provisioning, automatically creating User records when authenticated users first access the API.

## What Was Implemented

### 1. JWT Bearer Authentication

**Package Installed:**
```bash
Microsoft.AspNetCore.Authentication.JwtBearer (8.0.21)
```

**Configuration (appsettings.json):**
```json
{
  "Clerk": {
    "Authority": "https://prepared-panda-19.clerk.accounts.dev"
  }
}
```

**JWT Validation:**
- Authority: Clerk's frontend API URL for JWKS discovery
- Validates issuer, lifetime, and signature
- No audience validation (Clerk default)
- Automatic JWKS key rotation support

### 2. Database Schema Updates

**User Entity Changes:**
```csharp
public class User : BaseEntity
{
    public string? ClerkUserId { get; set; }  // Unique, indexed
    public string? Email { get; set; }
    // ... existing fields
}
```

**Migration Applied:**
- Added `ClerkUserId` column (nullable, unique index)
- Added `Email` column (nullable, max 255 chars)
- Allows bot accounts without Clerk authentication

### 3. Just-In-Time (JIT) User Provisioning

**Service Interface:**
```csharp
public interface IUserIdentityService
{
    Task<User> GetOrCreateUserAsync(string clerkUserId, string? email, string? displayName);
    Task<User?> GetUserByClerkIdAsync(string clerkUserId);
}
```

**Implementation Logic:**
1. Extract Clerk user ID from JWT `sub` claim
2. Check if User exists with matching `ClerkUserId`
3. If exists: return existing User
4. If not: create new User with:
   - `ClerkUserId` from JWT
   - `Email` from JWT claims
   - `DisplayName` from JWT or email
   - `Type` = `UserType.Human`
   - `Active` = `true`

### 4. Middleware Integration

**ClerkUserMiddleware:**
- Runs after authentication/authorization
- Performs JIT provisioning for authenticated requests
- Attaches User entity to `HttpContext.Items["CurrentUser"]`
- Makes user ID available via `HttpContext.Items["CurrentUserId"]`

### 5. Global Authorization Policy

- All API endpoints require authentication by default
- Endpoints can opt-out with `[AllowAnonymous]` if needed
- 401 Unauthorized returned for missing/invalid tokens

### 6. Swagger Documentation

- Bearer token input field in Swagger UI
- Test authenticated endpoints directly from docs
- Lock icon indicates authentication required

## Architecture Flow

```
1. Frontend Request
   ↓
2. JWT Token in Authorization Header
   ↓
3. JWT Bearer Middleware (validates token)
   ↓
4. Authorization Middleware (checks policy)
   ↓
5. ClerkUserMiddleware (JIT provisioning)
   ↓
6. Controller (accesses CurrentUser)
   ↓
7. Response
```

## How Controllers Access Current User

Controllers can access the authenticated user from `HttpContext`:

```csharp
[ApiController]
[Route("api/[controller]")]
public class MyController : ControllerBase
{
    [HttpGet]
    public IActionResult GetData()
    {
        // Get current user
        var currentUser = HttpContext.Items["CurrentUser"] as User;
        var currentUserId = HttpContext.Items["CurrentUserId"] as Guid?;
        
        if (currentUser == null)
        {
            return Unauthorized();
        }
        
        // Use current user for business logic
        return Ok($"Hello {currentUser.DisplayName}");
    }
}
```

## JWT Claims Available

When a user authenticates via Clerk, the following claims are available:

- `sub`: Clerk user ID (e.g., "user_2abc...")
- `email`: User's email address
- `name`: User's full name
- `given_name`, `family_name`: First/last names (if available)

The middleware extracts these automatically for JIT provisioning.

## Testing Authentication

### Option 1: Via Frontend
1. Sign in via JobTracker.Client
2. Frontend automatically includes JWT in API requests
3. Backend validates token and provisions user

### Option 2: Using Swagger UI
1. Start the API: `dotnet run`
2. Navigate to `http://localhost:5138/swagger`
3. Click "Authorize" button (lock icon)
4. Enter: `Bearer <your-jwt-token>`
5. Test endpoints directly

### Option 3: Using curl/Postman

Get a JWT token from Clerk (via frontend or Clerk Dashboard), then:

```bash
curl -H "Authorization: Bearer <your-jwt-token>" \
     http://localhost:5138/api/users
```

## Development Workflow

### Running the API

```bash
cd JobTracker
dotnet run
```

The API will:
1. Apply database migrations automatically
2. Start listening on http://localhost:5138
3. Require authentication for all endpoints
4. Perform JIT provisioning on first authenticated request

### Creating Test Users

Users are created automatically via JIT provisioning when they:
1. Sign up via Clerk (frontend)
2. Make their first authenticated API request
3. System creates User record with Clerk ID mapping

### Bot Accounts

Bot accounts (AI users) can exist without Clerk authentication:
- `ClerkUserId` is nullable
- Bots have `Type = UserType.AI`
- Can be created directly via API or database
- Future: May use service account authentication

## Configuration

### Environment Variables

For production deployment, configure via environment variables:

```bash
Clerk__Authority=https://your-app.clerk.accounts.dev
```

For Docker:
```yaml
environment:
  - Clerk__Authority=https://your-app.clerk.accounts.dev
```

### CORS Configuration

The API allows frontend origins in development:
- Development: Any origin allowed
- Production: Restricted to configured origins

Update `Program.cs` to add production origins:
```csharp
policy.WithOrigins("https://your-production-domain.com")
```

## Logging

The integration includes detailed logging:

**JWT Validation:**
- Token validated successfully: `LogInformation`
- Authentication failures: `LogError`

**User Provisioning:**
- Existing user found: `LogDebug`
- New user created: `LogInformation`
- Processing errors: `LogError`

View logs during development:
```bash
dotnet run --environment Development
```

## Security Considerations

### What's Protected
✅ All API endpoints require valid JWT by default  
✅ Tokens validated against Clerk's JWKS  
✅ Token expiration checked  
✅ Issuer validation ensures tokens from correct Clerk instance  
✅ Unique ClerkUserId constraint prevents duplicate accounts  

### What's Not Yet Implemented
❌ Organization-level authorization (Phase 4)  
❌ Role-based access control  
❌ API key authentication for bots  
❌ Rate limiting  
❌ Webhook signature verification  

## Troubleshooting

### "No authentication handler is configured"
**Problem:** API rejects all requests with 401

**Solution:** Ensure Clerk configuration is present in `appsettings.json`

### "Unable to obtain configuration from"
**Problem:** Cannot fetch JWKS from Clerk

**Solution:**
1. Check Clerk Authority URL is correct
2. Verify network connectivity to Clerk
3. Check firewall/proxy settings

### "User already exists with different Clerk ID"
**Problem:** Database constraint violation

**Solution:** This shouldn't happen in normal operation. If it does:
1. Check database for duplicate ClerkUserId entries
2. Verify migration was applied correctly
3. Consider data cleanup if needed

### Frontend gets 401 errors
**Problem:** Authenticated frontend requests fail

**Solution:**
1. Check frontend is including Bearer token in Authorization header
2. Verify token is valid (check Clerk Dashboard)
3. Check token hasn't expired
4. Review API logs for detailed error messages

## Database Migration

The ClerkUserId migration was applied automatically in development. For production:

```bash
cd JobTracker
~/.dotnet/tools/dotnet-ef database update --project JobTracker.csproj
```

Or let the application apply migrations on startup (configured in `Program.cs`).

## Next Steps (Phase 3)

The following enhancements are planned but not yet implemented:

1. **Frontend API Integration**
   - Update frontend API client to include auth tokens
   - Handle 401 responses gracefully
   - Implement token refresh logic

2. **User Profile Management**
   - API endpoints for updating user profile
   - Sync display name/email changes from Clerk

3. **Organization Support** (Phase 4)
   - Multi-tenant authorization
   - Organization-scoped data access
   - Role-based permissions

## Files Changed/Created

### New Files
- `JobTracker/Services/IUserIdentityService.cs`
- `JobTracker/Services/UserIdentityService.cs`
- `JobTracker/Middleware/ClerkUserMiddleware.cs`
- `JobTracker/Migrations/20251101164520_AddClerkUserIdAndEmailToUser.cs`

### Modified Files
- `JobTracker/Program.cs` - Authentication, authorization, middleware
- `JobTracker/appsettings.json` - Clerk configuration
- `JobTracker/Domain/Entities/User.cs` - ClerkUserId and Email fields
- `JobTracker/Persistence/Configurations/UserConfiguration.cs` - Database constraints

## Testing Checklist

- [ ] API builds successfully
- [ ] Database migration applied
- [ ] API starts without errors
- [ ] Swagger UI shows authentication option
- [ ] Unauthenticated requests return 401
- [ ] Valid JWT token accepted
- [ ] User created on first authenticated request
- [ ] Subsequent requests use existing user
- [ ] ClerkUserId unique constraint enforced
- [ ] Logging shows authentication events

## Resources

- [Clerk Documentation](https://clerk.com/docs)
- [JWT Bearer Authentication in ASP.NET Core](https://learn.microsoft.com/en-us/aspnet/core/security/authentication/)
- [Entity Framework Core Migrations](https://learn.microsoft.com/en-us/ef/core/managing-schemas/migrations/)
