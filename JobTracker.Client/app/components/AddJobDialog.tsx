import React, { useState, useEffect } from 'react';
import type { Company, CreateJobPostingDto } from '~/types/job';
import { ApplicationType, ContractType } from '~/types/job';
import { jobApi } from '~/services/api';
import { useApi } from '~/contexts/ApiContext';
import {
    X,
    Save,
    Building2,
    MapPin,
    Clock,
    DollarSign,
    ExternalLink,
    Calendar,
    Plus
} from 'lucide-react';

interface AddJobDialogProps {
    onClose: () => void;
    onJobCreated: () => void;
}

const APPLICATION_TYPE_LABELS = {
    [ApplicationType.LinkedInEasyApply]: 'LinkedIn Easy Apply',
    [ApplicationType.ExternalPortal]: 'External Portal',
    [ApplicationType.InternalATS]: 'Internal ATS',
    [ApplicationType.GenericForm]: 'Generic Form',
};

const CONTRACT_TYPE_LABELS = {
    [ContractType.Permanent]: 'Permanent',
    [ContractType.Internship]: 'Internship',
    [ContractType.Contractor]: 'Contractor',
    [ContractType.FixedTerm]: 'Fixed Term',
};

export function AddJobDialog({ onClose, onJobCreated }: AddJobDialogProps) {
    const apiClient = useApi();
    const [companies, setCompanies] = useState<Company[]>([]);
    const [loading, setLoading] = useState(false);
    const [showCreateCompany, setShowCreateCompany] = useState(false);
    const [newCompanyName, setNewCompanyName] = useState('');
    const [formData, setFormData] = useState<CreateJobPostingDto>({
        companyId: '',
        title: '',
        description: '',
        location: '',
        applicationLink: '',
        applicationType: ApplicationType.ExternalPortal,
        contractType: ContractType.Permanent,
        workloadFte: 1.0,
    });
    const [errors, setErrors] = useState<Record<string, string>>({});

    useEffect(() => {
        loadCompanies();
    }, []);

    const loadCompanies = async () => {
        try {
            const companiesData = await jobApi.getCompanies(apiClient);
            setCompanies(companiesData);

            // If there are companies, select the first one by default
            if (companiesData.length > 0) {
                setFormData(prev => ({ ...prev, companyId: companiesData[0].id }));
            }
        } catch (error) {
            console.error('Failed to load companies:', error);
        }
    };

    const validateForm = (): boolean => {
        const newErrors: Record<string, string> = {};

        if (!formData.title.trim()) {
            newErrors.title = 'Job title is required';
        }

        if (!formData.companyId) {
            newErrors.companyId = 'Company is required';
        }

        if (formData.workloadFte && (formData.workloadFte < 0.1 || formData.workloadFte > 1.0)) {
            newErrors.workloadFte = 'Workload must be between 10% and 100%';
        }

        setErrors(newErrors);
        return Object.keys(newErrors).length === 0;
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();

        if (!validateForm()) {
            return;
        }

        setLoading(true);
        try {
            await jobApi.createJobPosting(apiClient, {
                ...formData,
                publishedAt: new Date().toISOString(),
            });
            onJobCreated();
            onClose();
        } catch (error) {
            console.error('Failed to create job:', error);
            setErrors({ general: 'Failed to create job. Please try again.' });
        } finally {
            setLoading(false);
        }
    };

    const handleInputChange = (field: keyof CreateJobPostingDto, value: any) => {
        setFormData(prev => ({ ...prev, [field]: value }));
        // Clear error when user starts typing
        if (errors[field]) {
            setErrors(prev => ({ ...prev, [field]: '' }));
        }
    };

    const handleCreateCompany = async () => {
        if (!newCompanyName.trim()) {
            setErrors(prev => ({ ...prev, newCompany: 'Company name is required' }));
            return;
        }

        setLoading(true);
        try {
            const newCompany = await jobApi.createCompany(apiClient, {
                name: newCompanyName.trim(),
                description: '',
                location: '',
                employeeCount: undefined
            });

            // Refresh companies list
            await loadCompanies();

            // Select the newly created company
            setFormData(prev => ({ ...prev, companyId: newCompany.id }));

            // Reset form
            setNewCompanyName('');
            setShowCreateCompany(false);
            setErrors(prev => ({ ...prev, newCompany: '' }));
        } catch (error) {
            console.error('Failed to create company:', error);
            setErrors(prev => ({ ...prev, newCompany: 'Failed to create company. Please try again.' }));
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
            <div className="bg-white rounded-lg max-w-2xl w-full max-h-[90vh] overflow-hidden">
                {/* Header */}
                <div className="flex items-center justify-between p-6 border-b">
                    <h2 className="text-2xl font-bold text-gray-900">Add New Job</h2>
                    <button
                        onClick={onClose}
                        className="p-2 text-gray-500 hover:text-gray-700 transition-colors"
                    >
                        <X className="h-6 w-6" />
                    </button>
                </div>

                {/* Form */}
                <form onSubmit={handleSubmit} className="p-6 overflow-y-auto max-h-[70vh]">
                    {errors.general && (
                        <div className="mb-4 p-3 bg-red-100 border border-red-400 text-red-700 rounded">
                            {errors.general}
                        </div>
                    )}

                    <div className="space-y-4">
                        {/* Job Title */}
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">
                                Job Title *
                            </label>
                            <input
                                type="text"
                                value={formData.title}
                                onChange={(e) => handleInputChange('title', e.target.value)}
                                className={`w-full border rounded-md px-3 py-2 text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500 ${errors.title ? 'border-red-500' : 'border-gray-300'
                                    }`}
                                placeholder="e.g. Senior Software Engineer"
                            />
                            {errors.title && (
                                <p className="mt-1 text-sm text-red-600">{errors.title}</p>
                            )}
                        </div>

                        {/* Company */}
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">
                                Company *
                            </label>
                            <div className="flex gap-2">
                                <select
                                    value={formData.companyId}
                                    onChange={(e) => handleInputChange('companyId', e.target.value)}
                                    className={`flex-1 border rounded-md px-3 py-2 text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500 ${errors.companyId ? 'border-red-500' : 'border-gray-300'
                                        }`}
                                >
                                    <option value="">Select a company</option>
                                    {companies.map((company) => (
                                        <option key={company.id} value={company.id}>
                                            {company.name}
                                        </option>
                                    ))}
                                </select>
                                <button
                                    type="button"
                                    onClick={() => setShowCreateCompany(true)}
                                    className="px-3 py-2 bg-green-500 text-white rounded-md hover:bg-green-600 transition-colors flex items-center gap-1"
                                >
                                    <Plus className="h-4 w-4" />
                                    New
                                </button>
                            </div>
                            {errors.companyId && (
                                <p className="mt-1 text-sm text-red-600">{errors.companyId}</p>
                            )}
                            {companies.length === 0 && !showCreateCompany && (
                                <p className="mt-1 text-sm text-gray-500">
                                    No companies found. Click "New" to create a company.
                                </p>
                            )}

                            {/* Create Company Form */}
                            {showCreateCompany && (
                                <div className="mt-3 p-3 bg-gray-50 rounded-md border">
                                    <h4 className="text-sm font-medium text-gray-700 mb-2">Create New Company</h4>
                                    <div className="flex gap-2">
                                        <input
                                            type="text"
                                            value={newCompanyName}
                                            onChange={(e) => setNewCompanyName(e.target.value)}
                                            placeholder="Company name"
                                            className="flex-1 border border-gray-300 rounded-md px-3 py-2 text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500"
                                        />
                                        <button
                                            type="button"
                                            onClick={handleCreateCompany}
                                            disabled={loading}
                                            className="px-3 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600 transition-colors disabled:opacity-50"
                                        >
                                            Create
                                        </button>
                                        <button
                                            type="button"
                                            onClick={() => {
                                                setShowCreateCompany(false);
                                                setNewCompanyName('');
                                                setErrors(prev => ({ ...prev, newCompany: '' }));
                                            }}
                                            className="px-3 py-2 bg-gray-500 text-white rounded-md hover:bg-gray-600 transition-colors"
                                        >
                                            Cancel
                                        </button>
                                    </div>
                                    {errors.newCompany && (
                                        <p className="mt-1 text-sm text-red-600">{errors.newCompany}</p>
                                    )}
                                </div>
                            )}
                        </div>

                        {/* Location */}
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">
                                Location
                            </label>
                            <div className="relative">
                                <MapPin className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                                <input
                                    type="text"
                                    value={formData.location || ''}
                                    onChange={(e) => handleInputChange('location', e.target.value)}
                                    className="w-full border border-gray-300 rounded-md pl-10 pr-3 py-2 text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500"
                                    placeholder="e.g. San Francisco, CA"
                                />
                            </div>
                        </div>

                        {/* Contract Type and Workload */}
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">
                                    Contract Type
                                </label>
                                <div className="relative">
                                    <Clock className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                                    <select
                                        value={formData.contractType}
                                        onChange={(e) => handleInputChange('contractType', parseInt(e.target.value))}
                                        className="w-full border border-gray-300 rounded-md pl-10 pr-3 py-2 text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500"
                                    >
                                        {Object.entries(CONTRACT_TYPE_LABELS).map(([value, label]) => (
                                            <option key={value} value={value}>
                                                {label}
                                            </option>
                                        ))}
                                    </select>
                                </div>
                            </div>

                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">
                                    Workload (%)
                                </label>
                                <input
                                    type="number"
                                    min="10"
                                    max="100"
                                    step="10"
                                    value={formData.workloadFte ? Math.round(formData.workloadFte * 100) : 100}
                                    onChange={(e) => handleInputChange('workloadFte', parseInt(e.target.value) / 100)}
                                    className={`w-full border rounded-md px-3 py-2 text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500 ${errors.workloadFte ? 'border-red-500' : 'border-gray-300'
                                        }`}
                                />
                                {errors.workloadFte && (
                                    <p className="mt-1 text-sm text-red-600">{errors.workloadFte}</p>
                                )}
                            </div>
                        </div>

                        {/* Application Type and Link */}
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">
                                Application Type
                            </label>
                            <div className="relative">
                                <Building2 className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                                <select
                                    value={formData.applicationType}
                                    onChange={(e) => handleInputChange('applicationType', parseInt(e.target.value))}
                                    className="w-full border border-gray-300 rounded-md pl-10 pr-3 py-2 text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500"
                                >
                                    {Object.entries(APPLICATION_TYPE_LABELS).map(([value, label]) => (
                                        <option key={value} value={value}>
                                            {label}
                                        </option>
                                    ))}
                                </select>
                            </div>
                        </div>

                        {/* Application Link */}
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">
                                Application Link
                            </label>
                            <div className="relative">
                                <ExternalLink className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                                <input
                                    type="url"
                                    value={formData.applicationLink || ''}
                                    onChange={(e) => handleInputChange('applicationLink', e.target.value)}
                                    className="w-full border border-gray-300 rounded-md pl-10 pr-3 py-2 text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500"
                                    placeholder="https://company.com/careers/job-id"
                                />
                            </div>
                        </div>

                        {/* Description */}
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">
                                Job Description
                            </label>
                            <textarea
                                value={formData.description || ''}
                                onChange={(e) => handleInputChange('description', e.target.value)}
                                rows={4}
                                className="w-full border border-gray-300 rounded-md px-3 py-2 text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500"
                                placeholder="Describe the job role, requirements, and responsibilities..."
                            />
                        </div>
                    </div>

                    {/* Footer */}
                    <div className="flex justify-end gap-2 mt-6 pt-4 border-t">
                        <button
                            type="button"
                            onClick={onClose}
                            className="px-4 py-2 bg-gray-500 text-white rounded hover:bg-gray-600 transition-colors"
                        >
                            Cancel
                        </button>
                        <button
                            type="submit"
                            disabled={loading}
                            className="flex items-center gap-2 px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                            <Save className="h-4 w-4" />
                            {loading ? 'Creating...' : 'Create Job'}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
}
