import React, { useState, useEffect, forwardRef, useImperativeHandle } from 'react';
import {
    DndContext,
    DragOverlay,
    PointerSensor,
    useSensor,
    useSensors,
} from '@dnd-kit/core';
import type { DragEndEvent, DragStartEvent } from '@dnd-kit/core';
import { SortableContext, verticalListSortingStrategy } from '@dnd-kit/sortable';
import type { JobApplication } from '~/types/jobApplication';
import { ApplicationStatus, getApplicationStatusDisplayName, getApplicationStatusColor } from '~/types/jobApplication';
import { jobApi, updateApplicationStatus } from '~/services/api';
import { useApi } from '~/contexts/ApiContext';
import { ApplicationCard } from './ApplicationCard';
import { ApplicationColumn } from './ApplicationColumn';
import { ApplicationDetailsDialog } from './ApplicationDetailsDialog';

interface ApplicationKanbanBoardProps {
    className?: string;
}

export interface ApplicationKanbanBoardRef {
    loadApplications: () => void;
}

const COLUMN_CONFIG = [
    { id: ApplicationStatus.Draft, title: getApplicationStatusDisplayName(ApplicationStatus.Draft), color: getApplicationStatusColor(ApplicationStatus.Draft) },
    { id: ApplicationStatus.Preparing, title: getApplicationStatusDisplayName(ApplicationStatus.Preparing), color: getApplicationStatusColor(ApplicationStatus.Preparing) },
    { id: ApplicationStatus.Submitted, title: getApplicationStatusDisplayName(ApplicationStatus.Submitted), color: getApplicationStatusColor(ApplicationStatus.Submitted) },
    { id: ApplicationStatus.Screening, title: getApplicationStatusDisplayName(ApplicationStatus.Screening), color: getApplicationStatusColor(ApplicationStatus.Screening) },
    { id: ApplicationStatus.Interviewing, title: getApplicationStatusDisplayName(ApplicationStatus.Interviewing), color: getApplicationStatusColor(ApplicationStatus.Interviewing) },
    { id: ApplicationStatus.Offer, title: getApplicationStatusDisplayName(ApplicationStatus.Offer), color: getApplicationStatusColor(ApplicationStatus.Offer) },
    { id: ApplicationStatus.Hired, title: getApplicationStatusDisplayName(ApplicationStatus.Hired), color: getApplicationStatusColor(ApplicationStatus.Hired) },
    { id: ApplicationStatus.Rejected, title: getApplicationStatusDisplayName(ApplicationStatus.Rejected), color: getApplicationStatusColor(ApplicationStatus.Rejected) },
    { id: ApplicationStatus.Withdrawn, title: getApplicationStatusDisplayName(ApplicationStatus.Withdrawn), color: getApplicationStatusColor(ApplicationStatus.Withdrawn) },
];

export const ApplicationKanbanBoard = forwardRef<ApplicationKanbanBoardRef, ApplicationKanbanBoardProps>(({ className = '' }, ref) => {
    const apiClient = useApi();
    const [applications, setApplications] = useState<JobApplication[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const [activeApplication, setActiveApplication] = useState<JobApplication | null>(null);
    const [selectedApplication, setSelectedApplication] = useState<JobApplication | null>(null);

    const sensors = useSensors(
        useSensor(PointerSensor, {
            activationConstraint: {
                distance: 8,
            },
        })
    );

    const loadApplications = async () => {
        try {
            setLoading(true);
            const applicationsData = await jobApi.getJobApplications(apiClient);
            setApplications(applicationsData);
            setError(null);
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to load applications');
        } finally {
            setLoading(false);
        }
    };

    useImperativeHandle(ref, () => ({
        loadApplications
    }));

    useEffect(() => {
        loadApplications();
    }, []);

    const handleDragStart = (event: DragStartEvent) => {
        const { active } = event;
        const application = applications.find(app => app.id === active.id);
        setActiveApplication(application || null);
    };

    const handleDragEnd = async (event: DragEndEvent) => {
        const { active, over } = event;
        setActiveApplication(null);

        if (!over) return;

        const applicationId = active.id as string;
        const newStatus = over.id as ApplicationStatus;

        const application = applications.find(app => app.id === applicationId);
        if (!application || application.status === newStatus) return;

        // Update local state immediately for better UX
        setApplications(prevApplications =>
            prevApplications.map(app =>
                app.id === applicationId ? { ...app, status: newStatus } : app
            )
        );

        // Update in backend
        try {
            await updateApplicationStatus(apiClient, applicationId, newStatus);
        } catch (err) {
            // Revert local state on error
            setApplications(prevApplications =>
                prevApplications.map(app =>
                    app.id === applicationId ? { ...app, status: application.status } : app
                )
            );
            setError(err instanceof Error ? err.message : 'Failed to update application status');
        }
    };

    const getApplicationsForStatus = (status: ApplicationStatus) => {
        return applications.filter(application => application.status === status);
    };

    const handleApplicationClick = (application: JobApplication) => {
        setSelectedApplication(application);
    };

    const handleCloseDialog = () => {
        setSelectedApplication(null);
    };

    if (loading) {
        return (
            <div className="flex items-center justify-center h-64">
                <div className="text-lg text-gray-600">Loading applications...</div>
            </div>
        );
    }

    if (error) {
        return (
            <div className="flex flex-col items-center justify-center h-64 text-red-600">
                <div className="text-lg font-semibold">Error loading applications</div>
                <div className="text-sm">{error}</div>
                <button
                    onClick={loadApplications}
                    className="mt-4 px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 transition-colors"
                >
                    Retry
                </button>
            </div>
        );
    }

    return (
        <div className={`h-full ${className}`}>
            <DndContext sensors={sensors} onDragStart={handleDragStart} onDragEnd={handleDragEnd}>
                <div className="flex gap-6 h-full overflow-x-auto pb-4">
                    {COLUMN_CONFIG.map(column => {
                        const columnApplications = getApplicationsForStatus(column.id);
                        return (
                            <ApplicationColumn
                                key={column.id}
                                id={column.id}
                                title={column.title}
                                color={column.color}
                                applications={columnApplications}
                                onApplicationClick={handleApplicationClick}
                            />
                        );
                    })}
                </div>

                <DragOverlay>
                    {activeApplication && (
                        <ApplicationCard application={activeApplication} isDragging />
                    )}
                </DragOverlay>
            </DndContext>

            {selectedApplication && (
                <ApplicationDetailsDialog
                    application={selectedApplication}
                    onClose={handleCloseDialog}
                    onApplicationUpdate={loadApplications}
                />
            )}
        </div>
    );
});
