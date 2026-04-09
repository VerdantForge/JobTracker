import { useState, useEffect } from 'react';
import { jobApi } from '~/services/api';
import { useApi } from '~/contexts/ApiContext';
import type { JobPosting } from '~/types/job';
import { AddJobDialog } from '~/components/AddJobDialog';
import { CreateApplicationDialog } from '~/components/CreateApplicationDialog';
import { ProtectedRoute } from '~/components/ProtectedRoute';
import { Search, Plus, Building2, MapPin, Clock, ExternalLink } from 'lucide-react';

export function meta() {
    return [
        { title: "JobTracker - Job Postings" },
        { name: "description", content: "Browse available job postings and create applications" },
    ];
}

export default function JobPostings() {
    const apiClient = useApi();
    const [jobPostings, setJobPostings] = useState<JobPosting[]>([]);
    const [filteredPostings, setFilteredPostings] = useState<JobPosting[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const [searchTerm, setSearchTerm] = useState('');
    const [isAddJobDialogOpen, setIsAddJobDialogOpen] = useState(false);
    const [selectedJobPosting, setSelectedJobPosting] = useState<JobPosting | null>(null);
    const [isCreateApplicationDialogOpen, setIsCreateApplicationDialogOpen] = useState(false);

    const loadJobPostings = async () => {
        try {
            setLoading(true);
            const postings = await jobApi.getJobPostings(apiClient);
            setJobPostings(postings);
            setFilteredPostings(postings);
            setError(null);
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to load job postings');
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        loadJobPostings();
    }, []);

    useEffect(() => {
        const filtered = jobPostings.filter(posting =>
            posting.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
            posting.company?.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
            posting.location?.toLowerCase().includes(searchTerm.toLowerCase())
        );
        setFilteredPostings(filtered);
    }, [searchTerm, jobPostings]);

    const handleCreateApplication = (jobPosting: JobPosting) => {
        setSelectedJobPosting(jobPosting);
        setIsCreateApplicationDialogOpen(true);
    };

    const handleCloseCreateApplicationDialog = () => {
        setIsCreateApplicationDialogOpen(false);
        setSelectedJobPosting(null);
    };

    const handleApplicationCreated = () => {
        // Could show a success message or redirect to kanban
        console.log('Application created successfully');
    };

    const formatSalary = (salaryRange?: any) => {
        if (!salaryRange) return null;
        return `${salaryRange.currency} ${salaryRange.minAmount?.toLocaleString()}-${salaryRange.maxAmount?.toLocaleString()} ${salaryRange.period}`;
    };

    const formatDate = (dateString?: string) => {
        if (!dateString) return 'Date not specified';
        return new Date(dateString).toLocaleDateString();
    };

    if (loading) {
        return (
            <div className="min-h-screen bg-gray-50">
                <div className="flex items-center justify-center h-64">
                    <div className="text-lg text-gray-600">Loading job postings...</div>
                </div>
            </div>
        );
    }

    return (
        <ProtectedRoute>
            <div className="min-h-screen bg-gray-50">
                <div className="bg-white border-b border-gray-200">
                    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                        <div className="flex justify-between items-center py-4">
                            <div className="flex items-center">
                                <h1 className="text-2xl font-semibold text-gray-900">Job Postings</h1>
                                <span className="ml-3 text-sm text-gray-500">Browse available positions</span>
                            </div>
                            <div className="flex items-center space-x-4">
                                <button
                                    onClick={() => setIsAddJobDialogOpen(true)}
                                    className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md text-sm font-medium transition-colors flex items-center gap-2"
                                >
                                    <Plus className="w-4 h-4" />
                                    Add Job Posting
                                </button>
                            </div>
                        </div>
                    </div>
                </div>

                <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
                    <div className="mb-6">
                        <div className="relative">
                            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
                            <input
                                type="text"
                                placeholder="Search job postings..."
                                value={searchTerm}
                                onChange={(e) => setSearchTerm(e.target.value)}
                                className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                            />
                        </div>
                    </div>

                    {error && (
                        <div className="mb-6 bg-red-50 border border-red-200 rounded-md p-4">
                            <div className="text-red-700">Error: {error}</div>
                            <button
                                onClick={loadJobPostings}
                                className="mt-2 text-red-600 hover:text-red-800 text-sm underline"
                            >
                                Retry
                            </button>
                        </div>
                    )}

                    <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
                        {filteredPostings.map((posting) => (
                            <div key={posting.id} className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 hover:shadow-md transition-shadow">
                                <div className="flex justify-between items-start mb-4">
                                    <h3 className="text-lg font-semibold text-gray-900 line-clamp-2">
                                        {posting.title}
                                    </h3>
                                    {posting.applicationLink && (
                                        <a
                                            href={posting.applicationLink}
                                            target="_blank"
                                            rel="noopener noreferrer"
                                            className="text-gray-400 hover:text-gray-600 flex-shrink-0 ml-2"
                                        >
                                            <ExternalLink className="w-4 h-4" />
                                        </a>
                                    )}
                                </div>

                                <div className="space-y-2 mb-4">
                                    {posting.company && (
                                        <div className="flex items-center text-gray-600">
                                            <Building2 className="w-4 h-4 mr-2" />
                                            <span className="text-sm">{posting.company.name}</span>
                                        </div>
                                    )}

                                    {posting.location && (
                                        <div className="flex items-center text-gray-600">
                                            <MapPin className="w-4 h-4 mr-2" />
                                            <span className="text-sm">{posting.location}</span>
                                        </div>
                                    )}

                                    <div className="flex items-center text-gray-600">
                                        <Clock className="w-4 h-4 mr-2" />
                                        <span className="text-sm">Posted {formatDate(posting.publishedAt)}</span>
                                    </div>
                                </div>

                                {posting.salaryRange && (
                                    <div className="mb-4">
                                        <span className="inline-block bg-green-100 text-green-800 text-xs px-2 py-1 rounded-full">
                                            {formatSalary(posting.salaryRange)}
                                        </span>
                                    </div>
                                )}

                                {posting.description && (
                                    <p className="text-gray-600 text-sm mb-4 line-clamp-3">
                                        {posting.description}
                                    </p>
                                )}

                                <div className="flex justify-between items-center pt-4 border-t border-gray-100">
                                    <div className="text-xs text-gray-500">
                                        {posting.contractType !== undefined && (
                                            <span className="inline-block bg-gray-100 text-gray-800 px-2 py-1 rounded">
                                                {posting.contractType === 0 ? 'Permanent' :
                                                    posting.contractType === 1 ? 'Internship' :
                                                        posting.contractType === 2 ? 'Contractor' : 'Fixed Term'}
                                            </span>
                                        )}
                                    </div>
                                    <button
                                        onClick={() => handleCreateApplication(posting)}
                                        className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md text-sm font-medium transition-colors"
                                    >
                                        Apply
                                    </button>
                                </div>
                            </div>
                        ))}
                    </div>

                    {filteredPostings.length === 0 && !loading && (
                        <div className="text-center py-12">
                            <div className="text-gray-500 text-lg">No job postings found</div>
                            {searchTerm && (
                                <div className="text-gray-400 text-sm mt-2">
                                    Try adjusting your search terms
                                </div>
                            )}
                        </div>
                    )}
                </main>

                {isAddJobDialogOpen && (
                    <AddJobDialog
                        onClose={() => setIsAddJobDialogOpen(false)}
                        onJobCreated={loadJobPostings}
                    />
                )}

                {isCreateApplicationDialogOpen && selectedJobPosting && (
                    <CreateApplicationDialog
                        jobPosting={selectedJobPosting}
                        onClose={handleCloseCreateApplicationDialog}
                        onApplicationCreated={handleApplicationCreated}
                    />
                )}
            </div>
        </ProtectedRoute>
    );
}
