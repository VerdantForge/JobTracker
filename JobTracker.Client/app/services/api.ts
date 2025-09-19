import type { JobPosting, Company, CreateJobPostingDto, UpdateJobPostingDto } from '~/types/job';
import { JobStatus } from '~/types/job';

const API_BASE_URL = 'http://localhost:5138/api';

class ApiError extends Error {
    constructor(public status: number, message: string) {
        super(message);
        this.name = 'ApiError';
    }
}

async function handleResponse<T>(response: Response): Promise<T> {
    if (!response.ok) {
        const errorText = await response.text();
        throw new ApiError(response.status, errorText || 'API request failed');
    }

    if (response.status === 204) {
        return {} as T;
    }

    return response.json();
}

export const jobApi = {
    // Job Postings
    async getJobPostings(): Promise<JobPosting[]> {
        const response = await fetch(`${API_BASE_URL}/jobpostings`);
        const jobs = await handleResponse<JobPosting[]>(response);

        // Add default status for kanban board - in a real app this would be stored in the backend
        return jobs.map(job => ({
            ...job,
            status: getJobStatusFromStorage(job.id) || JobStatus.ToApply
        }));
    },

    async getJobPosting(id: string): Promise<JobPosting> {
        const response = await fetch(`${API_BASE_URL}/jobpostings/${id}`);
        const job = await handleResponse<JobPosting>(response);

        return {
            ...job,
            status: getJobStatusFromStorage(job.id) || JobStatus.ToApply
        };
    },

    async createJobPosting(data: CreateJobPostingDto): Promise<JobPosting> {
        const response = await fetch(`${API_BASE_URL}/jobpostings`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        const job = await handleResponse<JobPosting>(response);

        return {
            ...job,
            status: JobStatus.ToApply
        };
    },

    async updateJobPosting(id: string, data: UpdateJobPostingDto): Promise<JobPosting> {
        const response = await fetch(`${API_BASE_URL}/jobpostings/${id}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        const job = await handleResponse<JobPosting>(response);

        return {
            ...job,
            status: getJobStatusFromStorage(job.id) || JobStatus.ToApply
        };
    },

    async deleteJobPosting(id: string): Promise<void> {
        const response = await fetch(`${API_BASE_URL}/jobpostings/${id}`, {
            method: 'DELETE',
        });
        await handleResponse<void>(response);
        removeJobStatusFromStorage(id);
    },

    // Companies
    async getCompanies(): Promise<Company[]> {
        const response = await fetch(`${API_BASE_URL}/companies`);
        return handleResponse<Company[]>(response);
    },

    async getCompany(id: string): Promise<Company> {
        const response = await fetch(`${API_BASE_URL}/companies/${id}`);
        return handleResponse<Company>(response);
    },

    async createCompany(data: { name: string; description?: string; location?: string; employeeCount?: number }): Promise<Company> {
        const response = await fetch(`${API_BASE_URL}/companies`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        return handleResponse<Company>(response);
    },
};

// Local storage helpers for job status (in a real app, this would be stored in the backend)
function getJobStatusFromStorage(jobId: string): JobStatus | null {
    try {
        const stored = localStorage.getItem(`job-status-${jobId}`);
        if (stored && Object.values(JobStatus).includes(stored as JobStatus)) {
            return stored as JobStatus;
        }
        return null;
    } catch {
        return null;
    }
}

export function setJobStatusInStorage(jobId: string, status: JobStatus): void {
    try {
        localStorage.setItem(`job-status-${jobId}`, status);
    } catch {
        // Handle localStorage errors gracefully
    }
}

function removeJobStatusFromStorage(jobId: string): void {
    try {
        localStorage.removeItem(`job-status-${jobId}`);
    } catch {
        // Handle localStorage errors gracefully
    }
}

export function updateJobStatus(jobId: string, newStatus: JobStatus): void {
    setJobStatusInStorage(jobId, newStatus);
}
