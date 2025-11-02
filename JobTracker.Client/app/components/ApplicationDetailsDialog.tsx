import React, { useState, useEffect } from 'react';
import { X, Edit, Save, Calendar, Clock, User, Building2, MapPin, UserCheck } from 'lucide-react';
import { jobApi } from '~/services/api';
import { useApi } from '~/contexts/ApiContext';
import type { JobApplication, UpdateJobApplicationDto } from '~/types/jobApplication';
import { ApplicationStatus, getApplicationStatusDisplayName } from '~/types/jobApplication';
import type { UserDto } from '~/services/api';

interface ApplicationDetailsDialogProps {
    application: JobApplication;
    onClose: () => void;
    onApplicationUpdate: () => void;
}

export const ApplicationDetailsDialog: React.FC<ApplicationDetailsDialogProps> = ({
    application,
    onClose,
    onApplicationUpdate
}) => {
    const apiClient = useApi();
    const [isEditing, setIsEditing] = useState(false);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [users, setUsers] = useState<UserDto[]>([]);
    const [selectedAssignedUserId, setSelectedAssignedUserId] = useState<string | null>(application.assignedToUserId || null);
    const [formData, setFormData] = useState<UpdateJobApplicationDto>({
        status: application.status,
        notes: application.notes || '',
        coverLetter: application.coverLetter || '',
        applicationSource: application.applicationSource || '',
        expectedSalaryMin: application.expectedSalaryMin,
        expectedSalaryMax: application.expectedSalaryMax,
        salaryCurrency: application.salaryCurrency || '',
        interviewNotes: application.interviewNotes || '',
        interviewType: application.interviewType || ''
    });

    // Fetch available users when component mounts
    useEffect(() => {
        const fetchUsers = async () => {
            try {
                const fetchedUsers = await jobApi.getUsers(apiClient);
                const activeUsers = fetchedUsers.filter(user => user.active);
                setUsers(activeUsers);
            } catch (err) {
                console.error('Failed to fetch users:', err);
            }
        };
        fetchUsers();
    }, []);

    const handleSave = async () => {
        if (!application?.id) return;

        setIsSubmitting(true);
        setError(null);

        try {
            await jobApi.updateJobApplication(apiClient, application.id, formData);
            onApplicationUpdate();
            setIsEditing(false);
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to update application');
        } finally {
            setIsSubmitting(false);
        }
    };

    const handleCancel = () => {
        setFormData({
            status: application.status,
            notes: application.notes || '',
            coverLetter: application.coverLetter || '',
            applicationSource: application.applicationSource || '',
            expectedSalaryMin: application.expectedSalaryMin,
            expectedSalaryMax: application.expectedSalaryMax,
            salaryCurrency: application.salaryCurrency || '',
            interviewNotes: application.interviewNotes || '',
            interviewType: application.interviewType || ''
        });
        setSelectedAssignedUserId(application.assignedToUserId || null);
        setIsEditing(false);
        setError(null);
    };

    const handleAssignmentChange = async (newAssignedUserId: string | null) => {
        if (!application?.id) return;

        setIsSubmitting(true);
        setError(null);

        try {
            await jobApi.assignJobApplication(apiClient, application.id, newAssignedUserId);
            setSelectedAssignedUserId(newAssignedUserId);
            onApplicationUpdate();
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to assign user');
        } finally {
            setIsSubmitting(false);
        }
    };

    const formatDate = (dateString?: string) => {
        if (!dateString) return 'Not set';
        return new Date(dateString).toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'long',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    };

    const formatSalary = (min?: number, max?: number, currency?: string) => {
        if (!min && !max) return 'Not specified';
        const curr = currency || 'USD';
        if (min && max) {
            return `${curr} ${min.toLocaleString()}-${max.toLocaleString()}`;
        }
        if (min) {
            return `${curr} ${min.toLocaleString()}+`;
        }
        if (max) {
            return `up to ${curr} ${max.toLocaleString()}`;
        }
        return 'Not specified';
    };

    return (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
            <div className="bg-white rounded-lg shadow-xl max-w-4xl w-full max-h-[90vh] overflow-y-auto">
                <div className="flex justify-between items-center p-6 border-b border-gray-200">
                    <h2 className="text-xl font-semibold text-gray-900">Application Details</h2>
                    <div className="flex items-center space-x-2">
                        {!isEditing ? (
                            <button
                                onClick={() => setIsEditing(true)}
                                className="text-gray-400 hover:text-gray-600 transition-colors p-2"
                                title="Edit Application"
                            >
                                <Edit className="w-5 h-5" />
                            </button>
                        ) : (
                            <div className="flex space-x-2">
                                <button
                                    onClick={handleSave}
                                    disabled={isSubmitting}
                                    className="text-green-600 hover:text-green-700 transition-colors p-2"
                                    title="Save Changes"
                                >
                                    <Save className="w-5 h-5" />
                                </button>
                                <button
                                    onClick={handleCancel}
                                    className="text-gray-400 hover:text-gray-600 transition-colors p-2"
                                    title="Cancel"
                                >
                                    <X className="w-5 h-5" />
                                </button>
                            </div>
                        )}
                        <button
                            onClick={onClose}
                            className="text-gray-400 hover:text-gray-600 transition-colors p-2"
                        >
                            <X className="w-6 h-6" />
                        </button>
                    </div>
                </div>

                <div className="p-6 space-y-6">
                    {error && (
                        <div className="bg-red-50 border border-red-200 rounded-md p-3">
                            <div className="text-red-700 text-sm">{error}</div>
                        </div>
                    )}

                    {/* Application Overview */}
                    <div className="bg-gray-50 p-4 rounded-lg">
                        <h3 className="font-medium text-gray-900 mb-3">Application Overview</h3>
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Title</label>
                                <div className="text-sm text-gray-900">{application.title}</div>
                            </div>
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Status</label>
                                {isEditing ? (
                                    <select
                                        value={formData.status}
                                        onChange={(e) => setFormData(prev => ({ ...prev, status: parseInt(e.target.value) as ApplicationStatus }))}
                                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                                    >
                                        {Object.values(ApplicationStatus).filter(v => typeof v === 'number').map((status) => (
                                            <option key={status} value={status}>
                                                {getApplicationStatusDisplayName(status as ApplicationStatus)}
                                            </option>
                                        ))}
                                    </select>
                                ) : (
                                    <span className={`inline-block px-2 py-1 text-xs rounded-full ${getApplicationStatusDisplayName(application.status).toLowerCase().includes('rejected') ? 'bg-red-100 text-red-800' :
                                        getApplicationStatusDisplayName(application.status).toLowerCase().includes('hired') ? 'bg-green-100 text-green-800' :
                                            'bg-blue-100 text-blue-800'}`}>
                                        {getApplicationStatusDisplayName(application.status)}
                                    </span>
                                )}
                            </div>
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Applicant</label>
                                <div className="text-sm text-gray-900 flex items-center">
                                    <User className="w-4 h-4 mr-1 text-gray-500" />
                                    {application.applicantUser ? `${application.applicantUser.firstName} ${application.applicantUser.lastName}` : 'Unknown'}
                                </div>
                            </div>
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Assigned To</label>
                                <div className="text-sm text-gray-900 flex items-center">
                                    <UserCheck className="w-4 h-4 mr-1 text-gray-500" />
                                    {application.assignedToUser ? `${application.assignedToUser.firstName} ${application.assignedToUser.lastName}` :
                                        (selectedAssignedUserId ? users.find(u => u.id === selectedAssignedUserId)?.displayName : null) ||
                                        'Unassigned'}
                                </div>
                            </div>
                        </div>
                    </div>

                    {/* Assignment */}
                    <div>
                        <h3 className="font-medium text-gray-900 mb-3">Assignment</h3>
                        <div className="flex items-start space-x-3">
                            <UserCheck className="w-5 h-5 text-gray-500 mt-2" />
                            <div className="flex-1">
                                <label className="block text-sm font-medium text-gray-700 mb-2">Assigned To</label>
                                <select
                                    value={selectedAssignedUserId || ''}
                                    onChange={(e) => handleAssignmentChange(e.target.value || null)}
                                    disabled={isSubmitting}
                                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 disabled:bg-gray-100 disabled:cursor-not-allowed"
                                >
                                    <option value="">Unassigned</option>
                                    {users.map((user) => (
                                        <option key={user.id} value={user.id}>
                                            {user.displayName}
                                        </option>
                                    ))}
                                </select>
                                <p className="mt-1 text-xs text-gray-500">
                                    Select a user to handle this application
                                </p>
                            </div>
                        </div>
                    </div>

                    {/* Job Details */}
                    {application.jobPosting && (
                        <div>
                            <h3 className="font-medium text-gray-900 mb-3">Job Details</h3>
                            <div className="space-y-3">
                                <div className="flex items-center text-gray-600">
                                    <Building2 className="w-4 h-4 mr-2" />
                                    <span>{application.jobPosting.company?.name}</span>
                                </div>
                                {application.jobPosting.location && (
                                    <div className="flex items-center text-gray-600">
                                        <MapPin className="w-4 h-4 mr-2" />
                                        <span>{application.jobPosting.location}</span>
                                    </div>
                                )}
                                {application.jobPosting.description && (
                                    <div className="text-sm text-gray-600">
                                        <p className="line-clamp-3">{application.jobPosting.description}</p>
                                    </div>
                                )}
                            </div>
                        </div>
                    )}

                    {/* Application Source */}
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Application Source</label>
                        {isEditing ? (
                            <input
                                type="text"
                                value={formData.applicationSource || ''}
                                onChange={(e) => setFormData(prev => ({ ...prev, applicationSource: e.target.value }))}
                                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                                placeholder="e.g., LinkedIn, Company Website, Referral"
                            />
                        ) : (
                            <div className="text-sm text-gray-900">{application.applicationSource || 'Not specified'}</div>
                        )}
                    </div>

                    {/* Salary Expectations */}
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Salary Expectations</label>
                        {isEditing ? (
                            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                                <input
                                    type="number"
                                    placeholder="Min Salary"
                                    value={formData.expectedSalaryMin || ''}
                                    onChange={(e) => setFormData(prev => ({ ...prev, expectedSalaryMin: parseFloat(e.target.value) || undefined }))}
                                    className="px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                                />
                                <input
                                    type="number"
                                    placeholder="Max Salary"
                                    value={formData.expectedSalaryMax || ''}
                                    onChange={(e) => setFormData(prev => ({ ...prev, expectedSalaryMax: parseFloat(e.target.value) || undefined }))}
                                    className="px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                                />
                                <input
                                    type="text"
                                    placeholder="Currency"
                                    value={formData.salaryCurrency || ''}
                                    onChange={(e) => setFormData(prev => ({ ...prev, salaryCurrency: e.target.value }))}
                                    className="px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                                />
                            </div>
                        ) : (
                            <div className="text-sm text-gray-900">
                                {formatSalary(application.expectedSalaryMin, application.expectedSalaryMax, application.salaryCurrency)}
                            </div>
                        )}
                    </div>

                    {/* Notes */}
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Notes</label>
                        {isEditing ? (
                            <textarea
                                rows={4}
                                value={formData.notes || ''}
                                onChange={(e) => setFormData(prev => ({ ...prev, notes: e.target.value }))}
                                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                                placeholder="Add any notes about this application..."
                            />
                        ) : (
                            <div className="text-sm text-gray-900 whitespace-pre-wrap">
                                {application.notes || 'No notes added'}
                            </div>
                        )}
                    </div>

                    {/* Cover Letter */}
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-2">Cover Letter</label>
                        {isEditing ? (
                            <textarea
                                rows={6}
                                value={formData.coverLetter || ''}
                                onChange={(e) => setFormData(prev => ({ ...prev, coverLetter: e.target.value }))}
                                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                                placeholder="Paste or write your cover letter here..."
                            />
                        ) : (
                            <div className="text-sm text-gray-900 whitespace-pre-wrap max-h-40 overflow-y-auto">
                                {application.coverLetter || 'No cover letter added'}
                            </div>
                        )}
                    </div>

                    {/* Interview Details */}
                    {(application.interviewDate || application.interviewNotes || isEditing) && (
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-2">Interview Details</label>
                            <div className="space-y-3">
                                {application.interviewDate && (
                                    <div className="flex items-center text-gray-600">
                                        <Calendar className="w-4 h-4 mr-2" />
                                        <span>Interview scheduled for {formatDate(application.interviewDate)}</span>
                                    </div>
                                )}

                                {isEditing ? (
                                    <div className="space-y-3">
                                        <input
                                            type="text"
                                            placeholder="Interview Type (e.g., Phone, Video, In-Person)"
                                            value={formData.interviewType || ''}
                                            onChange={(e) => setFormData(prev => ({ ...prev, interviewType: e.target.value }))}
                                            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                                        />
                                        <textarea
                                            rows={3}
                                            placeholder="Interview notes..."
                                            value={formData.interviewNotes || ''}
                                            onChange={(e) => setFormData(prev => ({ ...prev, interviewNotes: e.target.value }))}
                                            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                                        />
                                    </div>
                                ) : application.interviewNotes ? (
                                    <div className="text-sm text-gray-900 whitespace-pre-wrap">
                                        {application.interviewType && <div className="font-medium mb-1">Type: {application.interviewType}</div>}
                                        {application.interviewNotes}
                                    </div>
                                ) : null}
                            </div>
                        </div>
                    )}

                    {/* Timeline */}
                    <div>
                        <h3 className="font-medium text-gray-900 mb-3">Timeline</h3>
                        <div className="space-y-2 text-sm">
                            <div className="flex items-center text-gray-600">
                                <Clock className="w-4 h-4 mr-2" />
                                <span>Created: {formatDate(application.createdAt)}</span>
                            </div>
                            {application.submittedAt && (
                                <div className="flex items-center text-gray-600">
                                    <Clock className="w-4 h-4 mr-2" />
                                    <span>Submitted: {formatDate(application.submittedAt)}</span>
                                </div>
                            )}
                            {application.statusChangedAt && (
                                <div className="flex items-center text-gray-600">
                                    <Clock className="w-4 h-4 mr-2" />
                                    <span>Status updated: {formatDate(application.statusChangedAt)}</span>
                                </div>
                            )}
                            {application.lastFollowUpAt && (
                                <div className="flex items-center text-gray-600">
                                    <Clock className="w-4 h-4 mr-2" />
                                    <span>Last follow-up: {formatDate(application.lastFollowUpAt)}</span>
                                </div>
                            )}
                            {application.nextFollowUpAt && (
                                <div className="flex items-center text-purple-600">
                                    <Clock className="w-4 h-4 mr-2" />
                                    <span>Next follow-up: {formatDate(application.nextFollowUpAt)}</span>
                                </div>
                            )}
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};
