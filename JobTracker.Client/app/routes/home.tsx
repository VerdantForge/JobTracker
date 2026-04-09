import type { Route } from "./+types/home";
import { useState, useRef } from "react";
import { ApplicationKanbanBoard } from "../components/ApplicationKanbanBoard";
import type { ApplicationKanbanBoardRef } from "../components/ApplicationKanbanBoard";
import { UserSelector } from "../components/UserSelector";
import { ProtectedRoute } from "../components/ProtectedRoute";
import { Link } from "react-router";
import { Plus, List, User } from "lucide-react";

export function meta({ }: Route.MetaArgs) {
    return [
        { title: "JobTracker - Kanban Board" },
        { name: "description", content: "Track your job applications with a kanban-style board" },
    ];
}

export default function Home() {
    const applicationKanbanBoardRef = useRef<ApplicationKanbanBoardRef>(null);
    const [currentUserId, setCurrentUserId] = useState<string | null>(null);

    const handleApplicationCreated = () => {
        // Refresh the kanban board
        applicationKanbanBoardRef.current?.loadApplications();
    };

    const handleUserSelect = (userId: string) => {
        setCurrentUserId(userId);
        // Optionally refresh the board when user changes
        applicationKanbanBoardRef.current?.loadApplications();
    };

    return (
        <ProtectedRoute>
            <div className="min-h-screen bg-gray-50">
                <div className="bg-white border-b border-gray-200">
                    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                        <div className="flex justify-between items-center py-4">
                            <div className="flex items-center">
                                <h1 className="text-2xl font-semibold text-gray-900">Dashboard</h1>
                                <span className="ml-3 text-sm text-gray-500">Application Kanban</span>
                            </div>
                            <div className="flex items-center space-x-4">
                                <UserSelector
                                    selectedUserId={currentUserId}
                                    onUserSelect={handleUserSelect}
                                    className="mr-4"
                                />
                                <Link
                                    to="/profile"
                                    className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md text-sm font-medium transition-colors flex items-center gap-2"
                                >
                                    <User className="w-4 h-4" />
                                    Profile
                                </Link>
                                <Link
                                    to="/job-postings"
                                    className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-md text-sm font-medium transition-colors flex items-center gap-2"
                                >
                                    <List className="w-4 h-4" />
                                    Browse Jobs
                                </Link>
                            </div>
                        </div>
                    </div>
                </div>

                <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
                    <ApplicationKanbanBoard ref={applicationKanbanBoardRef} />
                </main>
            </div>
        </ProtectedRoute>
    );
}
