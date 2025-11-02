import React, { useState, useEffect } from 'react';
import { X } from 'lucide-react';
import { jobApi } from '~/services/api';
import { useApi } from '~/contexts/ApiContext';
import type { JobPosting } from '~/types/job';
import type { CreateJobApplicationDto } from '~/types/jobApplication';
import { ApplicationStatus } from '~/types/jobApplication';
import { UserSelector } from './UserSelector';
import { OrganizationSelector } from './OrganizationSelector';

interface CreateApplicationDialogProps {
    jobPosting: JobPosting;
    onClose: () => void;
    onApplicationCreated: () => void;
}

export const CreateApplicationDialog: React.FC<CreateApplicationDialogProps> = ({
    jobPosting,
    onClose,
    onApplicationCreated
}) => {
    const apiClient = useApi();
    const [formData, setFormData] = useState<Partial<CreateJobApplicationDto>>({
        organizationId: jobPosting.organizationId || '',
        jobPostingId: jobPosting.id,
        applicantUserId: '',
        title: jobPosting.title,
        status: ApplicationStatus.Draft,
        notes: '',
        coverLetter: '',
        applicationSource: 'Manual Entry'
    });
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const handleUserSelect = (userId: string) => {
        setFormData(prev => ({
            ...prev,
            applicantUserId: userId
        }));
    };

    const handleOrganizationSelect = (organizationId: string) => {
        setFormData(prev => ({
            ...prev,
            organizationId: organizationId
        }));
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();

        if (!formData.applicantUserId || !formData.organizationId) {
            setError('Missing required user or organization information');
            return;
        }

        setIsSubmitting(true);
        setError(null);

        try {
            await jobApi.createJobApplication(apiClient, formData as CreateJobApplicationDto);
            onApplicationCreated();
            onClose();
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to create application');
        } finally {
            setIsSubmitting(false);
        }
    };

    const handleInputChange = (field: keyof CreateJobApplicationDto, value: any) => {
        setFormData(prev => ({
            ...prev,
            [field]: value
        }));
    };

    return (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
            <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
                <div className="flex justify-between items-center p-6 border-b border-gray-200">
                    <h2 className="text-xl font-semibold text-gray-900">Create Job Application</h2>
                    <button
                        onClick={onClose}
                        className="text-gray-400 hover:text-gray-600 transition-colors"
                    >
                        <X className="w-6 h-6" />
                    </button>
                </div>

                <form onSubmit={handleSubmit} className="p-6 space-y-6">
                    {/* Organization Selection */}
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                            Organization
                        </label>
                        <OrganizationSelector
                            selectedOrganizationId={formData.organizationId || null}
                            onOrganizationSelect={handleOrganizationSelect}
                        />
                    </div>

                    {/* User Selection */}
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                            Applicant User
                        </label>
                        <UserSelector
                            selectedUserId={formData.applicantUserId || null}
                            onUserSelect={handleUserSelect}
                        />
                    </div>

                    {/* Job Details (Read-only) */}
                    <div className="bg-gray-50 p-4 rounded-lg">
                        <h3 className="font-medium text-gray-900 mb-2">Job Details</h3>
                        <div className="space-y-2 text-sm text-gray-600">
                            <div className="text-gray-900"><strong className="text-gray-700">Title:</strong> {jobPosting.title}</div>
                            <div className="text-gray-900"><strong className="text-gray-700">Company:</strong> {jobPosting.company?.name}</div>
                            {jobPosting.location && <div className="text-gray-900"><strong className="text-gray-700">Location:</strong> {jobPosting.location}</div>}
                        </div>
                    </div>

                    {/* Application Title */}
                    <div>
                        <label htmlFor="title" className="block text-sm font-medium text-gray-700 mb-2">
                            Application Title
                        </label>
                        <input
                            type="text"
                            id="title"
                            value={formData.title || ''}
                            onChange={(e) => handleInputChange('title', e.target.value)}
                            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-gray-900 placeholder-gray-500"
                            placeholder="e.g., Software Engineer Application"
                        />
                    </div>

                    {/* Status */}
                    <div>
                        <label htmlFor="status" className="block text-sm font-medium text-gray-700 mb-2">
                            Initial Status
                        </label>
                        <select
                            id="status"
                            value={formData.status}
                            onChange={(e) => handleInputChange('status', parseInt(e.target.value) as ApplicationStatus)}
                            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-gray-900"
                        >
                            <option value={ApplicationStatus.Draft}>Draft</option>
                            <option value={ApplicationStatus.Preparing}>Preparing</option>
                            <option value={ApplicationStatus.Submitted}>Submitted</option>
                        </select>
                    </div>

                    {/* Application Source */}
                    <div>
                        <label htmlFor="applicationSource" className="block text-sm font-medium text-gray-700 mb-2">
                            Application Source
                        </label>
                        <input
                            type="text"
                            id="applicationSource"
                            value={formData.applicationSource || ''}
                            onChange={(e) => handleInputChange('applicationSource', e.target.value)}
                            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-gray-900 placeholder-gray-500"
                            placeholder="e.g., LinkedIn, Company Website, Referral"
                        />
                    </div>

                    {/* Notes */}
                    <div>
                        <label htmlFor="notes" className="block text-sm font-medium text-gray-700 mb-2">
                            Notes
                        </label>
                        <textarea
                            id="notes"
                            rows={4}
                            value={formData.notes || ''}
                            onChange={(e) => handleInputChange('notes', e.target.value)}
                            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-gray-900 placeholder-gray-500"
                            placeholder="Add any notes about this application..."
                        />
                    </div>

                    {/* Cover Letter */}
                    <div>
                        <label htmlFor="coverLetter" className="block text-sm font-medium text-gray-700 mb-2">
                            Cover Letter
                        </label>
                        <textarea
                            id="coverLetter"
                            rows={6}
                            value={formData.coverLetter || ''}
                            onChange={(e) => handleInputChange('coverLetter', e.target.value)}
                            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-gray-900 placeholder-gray-500"
                            placeholder="Paste or write your cover letter here..."
                        />
                    </div>

                    {/* Salary Expectations */}
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        <div>
                            <label htmlFor="expectedSalaryMin" className="block text-sm font-medium text-gray-700 mb-2">
                                Min Salary
                            </label>
                            <input
                                type="number"
                                id="expectedSalaryMin"
                                value={formData.expectedSalaryMin || ''}
                                onChange={(e) => handleInputChange('expectedSalaryMin', parseFloat(e.target.value) || undefined)}
                                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-gray-900 placeholder-gray-500"
                                placeholder="50000"
                            />
                        </div>
                        <div>
                            <label htmlFor="expectedSalaryMax" className="block text-sm font-medium text-gray-700 mb-2">
                                Max Salary
                            </label>
                            <input
                                type="number"
                                id="expectedSalaryMax"
                                value={formData.expectedSalaryMax || ''}
                                onChange={(e) => handleInputChange('expectedSalaryMax', parseFloat(e.target.value) || undefined)}
                                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-gray-900 placeholder-gray-500"
                                placeholder="80000"
                            />
                        </div>
                        <div>
                            <label htmlFor="salaryCurrency" className="block text-sm font-medium text-gray-700 mb-2">
                                Currency
                            </label>
                            <input
                                type="text"
                                id="salaryCurrency"
                                value={formData.salaryCurrency || ''}
                                onChange={(e) => handleInputChange('salaryCurrency', e.target.value)}
                                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-gray-900 placeholder-gray-500"
                                placeholder="USD"
                            />
                        </div>
                    </div>

                    {error && (
                        <div className="bg-red-50 border border-red-200 rounded-md p-3">
                            <div className="text-red-700 text-sm">{error}</div>
                        </div>
                    )}

                    <div className="flex justify-end space-x-3 pt-4 border-t border-gray-200">
                        <button
                            type="button"
                            onClick={onClose}
                            className="px-4 py-2 text-gray-700 bg-gray-100 hover:bg-gray-200 rounded-md transition-colors"
                        >
                            Cancel
                        </button>
                        <button
                            type="submit"
                            disabled={isSubmitting}
                            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-md transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                            {isSubmitting ? 'Creating...' : 'Create Application'}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
};
