import type { Route } from "./+types/profile";
import { useState, useEffect, useCallback, useRef } from "react";
import { Link } from "react-router";
import { Upload, User as UserIcon, Home, Save, AlertCircle } from "lucide-react";
import { UserSelector } from "../components/UserSelector";
import { OrganizationSelector } from "../components/OrganizationSelector";
import { ResumeList } from "../components/ResumeList";
import { ResumeUploadDialog } from "../components/ResumeUploadDialog";
import { resumeApi, jobApi } from "~/services/api";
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

    // UserDescription state
    const [userDescription, setUserDescription] = useState<string>('');
    const [userDescriptionLoading, setUserDescriptionLoading] = useState(false);
    const [userDescriptionSaving, setUserDescriptionSaving] = useState(false);
    const [userDescriptionError, setUserDescriptionError] = useState<string | null>(null);
    const [lastSaved, setLastSaved] = useState<Date | null>(null);
    const saveTimeoutRef = useRef<NodeJS.Timeout | null>(null);

    // Basic profile info state
    const [fullName, setFullName] = useState<string>('');
    const [email, setEmail] = useState<string>('');
    const [phone, setPhone] = useState<string>('');
    const [mailingAddress, setMailingAddress] = useState<string>('');
    const [nationalities, setNationalities] = useState<string>('');
    const [vehicleLicences, setVehicleLicences] = useState<string>('');
    const [profileLoading, setProfileLoading] = useState(false);
    const [profileSaving, setProfileSaving] = useState(false);
    const [profileError, setProfileError] = useState<string | null>(null);
    const profileSaveTimeoutRef = useRef<NodeJS.Timeout | null>(null);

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

    const loadUserDescription = async () => {
        if (!currentUserId) return;

        setUserDescriptionLoading(true);
        setProfileLoading(true);
        setUserDescriptionError(null);
        setProfileError(null);

        try {
            const user = await jobApi.getUser(currentUserId);
            setUserDescription(user.userDescription || '');
            setFullName(user.fullName || '');
            setEmail(user.email || '');
            setPhone(user.phone || '');
            setMailingAddress(user.mailingAddress || '');
            setNationalities(user.nationalities || '');
            setVehicleLicences(user.vehicleLicences || '');
        } catch (err) {
            setUserDescriptionError(err instanceof Error ? err.message : 'Failed to load user information');
            setProfileError(err instanceof Error ? err.message : 'Failed to load user information');
            console.error('Error loading user information:', err);
        } finally {
            setUserDescriptionLoading(false);
            setProfileLoading(false);
        }
    };

    const saveUserDescription = useCallback(async (description: string) => {
        if (!currentUserId) return;

        setUserDescriptionSaving(true);
        setUserDescriptionError(null);

        try {
            await jobApi.updateUser(currentUserId, { userDescription: description });
            setLastSaved(new Date());
        } catch (err) {
            setUserDescriptionError(err instanceof Error ? err.message : 'Failed to save user description');
            console.error('Error saving user description:', err);
        } finally {
            setUserDescriptionSaving(false);
        }
    }, [currentUserId]);

    const saveProfileFields = useCallback(async () => {
        if (!currentUserId) return;

        setProfileSaving(true);
        setProfileError(null);

        try {
            await jobApi.updateUser(currentUserId, {
                fullName,
                email,
                phone,
                mailingAddress,
                nationalities,
                vehicleLicences
            });
            setLastSaved(new Date());
        } catch (err) {
            setProfileError(err instanceof Error ? err.message : 'Failed to save profile information');
            console.error('Error saving profile information:', err);
        } finally {
            setProfileSaving(false);
        }
    }, [currentUserId, fullName, email, phone, mailingAddress, nationalities, vehicleLicences]);

    useEffect(() => {
        loadResumes();
        loadUserDescription();
    }, [currentUserId, currentOrganizationId]);

    // Debounced auto-save for user description
    useEffect(() => {
        if (!currentUserId) return;

        // Clear existing timeout
        if (saveTimeoutRef.current) {
            clearTimeout(saveTimeoutRef.current);
        }

        // Set new timeout for auto-save (1.5 seconds after user stops typing)
        saveTimeoutRef.current = setTimeout(() => {
            saveUserDescription(userDescription);
        }, 1500);

        return () => {
            if (saveTimeoutRef.current) {
                clearTimeout(saveTimeoutRef.current);
            }
        };
    }, [userDescription, currentUserId, saveUserDescription]);

    // Debounced auto-save for profile fields
    useEffect(() => {
        if (!currentUserId) return;

        // Clear existing timeout
        if (profileSaveTimeoutRef.current) {
            clearTimeout(profileSaveTimeoutRef.current);
        }

        // Set new timeout for auto-save (1.5 seconds after user stops typing)
        profileSaveTimeoutRef.current = setTimeout(() => {
            saveProfileFields();
        }, 1500);

        return () => {
            if (profileSaveTimeoutRef.current) {
                clearTimeout(profileSaveTimeoutRef.current);
            }
        };
    }, [fullName, email, phone, mailingAddress, nationalities, vehicleLicences, currentUserId, saveProfileFields]);

    const handleUserSelect = (userId: string) => {
        setCurrentUserId(userId);
        // Reset user description and profile fields when user changes
        setUserDescription('');
        setFullName('');
        setEmail('');
        setPhone('');
        setMailingAddress('');
        setNationalities('');
        setVehicleLicences('');
        setLastSaved(null);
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
                        {/* Basic Profile Information Section */}
                        <div className="mb-8">
                            <div className="flex items-center justify-between mb-4">
                                <div>
                                    <h2 className="text-xl font-semibold text-gray-900">Basic Profile Information</h2>
                                    <p className="text-sm text-gray-500 mt-1">
                                        All fields are optional and can be edited at any time.
                                    </p>
                                </div>
                                <div className="flex items-center gap-2 text-sm">
                                    {profileSaving ? (
                                        <div className="flex items-center text-blue-600">
                                            <Save className="w-4 h-4 mr-1 animate-pulse" />
                                            Saving...
                                        </div>
                                    ) : lastSaved ? (
                                        <div className="flex items-center text-green-600">
                                            <Save className="w-4 h-4 mr-1" />
                                            Saved at {lastSaved.toLocaleTimeString()}
                                        </div>
                                    ) : null}
                                </div>
                            </div>

                            {profileError && (
                                <div className="mb-4 bg-red-50 border border-red-200 rounded-md p-4">
                                    <div className="flex items-center text-red-700">
                                        <AlertCircle className="w-4 h-4 mr-2" />
                                        Error: {profileError}
                                    </div>
                                    <button
                                        onClick={loadUserDescription}
                                        className="mt-2 text-red-600 hover:text-red-800 text-sm underline"
                                    >
                                        Retry
                                    </button>
                                </div>
                            )}

                            <div className="bg-white rounded-lg border border-gray-200 shadow-sm p-6">
                                {profileLoading ? (
                                    <div className="p-4 text-center text-gray-500">
                                        Loading profile information...
                                    </div>
                                ) : (
                                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                        <div>
                                            <label htmlFor="fullName" className="block text-sm font-medium text-gray-700 mb-2">
                                                Full Name
                                            </label>
                                            <input
                                                id="fullName"
                                                type="text"
                                                value={fullName}
                                                onChange={(e) => setFullName(e.target.value)}
                                                placeholder="Enter your full name"
                                                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                                                disabled={profileLoading}
                                            />
                                        </div>

                                        <div>
                                            <label htmlFor="email" className="block text-sm font-medium text-gray-700 mb-2">
                                                Email
                                            </label>
                                            <input
                                                id="email"
                                                type="email"
                                                value={email}
                                                onChange={(e) => setEmail(e.target.value)}
                                                placeholder="your.email@example.com"
                                                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                                                disabled={profileLoading}
                                            />
                                        </div>

                                        <div>
                                            <label htmlFor="phone" className="block text-sm font-medium text-gray-700 mb-2">
                                                Phone
                                            </label>
                                            <input
                                                id="phone"
                                                type="tel"
                                                value={phone}
                                                onChange={(e) => setPhone(e.target.value)}
                                                placeholder="+1 (555) 123-4567"
                                                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                                                disabled={profileLoading}
                                            />
                                        </div>

                                        <div>
                                            <label htmlFor="nationalities" className="block text-sm font-medium text-gray-700 mb-2">
                                                Nationalities
                                            </label>
                                            <input
                                                id="nationalities"
                                                type="text"
                                                value={nationalities}
                                                onChange={(e) => setNationalities(e.target.value)}
                                                placeholder="e.g., American, Canadian"
                                                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                                                disabled={profileLoading}
                                            />
                                        </div>

                                        <div>
                                            <label htmlFor="vehicleLicences" className="block text-sm font-medium text-gray-700 mb-2">
                                                Vehicle Licences
                                            </label>
                                            <input
                                                id="vehicleLicences"
                                                type="text"
                                                value={vehicleLicences}
                                                onChange={(e) => setVehicleLicences(e.target.value)}
                                                placeholder="e.g., Class A, Class B"
                                                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                                                disabled={profileLoading}
                                            />
                                        </div>

                                        <div className="md:col-span-2">
                                            <label htmlFor="mailingAddress" className="block text-sm font-medium text-gray-700 mb-2">
                                                Mailing Address
                                            </label>
                                            <textarea
                                                id="mailingAddress"
                                                value={mailingAddress}
                                                onChange={(e) => setMailingAddress(e.target.value)}
                                                placeholder="Enter your mailing address"
                                                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 resize-vertical"
                                                rows={3}
                                                disabled={profileLoading}
                                            />
                                        </div>
                                    </div>
                                )}
                            </div>
                            <p className="mt-2 text-xs text-gray-400">
                                Changes are automatically saved after you stop typing
                            </p>
                        </div>

                        {/* User Description Section */}
                        <div className="mb-8">
                            <div className="flex items-center justify-between mb-4">
                                <div>
                                    <h2 className="text-xl font-semibold text-gray-900">User Profile Description</h2>
                                    <p className="text-sm text-gray-500 mt-1">
                                        Optional profile information used by bot services. Can be formatted as YAML or plain text.
                                    </p>
                                </div>
                                <div className="flex items-center gap-2 text-sm">
                                    {userDescriptionSaving ? (
                                        <div className="flex items-center text-blue-600">
                                            <Save className="w-4 h-4 mr-1 animate-pulse" />
                                            Saving...
                                        </div>
                                    ) : lastSaved ? (
                                        <div className="flex items-center text-green-600">
                                            <Save className="w-4 h-4 mr-1" />
                                            Saved at {lastSaved.toLocaleTimeString()}
                                        </div>
                                    ) : null}
                                </div>
                            </div>

                            {userDescriptionError && (
                                <div className="mb-4 bg-red-50 border border-red-200 rounded-md p-4">
                                    <div className="flex items-center text-red-700">
                                        <AlertCircle className="w-4 h-4 mr-2" />
                                        Error: {userDescriptionError}
                                    </div>
                                    <button
                                        onClick={loadUserDescription}
                                        className="mt-2 text-red-600 hover:text-red-800 text-sm underline"
                                    >
                                        Retry
                                    </button>
                                </div>
                            )}

                            <div className="bg-white rounded-lg border border-gray-200 shadow-sm">
                                {userDescriptionLoading ? (
                                    <div className="p-4 text-center text-gray-500">
                                        Loading user description...
                                    </div>
                                ) : (
                                    <textarea
                                        value={userDescription}
                                        onChange={(e) => setUserDescription(e.target.value)}
                                        placeholder="Enter your profile description here. This can be plain text or YAML format.&#10;&#10;Example YAML format:&#10;values:&#10;  - Value 1&#10;  - Value 2&#10;skills:&#10;  - Skill A&#10;  - Skill B&#10;career_ambitions:&#10;  - Goal 1&#10;  - Goal 2"
                                        className="w-full p-4 font-mono text-sm border-0 rounded-lg focus:ring-2 focus:ring-blue-500 focus:outline-none resize-vertical"
                                        rows={12}
                                        disabled={userDescriptionLoading}
                                    />
                                )}
                            </div>
                            <p className="mt-2 text-xs text-gray-400">
                                Changes are automatically saved after you stop typing
                            </p>
                        </div>

                        {/* Resumes Section */}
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
