# Frontend Token Authentication Implementation

This document describes how JWT tokens from Clerk are automatically passed to the JobTracker API.

## Overview

The frontend now automatically includes Clerk JWT tokens in all API requests via a centralized authentication context. This enables seamless authentication between the React client and the .NET backend.

## Architecture

```
┌─────────────────┐
│   ClerkProvider │  ← Manages authentication state
└────────┬────────┘
         │
┌────────▼────────┐
│   ApiProvider   │  ← Creates authenticated API client
└────────┬────────┘
         │
┌────────▼────────┐
│  Components     │  ← Use useApi() hook
└─────────────────┘
```

## Implementation Components

### 1. API Client (`app/services/api-client.ts`)

Wraps the native `fetch` function to automatically inject Bearer tokens:

```typescript
export class ApiClient {
    async fetch(url: string, options: RequestInit = {}) {
        const token = await this.getToken();
        
        const headers = new Headers(options.headers);
        if (token) {
            headers.set('Authorization', `Bearer ${token}`);
        }
        
        return fetch(url, { ...options, headers });
    }
}
```

**Key Features:**
- Automatic token injection
- Uses Clerk's `getToken()` method
- Handles token refresh automatically
- Type-safe response handling

### 2. API Context (`app/contexts/ApiContext.tsx`)

Provides the authenticated API client throughout the app:

```typescript
export function ApiProvider({ children }: { children: ReactNode }) {
    const { getToken } = useAuth();
    const apiClient = new ApiClient(() => getToken());
    
    return (
        <ApiContext.Provider value={apiClient}>
            {children}
        </ApiContext.Provider>
    );
}

export function useApi(): ApiClient {
    const context = useContext(ApiContext);
    if (!context) {
        throw new Error('useApi must be used within ApiProvider');
    }
    return context;
}
```

### 3. Root Integration (`app/root.tsx`)

The API provider wraps the entire application:

```typescript
<ClerkProvider publishableKey={...}>
    <ApiProvider>
        <Navbar />
        <Outlet />
    </ApiProvider>
</ClerkProvider>
```

### 4. Updated API Service (`app/services/api.ts`)

All API methods now accept an `ApiClient` as the first parameter:

```typescript
export const jobApi = {
    async getJobPostings(apiClient: ApiClient): Promise<JobPosting[]> {
        const response = await apiClient.fetch(`${API_BASE_URL}/jobpostings`);
        return apiClient.handleJsonResponse<JobPosting[]>(response);
    },
    
    async createJobApplication(apiClient: ApiClient, data: CreateJobApplicationDto) {
        const response = await apiClient.fetch(`${API_BASE_URL}/jobapplications`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data),
        });
        return apiClient.handleJsonResponse<JobApplication>(response);
    },
    // ... more methods
};
```

## Usage in Components

### Basic Pattern

```typescript
import { useApi } from '~/contexts/ApiContext';
import { jobApi } from '~/services/api';

function MyComponent() {
    const apiClient = useApi();
    const [data, setData] = useState([]);
    
    useEffect(() => {
        const loadData = async () => {
            const result = await jobApi.getJobPostings(apiClient);
            setData(result);
        };
        loadData();
    }, []);
    
    return <div>{/* render data */}</div>;
}
```

### Example: ApplicationKanbanBoard

```typescript
export const ApplicationKanbanBoard = forwardRef((props, ref) => {
    const apiClient = useApi();
    
    const loadApplications = async () => {
        const applicationsData = await jobApi.getJobApplications(apiClient);
        setApplications(applicationsData);
    };
    
    const handleDragEnd = async (event: DragEndEvent) => {
        // Update status with authentication
        await updateApplicationStatus(apiClient, applicationId, newStatus);
    };
    
    // ...
});
```

## Migration Guide for Remaining Components

The following components still need to be updated to use the authenticated API client:

### Components to Update:
- ✅ `ApplicationKanbanBoard.tsx` - **DONE**
- ✅ `UserSelector.tsx` - **DONE**
- ✅ `routes/job-postings.tsx` - **DONE**
- ⏳ `AddJobDialog.tsx`
- ⏳ `ApplicationDetailsDialog.tsx`
- ⏳ `CreateApplicationDialog.tsx`
- ⏳ `JobDetailsDialog.tsx`
- ⏳ `KanbanBoard.tsx`
- ⏳ `OrganizationSelector.tsx`
- ⏳ `ResumeCard.tsx`
- ⏳ `ResumeUploadDialog.tsx`
- ⏳ `routes/profile.tsx`

