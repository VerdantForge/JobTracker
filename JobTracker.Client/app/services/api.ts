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

// Backend User DTOs
export interface UserDto {
    id: string;
    displayName: string;
    type: UserType;
    active: boolean;
    userDescription?: string;
    fullName?: string;
    email?: string;
    phone?: string;
    mailingAddress?: string;
    nationalities?: string;
    vehicleLicences?: string;
    createdAt: string;
    updatedAt: string;
    archivedAt?: string;
}

export interface CreateUserDto {
    displayName: string;
    type?: UserType;
    active?: boolean;
    userDescription?: string;
    fullName?: string;
    email?: string;
    phone?: string;
    mailingAddress?: string;
    nationalities?: string;
    vehicleLicences?: string;
}

export interface UpdateUserDto {
    displayName?: string;
    type?: UserType;
    active?: boolean;
    userDescription?: string;
    fullName?: string;
    email?: string;
    phone?: string;
    mailingAddress?: string;
    nationalities?: string;
    vehicleLicences?: string;
}

export enum UserType {
    Human = 0,
    Bot = 1
}

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5138/api';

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

    async assignJobApplication(id: string, assignedToUserId: string | null): Promise<void> {
        const response = await fetch(`${API_BASE_URL}/jobapplications/${id}/assign`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(assignedToUserId),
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

    // Users
    async getUsers(): Promise<UserDto[]> {
        const response = await fetch(`${API_BASE_URL}/users`);
        return handleResponse<UserDto[]>(response);
    },

    async getUser(id: string): Promise<UserDto> {
        const response = await fetch(`${API_BASE_URL}/users/${id}`);
        return handleResponse<UserDto>(response);
    },

    async createUser(data: CreateUserDto): Promise<UserDto> {
        const response = await fetch(`${API_BASE_URL}/users`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        return handleResponse<UserDto>(response);
    },

    async updateUser(id: string, data: UpdateUserDto): Promise<void> {
        const response = await fetch(`${API_BASE_URL}/users/${id}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data),
        });
        await handleResponse<void>(response);
    },

    async deleteUser(id: string): Promise<void> {
        const response = await fetch(`${API_BASE_URL}/users/${id}`, {
            method: 'DELETE',
        });
        await handleResponse<void>(response);
    },

    // Organizations
    async getOrganizations(): Promise<Array<{ id: string; name: string }>> {
        const response = await fetch(`${API_BASE_URL}/organizations`);
        return handleResponse<Array<{ id: string; name: string }>>(response);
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
export async function getUsers(): Promise<User[]> {
    const userDtos = await jobApi.getUsers();
    return userDtos.map(convertUserDtoToUser);
}

// Helper function to create user with frontend User format
export async function createUser(firstName: string, lastName: string, email: string): Promise<User> {
    const displayName = `${firstName} ${lastName}`;
    const userDto = await jobApi.createUser({ displayName, type: UserType.Human, active: true });
    return convertUserDtoToUser(userDto);
}

// Helper function to update application status
export async function updateApplicationStatus(applicationId: string, newStatus: ApplicationStatus): Promise<JobApplication> {
    return jobApi.updateApplicationStatus(applicationId, { status: newStatus });
}

// Resume API
export const resumeApi = {
    async uploadResume(userId: string, organizationId: string, file: File, setAsDefault: boolean): Promise<Resume> {
        const formData = new FormData();
        formData.append('userId', userId);
        formData.append('organizationId', organizationId);
        formData.append('setAsDefault', setAsDefault.toString());
        formData.append('file', file);

        const response = await fetch(`${API_BASE_URL}/resumes/upload`, {
            method: 'POST',
            body: formData,
        });
        return handleResponse<Resume>(response);
    },

    async getUserResumes(userId: string, organizationId: string): Promise<Resume[]> {
        const response = await fetch(
            `${API_BASE_URL}/resumes/user/${userId}?organizationId=${organizationId}`
        );
        return handleResponse<Resume[]>(response);
    },

    async getResumeMetadata(id: string): Promise<Resume> {
        const response = await fetch(`${API_BASE_URL}/resumes/${id}`);
        return handleResponse<Resume>(response);
    },

    async downloadResume(id: string, fileName: string): Promise<void> {
        const response = await fetch(`${API_BASE_URL}/resumes/${id}/download`);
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

    async setDefaultResume(id: string): Promise<Resume> {
        const response = await fetch(`${API_BASE_URL}/resumes/${id}/set-default`, {
            method: 'PATCH',
        });
        return handleResponse<Resume>(response);
    },

    async deleteResume(id: string): Promise<void> {
        const response = await fetch(`${API_BASE_URL}/resumes/${id}`, {
            method: 'DELETE',
        });
        await handleResponse<void>(response);
    },
};
