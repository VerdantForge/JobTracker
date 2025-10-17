import React from 'react';
import { FileText } from 'lucide-react';
import type { Resume } from '~/types/resume';
import { ResumeCard } from './ResumeCard';

interface ResumeListProps {
    resumes: Resume[];
    loading: boolean;
    onDelete: (resumeId: string) => void;
    onSetDefault: (resumeId: string) => void;
}

export const ResumeList: React.FC<ResumeListProps> = ({ resumes, loading, onDelete, onSetDefault }) => {
    if (loading) {
        return (
            <div className="flex items-center justify-center py-12">
                <div className="text-lg text-gray-600">Loading resumes...</div>
            </div>
        );
    }

    if (resumes.length === 0) {
        return (
            <div className="text-center py-12">
                <FileText className="w-16 h-16 mx-auto text-gray-300 mb-4" />
                <h3 className="text-lg font-medium text-gray-900 mb-2">No resumes yet</h3>
                <p className="text-gray-500">Upload your first resume to get started</p>
            </div>
        );
    }

    // Sort resumes: default first, then by creation date (newest first)
    const sortedResumes = [...resumes].sort((a, b) => {
        if (a.isDefault && !b.isDefault) return -1;
        if (!a.isDefault && b.isDefault) return 1;
        return new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime();
    });

    return (
        <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-2">
            {sortedResumes.map((resume) => (
                <ResumeCard
                    key={resume.id}
                    resume={resume}
                    onDelete={onDelete}
                    onSetDefault={onSetDefault}
                />
            ))}
        </div>
    );
};
