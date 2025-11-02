import React, { useState } from 'react';
import { Download, Star, Trash2, FileText } from 'lucide-react';
import type { Resume } from '~/types/resume';
import { resumeApi } from '~/services/api';
import { useApi } from '~/contexts/ApiContext';

interface ResumeCardProps {
    resume: Resume;
    onDelete: (resumeId: string) => void;
    onSetDefault: (resumeId: string) => void;
}

export const ResumeCard: React.FC<ResumeCardProps> = ({ resume, onDelete, onSetDefault }) => {
    const apiClient = useApi();
    const [isDeleting, setIsDeleting] = useState(false);
    const [isSettingDefault, setIsSettingDefault] = useState(false);
    const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);

    const formatFileSize = (bytes: number): string => {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
    };

    const formatDate = (dateString: string): string => {
        const date = new Date(dateString);
        const now = new Date();
        const diffTime = Math.abs(now.getTime() - date.getTime());
        const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

        if (diffDays === 0) return 'Today';
        if (diffDays === 1) return 'Yesterday';
        if (diffDays < 7) return `${diffDays} days ago`;
        if (diffDays < 30) return `${Math.floor(diffDays / 7)} weeks ago`;

        return date.toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' });
    };

    const handleDownload = async () => {
        try {
            await resumeApi.downloadResume(apiClient, resume.id, resume.fileName);
        } catch (error) {
            console.error('Error downloading resume:', error);
            alert('Failed to download resume. Please try again.');
        }
    };

    const handleSetDefault = async () => {
        if (resume.isDefault) return;

        setIsSettingDefault(true);
        try {
            await resumeApi.setDefaultResume(apiClient, resume.id);
            onSetDefault(resume.id);
        } catch (error) {
            console.error('Error setting default resume:', error);
            alert('Failed to set default resume. Please try again.');
        } finally {
            setIsSettingDefault(false);
        }
    };

    const handleDelete = async () => {
        setIsDeleting(true);
        try {
            await resumeApi.deleteResume(apiClient, resume.id);
            onDelete(resume.id);
        } catch (error) {
            console.error('Error deleting resume:', error);
            alert('Failed to delete resume. Please try again.');
            setIsDeleting(false);
        }
    };

    return (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 hover:shadow-md transition-shadow">
            <div className="flex items-start justify-between mb-4">
                <div className="flex items-start space-x-3 flex-1">
                    <FileText className="w-8 h-8 text-blue-600 flex-shrink-0 mt-1" />
                    <div className="flex-1 min-w-0">
                        <h3 className="text-lg font-semibold text-gray-900 truncate">
                            {resume.fileName}
                        </h3>
                        <div className="flex items-center space-x-2 mt-1">
                            <span className="text-sm text-gray-500">{formatFileSize(resume.fileSizeBytes)}</span>
                            <span className="text-gray-300">•</span>
                            <span className="text-sm text-gray-500">{formatDate(resume.createdAt)}</span>
                        </div>
                    </div>
                </div>
                {resume.isDefault && (
                    <span className="inline-flex items-center space-x-1 bg-yellow-100 text-yellow-800 text-xs px-2 py-1 rounded-full flex-shrink-0">
                        <Star className="w-3 h-3 fill-current" />
                        <span>Default</span>
                    </span>
                )}
            </div>

            <div className="flex items-center space-x-2">
                <button
                    onClick={handleDownload}
                    className="flex items-center space-x-1 px-3 py-2 text-sm bg-blue-600 hover:bg-blue-700 text-white rounded-md transition-colors"
                >
                    <Download className="w-4 h-4" />
                    <span>Download</span>
                </button>

                <button
                    onClick={handleSetDefault}
                    disabled={resume.isDefault || isSettingDefault}
                    className={`flex items-center space-x-1 px-3 py-2 text-sm rounded-md transition-colors ${resume.isDefault
                        ? 'bg-gray-100 text-gray-400 cursor-not-allowed'
                        : 'bg-yellow-100 hover:bg-yellow-200 text-yellow-800'
                        }`}
                >
                    <Star className={`w-4 h-4 ${resume.isDefault ? '' : ''}`} />
                    <span>{isSettingDefault ? 'Setting...' : 'Set Default'}</span>
                </button>

                {!showDeleteConfirm ? (
                    <button
                        onClick={() => setShowDeleteConfirm(true)}
                        className="flex items-center space-x-1 px-3 py-2 text-sm bg-red-100 hover:bg-red-200 text-red-800 rounded-md transition-colors ml-auto"
                    >
                        <Trash2 className="w-4 h-4" />
                        <span>Delete</span>
                    </button>
                ) : (
                    <div className="flex items-center space-x-2 ml-auto">
                        <button
                            onClick={handleDelete}
                            disabled={isDeleting}
                            className="px-3 py-2 text-sm bg-red-600 hover:bg-red-700 text-white rounded-md transition-colors disabled:opacity-50"
                        >
                            {isDeleting ? 'Deleting...' : 'Confirm'}
                        </button>
                        <button
                            onClick={() => setShowDeleteConfirm(false)}
                            disabled={isDeleting}
                            className="px-3 py-2 text-sm bg-gray-300 hover:bg-gray-400 text-gray-700 rounded-md transition-colors disabled:opacity-50"
                        >
                            Cancel
                        </button>
                    </div>
                )}
            </div>
        </div>
    );
};
