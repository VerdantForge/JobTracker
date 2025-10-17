export interface Resume {
    id: string;
    userId: string;
    organizationId: string;
    fileName: string;
    contentType: string;
    fileSizeBytes: number;
    isDefault: boolean;
    createdAt: string;
    updatedAt: string;
}

export interface UploadResumeRequest {
    userId: string;
    organizationId: string;
    file: File;
    setAsDefault: boolean;
}