### Migration Steps for Each Component:

1. **Add Import:**
   ```typescript
   import { useApi } from '~/contexts/ApiContext';
   ```

2. **Get API Client:**
   ```typescript
   const apiClient = useApi();
   ```

3. **Update API Calls:**
   ```typescript
   // Before:
   const data = await jobApi.getJobPostings();
   
   // After:
   const data = await jobApi.getJobPostings(apiClient);
   ```

4. **Pass to Helper Functions:**
   ```typescript
   // Before:
   await updateApplicationStatus(applicationId, newStatus);
   
   // After:
   await updateApplicationStatus(apiClient, applicationId, newStatus);
   ```

## Authentication Flow

### 1. User Signs In
```
User → Clerk Sign-In → JWT Token Generated → Stored by Clerk
```

### 2. Component Loads
```
Component → useApi() → Get ApiClient → Contains getToken() reference
```

### 3. API Request
```
API Call → ApiClient.fetch() → await getToken() → Add Bearer Header → Send Request
```

### 4. Backend Validates
```
Request → JWT Middleware → Validate Token → Extract User Info → Process Request
```

## Error Handling

### 401 Unauthorized
When a token is invalid or expired:

```typescript
try {
    const data = await jobApi.getJobApplications(apiClient);
} catch (error) {
    if (error instanceof ApiError && error.status === 401) {
        // Token expired - Clerk will automatically refresh
        // Or redirect to sign-in if session is truly invalid
    }
}
```

### Network Errors
```typescript
try {
    const data = await jobApi.getJobApplications(apiClient);
} catch (error) {
    console.error('API Error:', error.message);
    // Show user-friendly error message
}
```

## Testing

### Manual Testing Checklist

1. **Sign In:**
   - Navigate to application
   - Sign in with Clerk
   - Verify redirect to dashboard

2. **Authenticated Requests:**
   - Load job postings (should see data)
   - Load applications kanban (should see data)
   - Create a new application (should succeed)

3. **Token Inspection:**
   - Open browser DevTools → Network tab
   - Make an API request
   - Check request headers for `Authorization: Bearer <token>`

4. **Session Expiry:**
   - Wait for token to expire (default: 1 hour)
   - Make another request
   - Verify Clerk refreshes token automatically

### Debugging

```typescript
// Log the token (development only!)
const apiClient = useApi();
const token = await apiClient.getToken();
console.log('Token:', token?.substring(0, 20) + '...');
```

## Security Considerations

✅ **Implemented:**
- Tokens in Authorization header (not URL)
- HTTPS for production traffic (configured in backend)
- Automatic token refresh by Clerk
- Secure token storage by Clerk

⚠️ **Future Enhancements:**
- Rate limiting on API
- Token revocation handling
- Webhook-based user sync
- Organization-level authorization

## Benefits

1. **Automatic Token Management:**
   - No manual token handling in components
   - Clerk manages refresh automatically

2. **Type Safety:**
   - TypeScript ensures correct parameter order
   - Compile-time errors if ApiClient missing

3. **Centralized Logic:**
   - Single source of truth for authentication
   - Easy to add global error handling

4. **Developer Experience:**
   - Simple `useApi()` hook
   - Consistent pattern across codebase
   - Clear error messages

## Troubleshooting

### Error: "useApi must be used within ApiProvider"
**Cause:** Component is outside of ApiProvider
**Solution:** Ensure component is rendered within the app's route tree

### Error: "getToken is not a function"
**Cause:** ApiProvider rendered outside ClerkProvider
**Solution:** Verify provider order in `root.tsx`

### API returns 401 even when signed in
**Cause:** Backend configuration issue
**Solution:** 
1. Check backend Clerk configuration
2. Verify JWT validation settings
3. Check CORS configuration

### Token appears to be null
**Cause:** User not fully authenticated
**Solution:**
1. Ensure user is signed in
2. Check Clerk session state
3. Verify network connectivity to Clerk

## Next Steps

1. Update remaining components (11 components)
2. Add global 401 error handling
3. Implement token refresh monitoring
4. Add comprehensive error boundaries
5. Update E2E tests for authentication

## Resources

- [Clerk React Documentation](https://clerk.com/docs/references/react-router/overview)
- [JWT Bearer Authentication](https://jwt.io/introduction)
- [Backend Authentication README](../JobTracker/README_CLERK_BACKEND.md)
