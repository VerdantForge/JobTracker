# Testing Guide for JobTracker

This guide explains the testing infrastructure for JobTracker, particularly how authentication is handled in integration tests.

## Overview

JobTracker uses Clerk JWT authentication in production, which requires all API endpoints to be authenticated. To test these protected endpoints without real Clerk tokens, we've implemented a mock authentication system that simulates authenticated requests.

## Test Authentication Strategy

### Why Mock Authentication?

After adding Clerk JWT authentication, all API endpoints require valid JWT tokens. Testing with real Clerk tokens would be:
- **Slow**: Each test would need to obtain a real token
- **Complex**: Requires Clerk test accounts and API keys
- **Fragile**: Dependent on external Clerk service availability
- **Insecure**: Would expose test credentials

Instead, we use **mock JWT authentication handlers** that simulate authenticated users without requiring real tokens.

### How It Works

```
Test Request Flow:
1. Test creates HTTP request → 2. TestAuthHandler intercepts
3. Injects mock ClaimsPrincipal → 4. Authorization succeeds
5. ClerkUserMiddleware finds test user → 6. Controller executes
```

## Test Authentication Components

### 1. TestAuthHandler

**Location**: `tests/JobTracker.Tests/Infrastructure/TestAuthHandler.cs`

Mock authentication handler that always succeeds and returns pre-configured claims:

```csharp
public const string DefaultClerkUserId = "test_clerk_user_id";
public const string DefaultEmail = "test@jobtracker.test";
public const string DefaultDisplayName = "Test User";
```

### 2. TestAuthenticationExtensions

**Location**: `tests/JobTracker.Tests/Infrastructure/TestAuthenticationExtensions.cs`

Extension methods to configure test authentication:

- `AddTestAuthentication()` - Adds mock authentication with default claims
- `AddTestAuthentication(clerkUserId, email, displayName)` - Custom claims
- `AddAnonymousTestAuthentication()` - Simulates unauthenticated requests

### 3. ControllerTestBase

**Location**: `tests/JobTracker.Tests/Controllers/ControllerTestBase.cs`

Base class for all controller tests that:
- Configures test authentication automatically
- Seeds a test user matching authentication claims
- Provides authenticated HTTP client by default
- Offers `CreateAnonymousClient()` for testing unauthorized access

## Using Test Authentication

### Standard Authenticated Tests

Most tests work with authenticated requests by default:

```csharp
public class MyControllerTests : ControllerTestBase
{
    public MyControllerTests(SharedPostgreSqlFixture fixture) : base(fixture) { }

    [Fact]
    public async Task GetData_ReturnsData_WhenAuthenticated()
    {
        // Arrange
        await SeedDatabase();
        
        // Act - Client is automatically authenticated
        var response = await Client.GetAsync("/api/myendpoint");
        
        // Assert
        response.EnsureSuccessStatusCode();
    }
}
```

### Testing Unauthorized Access

To test that endpoints properly reject unauthenticated requests:

```csharp
[Fact]
public async Task GetData_ReturnsUnauthorized_WhenNotAuthenticated()
{
    // Arrange
    await SeedDatabase();
    var anonymousClient = CreateAnonymousClient();
    
    // Act
    var response = await anonymousClient.GetAsync("/api/myendpoint");
    
    // Assert
    Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
}
```

### Testing with Custom Users

If you need to test with a specific user (different from the default test user):

```csharp
[Fact]
public async Task GetData_ReturnsUserSpecificData()
{
    // Arrange
    await SeedDatabase();
    
    // Create a specific user for this test
    var customUser = new User
    {
        ClerkUserId = "custom_clerk_id",
        Email = "custom@test.com",
        DisplayName = "Custom User",
        Type = UserType.Human,
        Active = true
    };
    Context.Users.Add(customUser);
    await Context.SaveChangesAsync();
    
    // Note: This test still uses the default test authentication
    // For truly custom authentication, you'd need to create a custom factory
    
    // Act & Assert
    var response = await Client.GetAsync("/api/myendpoint");
    response.EnsureSuccessStatusCode();
}
```

## Test User Considerations

### Default Test User

Every test automatically has access to a pre-seeded test user:
- **ClerkUserId**: `test_clerk_user_id`
- **Email**: `test@jobtracker.test`
- **DisplayName**: `Test User`
- **Type**: `UserType.Human`
- **Active**: `true`

This user is created by `ControllerTestBase` and persists across tests that use the same database instance.

### Impact on Tests

Tests that count users or expect an empty database should account for the test user:

```csharp
[Fact]
public async Task GetUsers_ReturnsEmptyArray_WhenNoActiveUsers()
{
    // Arrange
    await SeedDatabase();

    // Act
    var response = await Client.GetAsync("/api/Users");

    // Assert
    response.EnsureSuccessStatusCode();
    var users = await response.Content.ReadFromJsonAsync<UserDto[]>();

    Assert.NotNull(users);
    // Note: Includes the test authentication user
    Assert.Single(users);
    Assert.Equal(TestAuthHandler.DefaultDisplayName, users[0].DisplayName);
}
```

## Testing Different Scenarios

### AI vs Human Users

The default test user is human. To test AI-specific logic:

