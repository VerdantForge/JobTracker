import type { Route } from "./+types/profile";
import { useState, useEffect } from "react";
import { Link } from "react-router";
import { Upload, User as UserIcon, Home } from "lucide-react";
import { UserSelector } from "../components/UserSelector";
import { OrganizationSelector } from "../components/OrganizationSelector";
import { ResumeList } from "../components/ResumeList";
import { ResumeUploadDialog } from "../components/ResumeUploadDialog";
import { resumeApi } from "~/services/api";
import type { Resume } from "~/types/resume";

export function meta({ }: Route.MetaArgs) {
    return [
        { title: "JobTracker - Profile" },
        { name: "description", content: "Manage your resumes and profile settings" },
    ];
}

export default function Profile() {
    const [currentUserId, setCurrentUserId] = useState<string | null>(null);
    const [currentOrganizationId, setCurrentOrganizationId] = useState<string | null>(null);
    const [resumes, setResumes] = useState<Resume[]>([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [isUploadDialogOpen, setIsUploadDialogOpen] = useState(false);

    const loadResumes = async () => {
        if (!currentUserId || !currentOrganizationId) return;

        setLoading(true);
        setError(null);

        try {
            const fetchedResumes = await resumeApi.getUserResumes(currentUserId, currentOrganizationId);
            setResumes(fetchedResumes);
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to load resumes');
            console.error('Error loading resumes:', err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        loadResumes();
    }, [currentUserId, currentOrganizationId]);

    const handleUserSelect = (userId: string) => {
        setCurrentUserId(userId);
    };

    const handleOrganizationSelect = (organizationId: string) => {
        setCurrentOrganizationId(organizationId);
    };

    const handleResumeUploaded = (resume: Resume) => {
        setResumes((prev) => [resume, ...prev]);
    };

    const handleResumeDelete = (resumeId: string) => {
        setResumes((prev) => prev.filter((r) => r.id !== resumeId));
    };

    const handleSetDefault = (resumeId: string) => {
        setResumes((prev) =>
            prev.map((r) => ({
                ...r,
                isDefault: r.id === resumeId,
            }))
        );
    };

    return (
        <div className="min-h-screen bg-gray-50">
            <div className="bg-white border-b border-gray-200">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div className="flex justify-between items-center py-4">
                        <div className="flex items-center">
                            <UserIcon className="w-6 h-6 text-gray-700 mr-3" />
                            <h1 className="text-2xl font-semibold text-gray-900">Profile</h1>
                        </div>
                        <div className="flex items-center space-x-4">
                            <UserSelector
                                selectedUserId={currentUserId}
                                onUserSelect={handleUserSelect}
                            />
                            <OrganizationSelector
                                selectedOrganizationId={currentOrganizationId}
                                onOrganizationSelect={handleOrganizationSelect}
                            />
                            <Link
                                to="/"
                                className="bg-gray-600 hover:bg-gray-700 text-white px-4 py-2 rounded-md text-sm font-medium transition-colors flex items-center gap-2"
                            >
                                <Home className="w-4 h-4" />
                                Dashboard
                            </Link>
                        </div>
                    </div>
                </div>
            </div>

            <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
                {!currentUserId || !currentOrganizationId ? (
                    <div className="text-center py-12">
                        <p className="text-gray-500">Please select a user and organization to continue</p>
                    </div>
                ) : (
                    <>
                        <div className="flex items-center justify-between mb-6">
                            <h2 className="text-xl font-semibold text-gray-900">My Resumes</h2>
                            <button
                                onClick={() => setIsUploadDialogOpen(true)}
                                className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md text-sm font-medium transition-colors flex items-center gap-2"
                            >
                                <Upload className="w-4 h-4" />
                                Upload Resume
                            </button>
                        </div>

                        {error && (
                            <div className="mb-6 bg-red-50 border border-red-200 rounded-md p-4">
                                <div className="text-red-700">Error: {error}</div>
                                <button
                                    onClick={loadResumes}
                                    className="mt-2 text-red-600 hover:text-red-800 text-sm underline"
                                >
                                    Retry
                                </button>
                            </div>
                        )}

                        <ResumeList
                            resumes={resumes}
                            loading={loading}
                            onDelete={handleResumeDelete}
                            onSetDefault={handleSetDefault}
                        />
                    </>
                )}
            </main>

            {isUploadDialogOpen && currentUserId && currentOrganizationId && (
                <ResumeUploadDialog
                    userId={currentUserId}
                    organizationId={currentOrganizationId}
                    onClose={() => setIsUploadDialogOpen(false)}
                    onResumeUploaded={handleResumeUploaded}
                />
            )}
        </div>
    );
}
