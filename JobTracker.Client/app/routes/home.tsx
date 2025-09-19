import type { Route } from "./+types/home";
import { useState, useRef } from "react";
import { KanbanBoard } from "../components/KanbanBoard";
import type { KanbanBoardRef } from "../components/KanbanBoard";
import { AddJobDialog } from "../components/AddJobDialog";

export function meta({ }: Route.MetaArgs) {
    return [
        { title: "JobTracker - Kanban Board" },
        { name: "description", content: "Track your job applications with a kanban-style board" },
    ];
}

export default function Home() {
    const [isAddJobDialogOpen, setIsAddJobDialogOpen] = useState(false);
    const kanbanBoardRef = useRef<KanbanBoardRef>(null);

    const handleAddJobClick = () => {
        setIsAddJobDialogOpen(true);
    };

    const handleCloseAddJobDialog = () => {
        setIsAddJobDialogOpen(false);
    };

    const handleJobCreated = () => {
        // Refresh the kanban board
        kanbanBoardRef.current?.loadJobs();
    };

    return (
        <div className="min-h-screen bg-gray-50">
            <header className="bg-white shadow-sm border-b border-gray-200">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div className="flex justify-between items-center py-6">
                        <div className="flex items-center">
                            <h1 className="text-3xl font-bold text-gray-900">JobTracker</h1>
                            <span className="ml-3 text-sm text-gray-500">Kanban Board</span>
                        </div>
                        <div className="flex items-center space-x-4">
                            <button
                                onClick={handleAddJobClick}
                                className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md text-sm font-medium transition-colors"
                            >
                                Add Job
                            </button>
                        </div>
                    </div>
                </div>
            </header>

            <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
                <KanbanBoard ref={kanbanBoardRef} />
            </main>

            {isAddJobDialogOpen && (
                <AddJobDialog
                    onClose={handleCloseAddJobDialog}
                    onJobCreated={handleJobCreated}
                />
            )}
        </div>
    );
}
