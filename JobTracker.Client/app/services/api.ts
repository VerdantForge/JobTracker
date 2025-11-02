import type { JobPosting, Company, CreateJobPostingDto, UpdateJobPostingDto } from '~/types/job';
import type {
    JobApplication,
    CreateJobApplicationDto,
    UpdateJobApplicationDto,
    UpdateApplicationStatusDto,
    AddApplicationNoteDto,
    ScheduleFollowUpDto,
    RecordFollowUpDto,
    ApplicationStatus,
    User
} from '~/types/jobApplication';
import type { Resume } from '~/types/resume';
import { ApiClient, ApiError } from './api-client';

// Backend User DTOs
export interface UserDto {
    id: string;
    displayName: string;
    type: UserType;
    active: boolean;
    userDescription?: string;
    createdAt: string;
    updatedAt: string;
    archivedAt?: string;
}

export interface CreateUserDto {
    displayName: string;
    type?: UserType;
    active?: boolean;
    userDescription?: string;
}

export interface UpdateUserDto {
    displayName?: string;
    type?: UserType;
    active?: boolean;
    userDescription?: string;
}

export enum UserType {
    Human = 0,
    Bot = 1
}

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5138/api';

export const jobApi = {
    // Job Postings - these are separate from applications
    async getJobPostings(apiClient: ApiClient): Promise<JobPosting[]> {
        const response = await apiClient.fetch(`${API_BASE_URL}/jobpostings`);
        return apiClient.handleJsonResponse<JobPosting[]>(response);
    },

    async getJobPosting(apiClient: ApiClient, id: string): Promise<JobPosting> {
        const response = await apiClient.fetch(`${API_BASE_URL}/jobpostings/${id}`);
        return apiClient.handleJsonResponse<JobPosting>(response);
    },

    async createJobPosting(apiClient: ApiClient, data: CreateJobPostingDto): Promise<JobPosting> {
        const response = await apiClient.fetch(`${API_BASE_URL}/jobpostings`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        return apiClient.handleJsonResponse<JobPosting>(response);
    },

    async updateJobPosting(apiClient: ApiClient, id: string, data: UpdateJobPostingDto): Promise<JobPosting> {
        const response = await apiClient.fetch(`${API_BASE_URL}/jobpostings/${id}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        return apiClient.handleJsonResponse<JobPosting>(response);
    },

    async deleteJobPosting(apiClient: ApiClient, id: string): Promise<void> {
        const response = await apiClient.fetch(`${API_BASE_URL}/jobpostings/${id}`, {
            method: 'DELETE',
        });
        await apiClient.handleJsonResponse<void>(response);
    },

    // Job Applications - these have statuses and are what we track on the kanban
    async getJobApplications(apiClient: ApiClient): Promise<JobApplication[]> {
        const response = await apiClient.fetch(`${API_BASE_URL}/jobapplications`);
        return apiClient.handleJsonResponse<JobApplication[]>(response);
    },

    async getJobApplication(apiClient: ApiClient, id: string): Promise<JobApplication> {
        const response = await apiClient.fetch(`${API_BASE_URL}/jobapplications/${id}`);
        return apiClient.handleJsonResponse<JobApplication>(response);
    },

    async createJobApplication(apiClient: ApiClient, data: CreateJobApplicationDto): Promise<JobApplication> {
        const response = await apiClient.fetch(`${API_BASE_URL}/jobapplications`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        return apiClient.handleJsonResponse<JobApplication>(response);
    },

    async updateJobApplication(apiClient: ApiClient, id: string, data: UpdateJobApplicationDto): Promise<JobApplication> {
        const response = await apiClient.fetch(`${API_BASE_URL}/jobapplications/${id}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        return apiClient.handleJsonResponse<JobApplication>(response);
    },

    async updateApplicationStatus(apiClient: ApiClient, id: string, data: UpdateApplicationStatusDto): Promise<JobApplication> {
        const response = await apiClient.fetch(`${API_BASE_URL}/jobapplications/${id}/status`, {
            method: 'PATCH',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        return apiClient.handleJsonResponse<JobApplication>(response);
    },

    async addApplicationNote(apiClient: ApiClient, id: string, data: AddApplicationNoteDto): Promise<JobApplication> {
        const response = await apiClient.fetch(`${API_BASE_URL}/jobapplications/${id}/notes`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        return apiClient.handleJsonResponse<JobApplication>(response);
    },

    async scheduleFollowUp(apiClient: ApiClient, id: string, data: ScheduleFollowUpDto): Promise<JobApplication> {
        const response = await apiClient.fetch(`${API_BASE_URL}/jobapplications/${id}/follow-up/schedule`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        return apiClient.handleJsonResponse<JobApplication>(response);
    },

    async recordFollowUp(apiClient: ApiClient, id: string, data: RecordFollowUpDto): Promise<JobApplication> {
        const response = await apiClient.fetch(`${API_BASE_URL}/jobapplications/${id}/follow-up/record`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        return apiClient.handleJsonResponse<JobApplication>(response);
    },

    async deleteJobApplication(apiClient: ApiClient, id: string): Promise<void> {
        const response = await apiClient.fetch(`${API_BASE_URL}/jobapplications/${id}`, {
            method: 'DELETE',
        });
        await apiClient.handleJsonResponse<void>(response);
    },

    async assignJobApplication(apiClient: ApiClient, id: string, assignedToUserId: string | null): Promise<void> {
        const response = await apiClient.fetch(`${API_BASE_URL}/jobapplications/${id}/assign`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(assignedToUserId),
        });
        await apiClient.handleJsonResponse<void>(response);
    },

    // Companies
    async getCompanies(apiClient: ApiClient): Promise<Company[]> {
        const response = await apiClient.fetch(`${API_BASE_URL}/companies`);
        return apiClient.handleJsonResponse<Company[]>(response);
    },

    async getCompany(apiClient: ApiClient, id: string): Promise<Company> {
        const response = await apiClient.fetch(`${API_BASE_URL}/companies/${id}`);
        return apiClient.handleJsonResponse<Company>(response);
    },

    async createCompany(apiClient: ApiClient, data: { name: string; description?: string; location?: string; employeeCount?: number }): Promise<Company> {
        const response = await apiClient.fetch(`${API_BASE_URL}/companies`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        return apiClient.handleJsonResponse<Company>(response);
    },

    // Users
    async getUsers(apiClient: ApiClient): Promise<UserDto[]> {
        const response = await apiClient.fetch(`${API_BASE_URL}/users`);
        return apiClient.handleJsonResponse<UserDto[]>(response);
    },

    async getUser(apiClient: ApiClient, id: string): Promise<UserDto> {
        const response = await apiClient.fetch(`${API_BASE_URL}/users/${id}`);
        return apiClient.handleJsonResponse<UserDto>(response);
    },

    async createUser(apiClient: ApiClient, data: CreateUserDto): Promise<UserDto> {
        const response = await apiClient.fetch(`${API_BASE_URL}/users`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        return apiClient.handleJsonResponse<UserDto>(response);
    },

    async updateUser(apiClient: ApiClient, id: string, data: UpdateUserDto): Promise<void> {
        const response = await apiClient.fetch(`${API_BASE_URL}/users/${id}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        await apiClient.handleJsonResponse<void>(response);
    },

    async deleteUser(apiClient: ApiClient, id: string): Promise<void> {
        const response = await apiClient.fetch(`${API_BASE_URL}/users/${id}`, {
            method: 'DELETE',
        });
        await apiClient.handleJsonResponse<void>(response);
    },

    // Organizations
    async getOrganizations(apiClient: ApiClient): Promise<Array<{ id: string; name: string }>> {
        const response = await apiClient.fetch(`${API_BASE_URL}/organizations`);
        return apiClient.handleJsonResponse<Array<{ id: string; name: string }>>(response);
    },
};

// Helper function to convert backend UserDto to frontend User type
function convertUserDtoToUser(userDto: UserDto): User {
    // Parse displayName to extract firstName and lastName
    const nameParts = userDto.displayName.split(' ');
    const firstName = nameParts[0] || '';
    const lastName = nameParts.slice(1).join(' ') || '';

    return {
        id: userDto.id,
        organizationId: '00000000-0000-0000-0000-000000000001', // Default org ID
        email: `${firstName.toLowerCase()}.${lastName.toLowerCase()}@example.com`, // Generate email from name
        firstName,
        lastName,
        role: 1, // UserRole.User
        isActive: userDto.active,
        externalIds: [],
        createdAt: userDto.createdAt,
        updatedAt: userDto.updatedAt,
        archivedAt: userDto.archivedAt
    };
}

// Helper function to get users in frontend User format
export async function getUsers(apiClient: ApiClient): Promise<User[]> {
    const userDtos = await jobApi.getUsers(apiClient);
    return userDtos.map(convertUserDtoToUser);
}

// Helper function to create user with frontend User format
export async function createUser(apiClient: ApiClient, firstName: string, lastName: string, email: string): Promise<User> {
    const displayName = `${firstName} ${lastName}`;
    const userDto = await jobApi.createUser(apiClient, { displayName, type: UserType.Human, active: true });
    return convertUserDtoToUser(userDto);
}

// Helper function to update application status
export async function updateApplicationStatus(apiClient: ApiClient, applicationId: string, newStatus: ApplicationStatus): Promise<JobApplication> {
    return jobApi.updateApplicationStatus(apiClient, applicationId, { status: newStatus });
}

// Resume API
export const resumeApi = {
    async uploadResume(apiClient: ApiClient, userId: string, organizationId: string, file: File, setAsDefault: boolean): Promise<Resume> {
        const formData = new FormData();
        formData.append('userId', userId);
        formData.append('organizationId', organizationId);
        formData.append('setAsDefault', setAsDefault.toString());
        formData.append('file', file);

        const response = await apiClient.fetch(`${API_BASE_URL}/resumes/upload`, {
            method: 'POST',
            body: formData,
        });
        return apiClient.handleJsonResponse<Resume>(response);
    },

    async getUserResumes(apiClient: ApiClient, userId: string, organizationId: string): Promise<Resume[]> {
        const response = await apiClient.fetch(
            `${API_BASE_URL}/resumes/user/${userId}?organizationId=${organizationId}`
        );
        return apiClient.handleJsonResponse<Resume[]>(response);
    },

    async getResumeMetadata(apiClient: ApiClient, id: string): Promise<Resume> {
        const response = await apiClient.fetch(`${API_BASE_URL}/resumes/${id}`);
        return apiClient.handleJsonResponse<Resume>(response);
    },

    async downloadResume(apiClient: ApiClient, id: string, fileName: string): Promise<void> {
        const response = await apiClient.fetch(`${API_BASE_URL}/resumes/${id}/download`);
        if (!response.ok) {
            throw new ApiError(response.status, 'Failed to download resume');
        }

        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = fileName;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
    },

    async setDefaultResume(apiClient: ApiClient, id: string): Promise<Resume> {
        const response = await apiClient.fetch(`${API_BASE_URL}/resumes/${id}/set-default`, {
            method: 'PATCH',
        });
        return apiClient.handleJsonResponse<Resume>(response);
    },

    async deleteResume(apiClient: ApiClient, id: string): Promise<void> {
        const response = await apiClient.fetch(`${API_BASE_URL}/resumes/${id}`, {
            method: 'DELETE',
        });
        await apiClient.handleJsonResponse<void>(response);
    },
};
