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

## JWT Security Best Practices (Implemented)

The API follows Clerk's recommended JWT verification practices to ensure robust security.

### 1. Explicit Algorithm Validation

**Implementation:**
```csharp
ValidAlgorithms = new[] { "RS256" }
```

**Why:** Prevents algorithm substitution attacks where malicious actors might try to use weaker algorithms (e.g., HS256 with a known secret).

### 2. Authorized Parties (azp) Validation

**What:** The `azp` (authorized parties) claim identifies which origin/domain generated the token.

**Implementation:**
```csharp
// Configurable via appsettings.json
"Clerk": {
  "EnforceAuthorizedParties": false,  // Disabled in development
  "AuthorizedParties": []              // Array of allowed origins
}
```

**Development:**
- Enforcement disabled (`EnforceAuthorizedParties: false`)
- Allows flexible port usage during development
- CORS allows any origin for development convenience

**Production:**
- Enforcement enabled (`EnforceAuthorizedParties: true`)
- Must specify allowed origins in `AuthorizedParties` array
- Protects against CSRF attacks

**Example Production Configuration:**
```json
{
  "Clerk": {
    "Authority": "https://prepared-panda-19.clerk.accounts.dev",
    "EnforceAuthorizedParties": true,
    "AuthorizedParties": [
      "https://your-production-domain.com",
      "https://app.your-domain.com"
    ]
  }
}
```

### 3. Token Lifetime Validation

**Implementation:**
```csharp
ValidateLifetime = true
```

**What:** Automatically validates:
- `exp` (expiration time) - Token hasn't expired
- `nbf` (not before) - Token is not used before its valid time

### 4. Issuer Validation

**Implementation:**
```csharp
ValidateIssuer = true
ValidIssuer = authority  // Clerk's authority URL
```

**What:** Ensures tokens come from your specific Clerk instance, preventing token reuse from other Clerk applications.

### 5. Signature Verification

**Implementation:**
```csharp
ValidateIssuerSigningKey = true
```

**What:**
- Automatically fetches JWKS from Clerk's `/.well-known/jwks.json` endpoint
- Verifies token signature using public key
- Handles key rotation automatically

### CSRF Protection Strategy

**Development Environment:**
- CORS: `AllowAnyOrigin()` for flexible development
- azp validation: Disabled to support varying ports
- Security tradeoff accepted for developer experience

**Production Environment:**
- CORS: Restricted to specific origins from config
- azp validation: Enforced with explicit allowed parties
- Prevents CSRF attacks by validating token origin

### Security Considerations for Production

When deploying to production:

1. **Update appsettings.Production.json:**
   ```json
   {
     "Clerk": {
       "EnforceAuthorizedParties": true,
       "AuthorizedParties": ["https://your-domain.com"]
     }
   }
   ```

2. **Configure CORS (Program.cs already configured):**
   - Production automatically restricts CORS origins
   - Update if needed for multiple frontend domains

3. **Use HTTPS:**
   - All production traffic must use HTTPS
   - Clerk tokens should never be transmitted over HTTP

4. **Monitor JWT Logs:**
   - Review authentication failures regularly
   - Watch for invalid `azp` claims (possible attack attempts)
   - Check for unusual token validation errors

### What's Not Implemented (Future Considerations)

- ❌ **Organization Status (`sts`) Validation**: Not needed as organizations are workspace-based
- ❌ **Custom Claims Validation**: Can be added for role-based authorization
- ❌ **Token Refresh Logic**: Handled by Clerk on frontend
- ❌ **Webhook Signature Verification**: For Clerk webhooks (future feature)

### Logging and Monitoring

The implementation includes comprehensive security logging:

**Successful Validation:**
```
Token validated for user: user_2abc...
Token azp claim validated: https://your-domain.com
```

**Failed Validation:**
```
Token rejected: Invalid azp claim 'https://malicious-site.com'. Allowed parties: https://your-domain.com
Authentication failed: Token has expired
```

**Log Levels:**
- `LogInformation`: Successful authentication
- `LogWarning`: Security policy violations (invalid azp)
- `LogError`: Authentication failures
- `LogDebug`: Detailed validation steps (development only)

### Testing Security Configuration

To verify your security setup:

1. **Valid Token Test:**
   ```bash
   curl -H "Authorization: Bearer <valid-token>" \
        http://localhost:5138/api/users
   # Expected: 200 OK
   ```

2. **Missing Token Test:**
   ```bash
   curl http://localhost:5138/api/users
   # Expected: 401 Unauthorized
   ```

3. **Invalid azp Test (Production):**
   - Configure `AuthorizedParties: ["https://expected-domain.com"]`
   - Use token with different `azp` claim
   - Expected: 401 with "Invalid authorized party" message

4. **Expired Token Test:**
   - Use an expired Clerk token
   - Expected: 401 with authentication failure

## Resources

- [Clerk Documentation](https://clerk.com/docs)
- [Clerk Manual JWT Verification Guide](https://clerk.com/docs/guides/sessions/manual-jwt-verification)
- [JWT Bearer Authentication in ASP.NET Core](https://learn.microsoft.com/en-us/aspnet/core/security/authentication/)
- [Entity Framework Core Migrations](https://learn.microsoft.com/en-us/ef/core/managing-schemas/migrations/)
- [OWASP CSRF Prevention](https://owasp.org/www-community/attacks/csrf)
