# Clerk Authentication Integration

This document describes the Clerk authentication integration implemented in the JobTracker frontend.

## Overview

Clerk has been integrated to provide secure user authentication and session management for the JobTracker application. All main routes are protected, requiring users to sign in before accessing the application.

## What Was Implemented

### 1. Package Installation

**Dependency Added:**
```json
"@clerk/react-router": "^1.4.0"
```

### 2. Environment Configuration

**Environment Variables:**
```bash
# .env
VITE_CLERK_PUBLISHABLE_KEY=pk_test_your-key-here
```

The publishable key is loaded from environment variables and used to initialize Clerk.

### 3. Application Setup

**File: `app/root.tsx`**
- Wrapped the application with `ClerkProvider`
- Provides authentication context to all components
- Enables use of Clerk hooks throughout the app

```tsx
<ClerkProvider publishableKey={import.meta.env.VITE_CLERK_PUBLISHABLE_KEY}>
  <Navbar />
  <Outlet />
</ClerkProvider>
```

### 4. SSO Callback Routes

**Files: `app/routes/sign-in.$.tsx` and `app/routes/sign-up.$.tsx`**
- Catch-all routes that handle OAuth callback redirects
- Required for Google, GitHub, and other social login providers
- Uses Clerk's `<AuthenticateWithRedirectCallback>` component
- Automatically processes the OAuth callback and redirects appropriately

**Routes Configuration (`app/routes.ts`):**
```typescript
route("/sign-in/*", "routes/sign-in.$.tsx"),
route("/sign-up/*", "routes/sign-up.$.tsx")
```

These routes handle URLs like:
- `/sign-in/sso-callback` (OAuth sign-in completion)
- `/sign-up/sso-callback` (OAuth sign-up completion)

### 5. UI Components

#### Navbar (`app/components/Navbar.tsx`)
- **Signed Out**: Displays "Sign In" button that triggers modal
- **Signed In**: Displays `UserButton` component with avatar and account menu
- Automatic state management via Clerk's `<SignedIn>` and `<SignedOut>` components

#### Authentication Pages
- **`app/routes/sign-in.tsx`**: Dedicated sign-in page with Clerk's `<SignIn>` component
- **`app/routes/sign-up.tsx`**: Dedicated sign-up page with Clerk's `<SignUp>` component
- Both pages include welcoming UI and proper navigation between sign-in/sign-up

### 6. Route Protection

**Component: `app/components/ProtectedRoute.tsx`**
```tsx
export function ProtectedRoute({ children }: ProtectedRouteProps) {
    return (
        <>
            <SignedIn>{children}</SignedIn>
            <SignedOut>
                <Navigate to="/sign-in" replace />
            </SignedOut>
        </>
    );
}
```

**Protected Routes:**
- `/` (Dashboard/Home)
- `/job-postings`
- `/profile`

All protected routes automatically redirect unauthenticated users to `/sign-in`.

## How to Use

### Development

1. **Ensure environment is configured:**
   ```bash
   # Verify .env file exists with Clerk key
   cat .env | grep VITE_CLERK_PUBLISHABLE_KEY
   ```

2. **Start the development server:**
   ```bash
   npm run dev
   ```

3. **Access the application:**
   - Navigate to `http://localhost:5173/`
   - You'll be redirected to `/sign-in` if not authenticated

### Authentication Flow

1. **Sign Up**: Visit `/sign-up` or click "Sign up" from sign-in page
2. **Sign In**: Use email/password or configured social providers
3. **Authenticated Access**: After signing in, access all protected routes
4. **Sign Out**: Click user avatar > Sign out

## Available Clerk Hooks

You can use these Clerk hooks in any component:

```tsx
import { useUser, useAuth, useClerk } from "@clerk/react-router";

// Get current user information
const { user, isLoaded, isSignedIn } = useUser();

// Get authentication state and methods
const { signOut, userId } = useAuth();

// Access Clerk instance
const clerk = useClerk();
```

## Session Management

- **Automatic**: Clerk handles session tokens and refresh automatically
- **Persistent**: Sessions persist across page refreshes
- **Secure**: Tokens are stored securely and managed by Clerk

## Testing Checklist

- [ ] Navigate to homepage → redirects to sign-in when not authenticated
- [ ] Sign up with email and password
- [ ] Sign in with email and password
- [ ] Test social login providers (if configured)
- [ ] Verify user avatar appears in navbar after sign-in
- [ ] Refresh page → should stay signed in
- [ ] Access protected routes → should work when authenticated
- [ ] Sign out → redirects to sign-in
- [ ] Try accessing protected routes after sign out → redirects to sign-in

## Next Steps: Backend Integration

### Phase 2: Protect .NET API

To complete the authentication flow:

1. **Install Clerk .NET SDK** in the JobTracker API project
2. **Add JWT validation middleware** to verify Clerk session tokens
3. **Map Clerk user IDs** to your User entity in the database
4. **Update API client** to include authentication tokens in requests
5. **Implement organization-based authorization** using Clerk's organization features

### Key Backend Tasks

- Configure Clerk secret key in API
- Add JWT Bearer authentication middleware
- Create user synchronization logic (Clerk user → JobTracker User)
- Protect API endpoints with `[Authorize]` attribute
- Handle user creation/updates via Clerk webhooks

## Troubleshooting

### OAuth callback returns 404 error
**Problem**: After signing in with Google or other OAuth providers, you see a 404 error on the callback URL (e.g., `/sign-in/sso-callback`).

**Solution**: Ensure the SSO callback routes are properly configured:
1. Verify `app/routes/sign-in.$.tsx` and `app/routes/sign-up.$.tsx` exist
2. Check that `app/routes.ts` includes the catch-all routes:
   ```typescript
   route("/sign-in/*", "routes/sign-in.$.tsx"),
   route("/sign-up/*", "routes/sign-up.$.tsx")
   ```
3. Restart the development server after adding these routes

### "Permission denied" errors in WSL
Run commands directly in WSL terminal, not from Windows:
```bash
chmod +x node_modules/.bin/*
```

### "Cannot find module @rollup/rollup-linux-x64-gnu"
Clean reinstall npm packages in WSL:
```bash
rm -rf node_modules package-lock.json
npm install
```

### Environment variables not loading
Ensure `.env` file is in `JobTracker.Client/` directory and variable names start with `VITE_`

### Clerk components not rendering
1. Verify `VITE_CLERK_PUBLISHABLE_KEY` is set in `.env`
2. Ensure `ClerkProvider` wraps your app in `root.tsx`
3. Check browser console for any Clerk-related errors

## Resources

- [Clerk React Router Documentation](https://clerk.com/docs/references/react-router/overview)
- [Clerk Dashboard](https://dashboard.clerk.com/)
- [Clerk Components](https://clerk.com/docs/components/overview)
- [Authentication Patterns](https://clerk.com/docs/authentication/overview)
