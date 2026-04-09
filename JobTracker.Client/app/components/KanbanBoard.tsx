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
import type { JobPosting } from '~/types/job';
import { JobStatus } from '~/types/job';
import { jobApi, updateJobStatus } from '~/services/api';
import { useApi } from '~/contexts/ApiContext';
import { JobCard } from './JobCard';
import { JobColumn } from './JobColumn';
import { JobDetailsDialog } from './JobDetailsDialog';
import { Plus } from 'lucide-react';

interface KanbanBoardProps {
    className?: string;
}

export interface KanbanBoardRef {
    loadJobs: () => void;
}

const COLUMN_CONFIG = [
    { id: JobStatus.ToApply, title: 'To Apply', color: 'bg-blue-100 border-blue-300' },
    { id: JobStatus.Applied, title: 'Applied', color: 'bg-yellow-100 border-yellow-300' },
    { id: JobStatus.Interview, title: 'Interview', color: 'bg-purple-100 border-purple-300' },
    { id: JobStatus.Offer, title: 'Offer', color: 'bg-green-100 border-green-300' },
    { id: JobStatus.Rejected, title: 'Rejected', color: 'bg-red-100 border-red-300' },
    { id: JobStatus.Withdrawn, title: 'Withdrawn', color: 'bg-gray-100 border-gray-300' },
];

export const KanbanBoard = forwardRef<KanbanBoardRef, KanbanBoardProps>(({ className = '' }, ref) => {
    const apiClient = useApi();
    const [jobs, setJobs] = useState<JobPosting[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const [activeJob, setActiveJob] = useState<JobPosting | null>(null);
    const [selectedJob, setSelectedJob] = useState<JobPosting | null>(null);

    const sensors = useSensors(
        useSensor(PointerSensor, {
            activationConstraint: {
                distance: 8,
            },
        })
    );

    const loadJobs = async () => {
        try {
            setLoading(true);
            const jobsData = await jobApi.getJobPostings(apiClient);
            setJobs(jobsData);
            setError(null);
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to load jobs');
        } finally {
            setLoading(false);
        }
    };

    useImperativeHandle(ref, () => ({
        loadJobs
    }));

    useEffect(() => {
        loadJobs();
    }, []);

    const handleDragStart = (event: DragStartEvent) => {
        const { active } = event;
        const job = jobs.find(j => j.id === active.id);
        setActiveJob(job || null);
    };

    const handleDragEnd = (event: DragEndEvent) => {
        const { active, over } = event;
        setActiveJob(null);

        if (!over) return;

        const jobId = active.id as string;
        const newStatus = over.id as JobStatus;

        const job = jobs.find(j => j.id === jobId);
        if (!job || job.status === newStatus) return;

        // Update local state immediately for better UX
        setJobs(prevJobs =>
            prevJobs.map(j =>
                j.id === jobId ? { ...j, status: newStatus } : j
            )
        );

        // Update in localStorage
        updateJobStatus(apiClient, jobId, newStatus);
    };

    const getJobsForStatus = (status: JobStatus) => {
        return jobs.filter(job => job.status === status);
    };

    const handleJobClick = (job: JobPosting) => {
        setSelectedJob(job);
    };

    const handleCloseDialog = () => {
        setSelectedJob(null);
    };

    if (loading) {
        return (
            <div className="flex items-center justify-center h-64">
                <div className="text-lg text-gray-600">Loading jobs...</div>
            </div>
        );
    }

    if (error) {
        return (
            <div className="flex flex-col items-center justify-center h-64 text-red-600">
                <div className="text-lg font-semibold">Error loading jobs</div>
                <div className="text-sm">{error}</div>
                <button
                    onClick={loadJobs}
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
                        const columnJobs = getJobsForStatus(column.id);
                        return (
                            <JobColumn
                                key={column.id}
                                id={column.id}
                                title={column.title}
                                color={column.color}
                                jobs={columnJobs}
                                onJobClick={handleJobClick}
                            />
                        );
                    })}
                </div>

                <DragOverlay>
                    {activeJob && (
                        <JobCard job={activeJob} isDragging />
                    )}
                </DragOverlay>
            </DndContext>

            {selectedJob && (
                <JobDetailsDialog
                    job={selectedJob}
                    onClose={handleCloseDialog}
                    onJobUpdate={loadJobs}
                />
            )}
        </div>
    );
});
