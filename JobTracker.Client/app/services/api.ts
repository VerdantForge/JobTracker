import type { JobPosting, Company, CreateJobPostingDto, UpdateJobPostingDto } from '~/types/job';
import type {
    JobApplication,
    CreateJobApplicationDto,
    UpdateJobApplicationDto,
    UpdateApplicationStatusDto,
    AddApplicationNoteDto,
    ScheduleFollowUpDto,
    RecordFollowUpDto,
    ApplicationStatus
} from '~/types/jobApplication';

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
    // Job Postings - these are separate from applications
    async getJobPostings(): Promise<JobPosting[]> {
        const response = await fetch(`${API_BASE_URL}/jobpostings`);
        return handleResponse<JobPosting[]>(response);
    },

    async getJobPosting(id: string): Promise<JobPosting> {
        const response = await fetch(`${API_BASE_URL}/jobpostings/${id}`);
        return handleResponse<JobPosting>(response);
    },

    async createJobPosting(data: CreateJobPostingDto): Promise<JobPosting> {
        const response = await fetch(`${API_BASE_URL}/jobpostings`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        return handleResponse<JobPosting>(response);
    },

    async updateJobPosting(id: string, data: UpdateJobPostingDto): Promise<JobPosting> {
        const response = await fetch(`${API_BASE_URL}/jobpostings/${id}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        return handleResponse<JobPosting>(response);
    },

    async deleteJobPosting(id: string): Promise<void> {
        const response = await fetch(`${API_BASE_URL}/jobpostings/${id}`, {
            method: 'DELETE',
        });
        await handleResponse<void>(response);
    },

    // Job Applications - these have statuses and are what we track on the kanban
    async getJobApplications(): Promise<JobApplication[]> {
        const response = await fetch(`${API_BASE_URL}/jobapplications`);
        return handleResponse<JobApplication[]>(response);
    },

    async getJobApplication(id: string): Promise<JobApplication> {
        const response = await fetch(`${API_BASE_URL}/jobapplications/${id}`);
        return handleResponse<JobApplication>(response);
    },

    async createJobApplication(data: CreateJobApplicationDto): Promise<JobApplication> {
        const response = await fetch(`${API_BASE_URL}/jobapplications`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        return handleResponse<JobApplication>(response);
    },

    async updateJobApplication(id: string, data: UpdateJobApplicationDto): Promise<JobApplication> {
        const response = await fetch(`${API_BASE_URL}/jobapplications/${id}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        return handleResponse<JobApplication>(response);
    },

    async updateApplicationStatus(id: string, data: UpdateApplicationStatusDto): Promise<JobApplication> {
        const response = await fetch(`${API_BASE_URL}/jobapplications/${id}/status`, {
            method: 'PATCH',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        return handleResponse<JobApplication>(response);
    },

    async addApplicationNote(id: string, data: AddApplicationNoteDto): Promise<JobApplication> {
        const response = await fetch(`${API_BASE_URL}/jobapplications/${id}/notes`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        return handleResponse<JobApplication>(response);
    },

    async scheduleFollowUp(id: string, data: ScheduleFollowUpDto): Promise<JobApplication> {
        const response = await fetch(`${API_BASE_URL}/jobapplications/${id}/follow-up/schedule`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        return handleResponse<JobApplication>(response);
    },

    async recordFollowUp(id: string, data: RecordFollowUpDto): Promise<JobApplication> {
        const response = await fetch(`${API_BASE_URL}/jobapplications/${id}/follow-up/record`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        return handleResponse<JobApplication>(response);
    },

    async deleteJobApplication(id: string): Promise<void> {
        const response = await fetch(`${API_BASE_URL}/jobapplications/${id}`, {
            method: 'DELETE',
        });
        await handleResponse<void>(response);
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

// Helper function to update application status
export async function updateApplicationStatus(applicationId: string, newStatus: ApplicationStatus): Promise<JobApplication> {
    return jobApi.updateApplicationStatus(applicationId, { status: newStatus });
}
