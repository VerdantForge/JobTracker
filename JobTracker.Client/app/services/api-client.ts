/**
 * Authenticated API client that automatically injects JWT tokens from Clerk
 */
export class ApiClient {
    constructor(private getToken: () => Promise<string | null>) { }

    /**
     * Authenticated fetch wrapper that automatically adds Bearer token
     * @param url The URL to fetch
     * @param options Standard fetch options
     * @returns Response promise
     */
    async fetch(url: string, options: RequestInit = {}): Promise<Response> {
        const token = await this.getToken();

        const headers = new Headers(options.headers);
        if (token) {
            headers.set('Authorization', `Bearer ${token}`);
        }

        return fetch(url, {
            ...options,
            headers,
        });
    }

    /**
     * Helper method for handling JSON responses with error handling
     * @param response The fetch response
     * @returns Parsed JSON data
     */
    async handleJsonResponse<T>(response: Response): Promise<T> {
        if (!response.ok) {
            const errorText = await response.text();
            throw new ApiError(response.status, errorText || 'API request failed');
        }

        if (response.status === 204) {
            return {} as T;
        }

        return response.json();
    }
}

/**
 * Custom error class for API errors
 */
export class ApiError extends Error {
    constructor(public status: number, message: string) {
        super(message);
        this.name = 'ApiError';
    }
}
