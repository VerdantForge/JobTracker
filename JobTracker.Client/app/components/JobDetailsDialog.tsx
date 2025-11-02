import React, { useState, useEffect } from 'react';
import type { JobPosting } from '~/types/job';
import { ApplicationType, ContractType, JobStatus } from '~/types/job';
import { jobApi, updateJobStatus } from '~/services/api';
import { useApi } from '~/contexts/ApiContext';
import {
    X,
    Building2,
    MapPin,
    Clock,
    DollarSign,
    ExternalLink,
    Calendar,
    Edit,
    Save,
    Plus,
    MessageSquare
} from 'lucide-react';
import { clsx } from 'clsx';

interface JobDetailsDialogProps {
    job: JobPosting;
    onClose: () => void;
    onJobUpdate: () => void;
}

interface JobNote {
    id: string;
    content: string;
    createdAt: string;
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

const STATUS_LABELS = {
    [JobStatus.ToApply]: 'To Apply',
    [JobStatus.Applied]: 'Applied',
    [JobStatus.Interview]: 'Interview',
    [JobStatus.Offer]: 'Offer',
    [JobStatus.Rejected]: 'Rejected',
    [JobStatus.Withdrawn]: 'Withdrawn',
};

export function JobDetailsDialog({ job, onClose, onJobUpdate }: JobDetailsDialogProps) {
    const apiClient = useApi();
    const [activeTab, setActiveTab] = useState<'details' | 'notes'>('details');
    const [isEditing, setIsEditing] = useState(false);
    const [notes, setNotes] = useState<JobNote[]>([]);
    const [newNote, setNewNote] = useState('');
    const [editedJob, setEditedJob] = useState(job);

    useEffect(() => {
        // Load notes from localStorage (in a real app, this would come from the API)
        const storedNotes = localStorage.getItem(`job-notes-${job.id}`);
        if (storedNotes) {
            setNotes(JSON.parse(storedNotes));
        }
    }, [job.id]);

    const formatSalary = (salary: JobPosting['salaryRange']) => {
        if (!salary) return 'Not specified';
        const min = salary.minAmount.toLocaleString();
        const max = salary.maxAmount.toLocaleString();
        return `${salary.currency} ${min} - ${max} / ${salary.period}`;
    };

    const formatDate = (dateString: string) => {
        return new Date(dateString).toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'long',
            day: 'numeric',
        });
    };

    const handleSave = async () => {
        try {
            await jobApi.updateJobPosting(apiClient, job.id, {
                title: editedJob.title,
                description: editedJob.description,
                location: editedJob.location,
                workloadFte: editedJob.workloadFte,
                contractType: editedJob.contractType,
                applicationType: editedJob.applicationType,
                applicationLink: editedJob.applicationLink,
            });
            setIsEditing(false);
            onJobUpdate();
        } catch (error) {
            console.error('Failed to update job:', error);
        }
    };

    const handleStatusChange = (newStatus: JobStatus) => {
        updateJobStatus(apiClient, job.id, newStatus);
        onJobUpdate();
    };

    const addNote = () => {
        if (!newNote.trim()) return;

        const note: JobNote = {
            id: Date.now().toString(),
            content: newNote.trim(),
            createdAt: new Date().toISOString(),
        };

        const updatedNotes = [...notes, note];
        setNotes(updatedNotes);
        setNewNote('');

        // Save to localStorage (in a real app, this would be sent to the API)
        localStorage.setItem(`job-notes-${job.id}`, JSON.stringify(updatedNotes));
    };

    const deleteNote = (noteId: string) => {
        const updatedNotes = notes.filter(note => note.id !== noteId);
        setNotes(updatedNotes);
        localStorage.setItem(`job-notes-${job.id}`, JSON.stringify(updatedNotes));
    };

    return (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
            <div className="bg-white rounded-lg max-w-4xl w-full max-h-[90vh] overflow-hidden">
                {/* Header */}
                <div className="flex items-center justify-between p-6 border-b">
                    <div className="flex-1">
                        {isEditing ? (
                            <input
                                type="text"
                                value={editedJob.title}
                                onChange={(e) => setEditedJob({ ...editedJob, title: e.target.value })}
                                className="text-2xl font-bold text-gray-900 border-b border-gray-300 focus:border-blue-500 outline-none w-full"
                            />
                        ) : (
                            <h2 className="text-2xl font-bold text-gray-900">{job.title}</h2>
                        )}
                        {job.company && (
                            <p className="text-lg text-gray-600 mt-1">{job.company.name}</p>
                        )}
                    </div>
                    <div className="flex items-center gap-2">
                        {isEditing ? (
                            <>
                                <button
                                    onClick={handleSave}
                                    className="flex items-center gap-2 px-4 py-2 bg-green-500 text-white rounded hover:bg-green-600 transition-colors"
                                >
                                    <Save className="h-4 w-4" />
                                    Save
                                </button>
                                <button
                                    onClick={() => {
                                        setIsEditing(false);
                                        setEditedJob(job);
                                    }}
                                    className="px-4 py-2 bg-gray-500 text-white rounded hover:bg-gray-600 transition-colors"
                                >
                                    Cancel
                                </button>
                            </>
                        ) : (
                            <button
                                onClick={() => setIsEditing(true)}
                                className="flex items-center gap-2 px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 transition-colors"
                            >
                                <Edit className="h-4 w-4" />
                                Edit
                            </button>
                        )}
                        <button
                            onClick={onClose}
                            className="p-2 text-gray-500 hover:text-gray-700 transition-colors"
                        >
                            <X className="h-6 w-6" />
                        </button>
                    </div>
                </div>

                {/* Tabs */}
                <div className="flex border-b">
                    <button
                        onClick={() => setActiveTab('details')}
                        className={clsx(
                            'px-6 py-3 font-medium transition-colors',
                            activeTab === 'details'
                                ? 'text-blue-600 border-b-2 border-blue-600'
                                : 'text-gray-600 hover:text-gray-900'
                        )}
                    >
                        Job Details
                    </button>
                    <button
                        onClick={() => setActiveTab('notes')}
                        className={clsx(
                            'px-6 py-3 font-medium transition-colors flex items-center gap-2',
                            activeTab === 'notes'
                                ? 'text-blue-600 border-b-2 border-blue-600'
                                : 'text-gray-600 hover:text-gray-900'
                        )}
                    >
                        <MessageSquare className="h-4 w-4" />
                        Notes ({notes.length})
                    </button>
                </div>

                {/* Content */}
                <div className="p-6 overflow-y-auto max-h-[60vh]">
                    {activeTab === 'details' && (
                        <div className="space-y-6">
                            {/* Status */}
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-2">
                                    Status
                                </label>
                                <select
                                    value={job.status}
                                    onChange={(e) => handleStatusChange(e.target.value as JobStatus)}
                                    className="border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                                >
                                    {Object.entries(STATUS_LABELS).map(([value, label]) => (
                                        <option key={value} value={value}>
                                            {label}
                                        </option>
                                    ))}
                                </select>
                            </div>

                            {/* Job Information Grid */}
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                <div className="space-y-4">
                                    {job.location && (
                                        <div className="flex items-center text-gray-600">
                                            <MapPin className="h-5 w-5 mr-3 flex-shrink-0" />
                                            <span>{job.location}</span>
                                        </div>
                                    )}

                                    {job.contractType !== undefined && (
                                        <div className="flex items-center text-gray-600">
                                            <Clock className="h-5 w-5 mr-3 flex-shrink-0" />
                                            <span>
                                                {CONTRACT_TYPE_LABELS[job.contractType]}
                                                {job.workloadFte && (
                                                    <span className="ml-2">
                                                        ({Math.round(job.workloadFte * 100)}%)
                                                    </span>
                                                )}
                                            </span>
                                        </div>
                                    )}

                                    {job.salaryRange && (
                                        <div className="flex items-center text-gray-600">
                                            <DollarSign className="h-5 w-5 mr-3 flex-shrink-0" />
                                            <span>{formatSalary(job.salaryRange)}</span>
                                        </div>
                                    )}
                                </div>

                                <div className="space-y-4">
                                    {job.publishedAt && (
                                        <div className="flex items-center text-gray-600">
                                            <Calendar className="h-5 w-5 mr-3 flex-shrink-0" />
                                            <span>Published {formatDate(job.publishedAt)}</span>
                                        </div>
                                    )}

                                    {job.applicationType !== undefined && (
                                        <div className="flex items-center text-gray-600">
                                            <Building2 className="h-5 w-5 mr-3 flex-shrink-0" />
                                            <span>{APPLICATION_TYPE_LABELS[job.applicationType]}</span>
                                        </div>
                                    )}

                                    {job.applicationLink && (
                                        <div className="flex items-center text-gray-600">
                                            <ExternalLink className="h-5 w-5 mr-3 flex-shrink-0" />
                                            <a
                                                href={job.applicationLink}
                                                target="_blank"
                                                rel="noopener noreferrer"
                                                className="text-blue-600 hover:text-blue-700 underline"
                                            >
                                                Application Link
                                            </a>
                                        </div>
                                    )}
                                </div>
                            </div>

                            {/* Description */}
                            {job.description && (
                                <div>
                                    <h3 className="text-lg font-semibold text-gray-900 mb-3">Description</h3>
                                    {isEditing ? (
                                        <textarea
                                            value={editedJob.description || ''}
                                            onChange={(e) => setEditedJob({ ...editedJob, description: e.target.value })}
                                            rows={6}
                                            className="w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                                        />
                                    ) : (
                                        <div className="text-gray-700 whitespace-pre-wrap">
                                            {job.description}
                                        </div>
                                    )}
                                </div>
                            )}
                        </div>
                    )}

                    {activeTab === 'notes' && (
                        <div className="space-y-4">
                            {/* Add Note */}
                            <div className="bg-gray-50 rounded-lg p-4">
                                <h3 className="text-lg font-semibold text-gray-900 mb-3">Add Note</h3>
                                <div className="flex gap-2">
                                    <textarea
                                        value={newNote}
                                        onChange={(e) => setNewNote(e.target.value)}
                                        placeholder="Add a note about this job..."
                                        rows={3}
                                        className="flex-1 border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                                    />
                                    <button
                                        onClick={addNote}
                                        disabled={!newNote.trim()}
                                        className="flex items-center gap-2 px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                                    >
                                        <Plus className="h-4 w-4" />
                                        Add
                                    </button>
                                </div>
                            </div>

                            {/* Notes List */}
                            <div className="space-y-3">
                                {notes.length === 0 ? (
                                    <div className="text-center text-gray-500 py-8">
                                        <MessageSquare className="h-12 w-12 mx-auto mb-3 text-gray-300" />
                                        <p>No notes yet. Add your first note above.</p>
                                    </div>
                                ) : (
                                    notes.map((note) => (
                                        <div key={note.id} className="bg-white border border-gray-200 rounded-lg p-4">
                                            <div className="flex justify-between items-start mb-2">
                                                <span className="text-sm text-gray-500">
                                                    {formatDate(note.createdAt)}
                                                </span>
                                                <button
                                                    onClick={() => deleteNote(note.id)}
                                                    className="text-red-500 hover:text-red-700 transition-colors"
                                                >
                                                    <X className="h-4 w-4" />
                                                </button>
                                            </div>
                                            <p className="text-gray-700 whitespace-pre-wrap">{note.content}</p>
                                        </div>
                                    ))
                                )}
                            </div>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
