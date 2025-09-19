export interface JobApplication {
    id: string;
    organizationId: string;
    jobPostingId: string;
    applicantUserId: string;
    assignedToUserId?: string;
    title: string;
    status: ApplicationStatus;
    statusChangedAt?: string;
    submittedAt?: string;
    notes?: string;
    coverLetter?: string;
    resume?: string;
    applicationSource?: string;
    expectedSalaryMin?: number;
    expectedSalaryMax?: number;
    salaryCurrency?: string;
    lastFollowUpAt?: string;
    nextFollowUpAt?: string;
    interviewDate?: string;
    interviewNotes?: string;
    interviewType?: string;
    externalIds: ExternalId[];
    applicantUser?: User;
    assignedToUser?: User;
    jobPosting?: JobPosting;
    createdAt: string;
    updatedAt: string;
    archivedAt?: string;
}

export interface User {
    id: string;
    organizationId: string;
    email: string;
    firstName: string;
    lastName: string;
    role: UserRole;
    isActive: boolean;
    lastLoginAt?: string;
    externalIds: ExternalId[];
    createdAt: string;
    updatedAt: string;
    archivedAt?: string;
}

export interface JobPosting {
    id: string;
    organizationId?: string;
    companyId: string;
    title: string;
    description?: string;
    descriptionLanguageCode?: string;
    applicationLink?: string;
    applicationType?: ApplicationType;
    location?: string;
    workloadFte?: number;
    contractType?: ContractType;
    spokenLanguageRequirements: LanguageRequirement[];
    publishedAt?: string;
    salaryRange?: SalaryRange;
    externalIds: ExternalId[];
    company?: Company;
    createdAt: string;
    updatedAt: string;
    archivedAt?: string;
}

export interface Company {
    id: string;
    name: string;
    description?: string;
    location?: string;
    employeeCount?: number;
    externalIds: ExternalId[];
    createdAt: string;
    updatedAt: string;
    archivedAt?: string;
}

export interface ExternalId {
    system: string;
    value: string;
}

export interface LanguageRequirement {
    languageCode: string;
    proficiencyLevel: string;
}

export interface SalaryRange {
    minAmount: number;
    maxAmount: number;
    currency: string;
    period: string;
}

export enum ApplicationStatus {
    Draft = 0,
    Preparing = 1,
    Submitted = 2,
    Screening = 3,
    Interviewing = 4,
    Offer = 5,
    Hired = 6,
    Rejected = 7,
    Withdrawn = 8
}

export enum ApplicationType {
    LinkedInEasyApply = 0,
    ExternalPortal = 1,
    InternalATS = 2,
    GenericForm = 3
}

export enum ContractType {
    Permanent = 0,
    Internship = 1,
    Contractor = 2,
    FixedTerm = 3
}

export enum UserRole {
    Admin = 0,
    User = 1
}

export interface CreateJobApplicationDto {
    organizationId: string;
    jobPostingId: string;
    applicantUserId: string;
    assignedToUserId?: string;
    title?: string;
    status?: ApplicationStatus;
    notes?: string;
    coverLetter?: string;
    resume?: string;
    applicationSource?: string;
    expectedSalaryMin?: number;
    expectedSalaryMax?: number;
    salaryCurrency?: string;
    nextFollowUpAt?: string;
    interviewDate?: string;
    interviewNotes?: string;
    interviewType?: string;
    externalIds?: ExternalId[];
}

export interface UpdateJobApplicationDto {
    status?: ApplicationStatus;
    notes?: string;
    coverLetter?: string;
    resume?: string;
    applicationSource?: string;
    expectedSalaryMin?: number;
    expectedSalaryMax?: number;
    salaryCurrency?: string;
    nextFollowUpAt?: string;
    interviewDate?: string;
    interviewNotes?: string;
    interviewType?: string;
}

export interface UpdateApplicationStatusDto {
    status: ApplicationStatus;
}

export interface AddApplicationNoteDto {
    note: string;
}

export interface ScheduleFollowUpDto {
    followUpDate: string;
}

export interface RecordFollowUpDto {
    notes?: string;
}

// Helper functions to get display names
export function getApplicationStatusDisplayName(status: ApplicationStatus): string {
    switch (status) {
        case ApplicationStatus.Draft:
            return 'Draft';
        case ApplicationStatus.Preparing:
            return 'Preparing';
        case ApplicationStatus.Submitted:
            return 'Submitted';
        case ApplicationStatus.Screening:
            return 'Screening';
        case ApplicationStatus.Interviewing:
            return 'Interviewing';
        case ApplicationStatus.Offer:
            return 'Offer';
        case ApplicationStatus.Hired:
            return 'Hired';
        case ApplicationStatus.Rejected:
            return 'Rejected';
        case ApplicationStatus.Withdrawn:
            return 'Withdrawn';
        default:
            return 'Unknown';
    }
}

export function getApplicationStatusColor(status: ApplicationStatus): string {
    switch (status) {
        case ApplicationStatus.Draft:
            return 'bg-gray-100 border-gray-300';
        case ApplicationStatus.Preparing:
            return 'bg-blue-100 border-blue-300';
        case ApplicationStatus.Submitted:
            return 'bg-yellow-100 border-yellow-300';
        case ApplicationStatus.Screening:
            return 'bg-orange-100 border-orange-300';
        case ApplicationStatus.Interviewing:
            return 'bg-purple-100 border-purple-300';
        case ApplicationStatus.Offer:
            return 'bg-green-100 border-green-300';
        case ApplicationStatus.Hired:
            return 'bg-emerald-100 border-emerald-300';
        case ApplicationStatus.Rejected:
            return 'bg-red-100 border-red-300';
        case ApplicationStatus.Withdrawn:
            return 'bg-gray-100 border-gray-300';
        default:
            return 'bg-gray-100 border-gray-300';
    }
}