```csharp
[Fact]
public async Task AssignToAiUser_ShouldPublishMessage()
{
    // Arrange
    await SeedDatabase();
    
    var aiUser = new User
    {
        DisplayName = "AI Agent",
        Type = UserType.AI
    };
    Context.Users.Add(aiUser);
    await Context.SaveChangesAsync();
    
    // Act
    var response = await Client.PutAsJsonAsync(
        $"/api/jobapplications/{applicationId}/assign",
        aiUser.Id
    );
    
    // Assert
    Assert.Equal(HttpStatusCode.NoContent, response.StatusCode);
}
```

### Organization-Scoped Tests

When testing multi-tenant features:

```csharp
[Fact]
public async Task GetJobPostings_ReturnsOnlyOrganizationData()
{
    // Arrange
    await SeedDatabase();
    
    var org1 = new Organization { Name = "Org 1" };
    var org2 = new Organization { Name = "Org 2" };
    Context.Organizations.AddRange(org1, org2);
    await Context.SaveChangesAsync();
    
    // Create data for both organizations
    // ...
    
    // Act - Request should filter to user's organization
    var response = await Client.GetAsync("/api/jobpostings");
    
    // Assert
    // Verify only org1 data is returned
}
```

## Special Test Classes

### JobApplicationAssignmentMessagingTests

This test class doesn't inherit from `ControllerTestBase` because it needs custom configuration for RabbitMQ. It manually configures test authentication:

```csharp
builder.ConfigureServices(services =>
{
    // Add test authentication
    services.RemoveAll(typeof(Microsoft.AspNetCore.Authentication.IAuthenticationService));
    services.AddTestAuthentication();
    
    // Custom RabbitMQ configuration
    // ...
});
```

It also manually seeds the test user in `InitializeAsync()`.

## Best Practices

### 1. Always Call SeedDatabase()

Ensures a clean database state and re-seeds the test user:

```csharp
[Fact]
public async Task MyTest()
{
    // ALWAYS start with this
    await SeedDatabase();
    
    // Your test logic
    // ...
}
```

### 2. Account for Test User

When querying users or counting entities, remember the test user exists:

```csharp
// ❌ Wrong - Will fail
Assert.Empty(users);

// ✅ Correct - Accounts for test user
Assert.Single(users);
Assert.Equal(TestAuthHandler.DefaultDisplayName, users[0].DisplayName);
```

### 3. Use CreateAnonymousClient() for Auth Tests

Don't try to remove authentication from the main client:

```csharp
// ❌ Wrong - Main client is always authenticated
await Client.GetAsync("/api/endpoint"); // Will succeed

// ✅ Correct - Use anonymous client for auth tests
var anonymousClient = CreateAnonymousClient();
var response = await anonymousClient.GetAsync("/api/endpoint");
Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
```

### 4. Clear Context When Needed

After modifying entities, clear the change tracker to get fresh data:

```csharp
Context.ChangeTracker.Clear();
var updatedUser = await Context.Users.FindAsync(userId);
```

## Security Considerations

### What This Tests

✅ **API Logic**: Business logic, data access, validation  
✅ **Authorization Flow**: Authentication required, middleware execution  
✅ **User Context**: ClerkUserMiddleware attaches user correctly  

### What This Doesn't Test

❌ **Real JWT Validation**: No actual token parsing or signature verification  
❌ **Clerk Integration**: No communication with Clerk servers  
❌ **Token Expiration**: Mocked tokens never expire  
❌ **Token Refresh**: No refresh token flow  

These aspects should be tested separately or verified in production monitoring.

## Troubleshooting

### Test Fails with "Unauthorized"

**Symptom**: Test returns 401 when it shouldn't

**Solution**: Ensure the test class either:
1. Inherits from `ControllerTestBase`, OR
2. Manually configures test authentication with `services.AddTestAuthentication()`

### Test Expects Empty Database

**Symptom**: Assertions fail because unexpected user exists

**Solution**: Account for the test user in your assertions:

```csharp
// Change from:
Assert.Empty(users);

// To:
Assert.Single(users);
Assert.Equal(TestAuthHandler.DefaultDisplayName, users[0].DisplayName);
```

### ClerkUserMiddleware Can't Find User

**Symptom**: Tests fail with user not found errors

**Solution**: Ensure `SeedDatabase()` is called to create the test user, or manually seed a user with the correct `ClerkUserId`:

```csharp
var testUser = new User
{
    ClerkUserId = TestAuthHandler.DefaultClerkUserId,
    Email = TestAuthHandler.DefaultEmail,
    DisplayName = TestAuthHandler.DefaultDisplayName,
    Type = UserType.Human,
    Active = true
};
Context.Users.Add(testUser);
await Context.SaveChangesAsync();
```

## Running Tests

```bash
# Run all tests
cd tests/JobTracker.Tests
dotnet test

# Run tests with detailed output
dotnet test --verbosity normal

# Run specific test class
dotnet test --filter "FullyQualifiedName~UsersControllerTests"

# Run specific test method
dotnet test --filter "FullyQualifiedName~UsersControllerTests.GetUsers_ReturnsActiveUsers_WhenUsersExist"
```

## Summary

The test authentication infrastructure provides:
- ✅ **Fast Tests**: No external dependencies or real tokens
- ✅ **Secure**: No test credentials in code
- ✅ **Realistic**: Actual authentication flow executes (minus JWT validation)
- ✅ **Flexible**: Easy to test both authenticated and anonymous scenarios
- ✅ **Maintainable**: Clear patterns for all test scenarios

All controller tests work with authenticated requests by default, making it easy to test the actual business logic without dealing with authentication complexity in every test.
