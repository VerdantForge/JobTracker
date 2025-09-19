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
    // Custom status for kanban board
    status: JobStatus;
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

export enum JobStatus {
    ToApply = 'to-apply',
    Applied = 'applied',
    Interview = 'interview',
    Offer = 'offer',
    Rejected = 'rejected',
    Withdrawn = 'withdrawn'
}

export interface CreateJobPostingDto {
    companyId: string;
    title: string;
    description?: string;
    descriptionLanguageCode?: string;
    applicationLink?: string;
    applicationType?: ApplicationType;
    location?: string;
    workloadFte?: number;
    contractType?: ContractType;
    publishedAt?: string;
}

export interface UpdateJobPostingDto {
    title?: string;
    description?: string;
    descriptionLanguageCode?: string;
    applicationLink?: string;
    applicationType?: ApplicationType;
    location?: string;
    workloadFte?: number;
    contractType?: ContractType;
    publishedAt?: string;
}

export interface JobNote {
    id: string;
    jobId: string;
    content: string;
    createdAt: string;
    updatedAt: string;
}
