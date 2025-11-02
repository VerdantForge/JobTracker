import { createContext, useContext, type ReactNode } from 'react';
import { useAuth } from '@clerk/react-router';
import { ApiClient } from '~/services/api-client';

/**
 * Context for providing authenticated API client throughout the app
 */
const ApiContext = createContext<ApiClient | null>(null);

/**
 * Provider component that creates and provides an authenticated API client
 */
export function ApiProvider({ children }: { children: ReactNode }) {
    const { getToken } = useAuth();

    // Create API client with Clerk's token getter
    const apiClient = new ApiClient(() => getToken());

    return (
        <ApiContext.Provider value={apiClient}>
            {children}
        </ApiContext.Provider>
    );
}

/**
 * Hook to access the authenticated API client
 * @throws Error if used outside ApiProvider
 */
export function useApi(): ApiClient {
    const context = useContext(ApiContext);
    if (!context) {
        throw new Error('useApi must be used within ApiProvider');
    }
    return context;
}
