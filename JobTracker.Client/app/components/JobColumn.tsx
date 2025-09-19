import React from 'react';
import { useDroppable } from '@dnd-kit/core';
import { SortableContext, verticalListSortingStrategy } from '@dnd-kit/sortable';
import type { JobPosting } from '~/types/job';
import { JobStatus } from '~/types/job';
import { JobCard } from './JobCard';

interface JobColumnProps {
    id: JobStatus;
    title: string;
    color: string;
    jobs: JobPosting[];
    onJobClick: (job: JobPosting) => void;
}

export function JobColumn({ id, title, color, jobs, onJobClick }: JobColumnProps) {
    const { isOver, setNodeRef } = useDroppable({
        id,
    });

    return (
        <div className="flex flex-col min-w-80 max-w-80">
            <div className={`border-2 rounded-t-lg p-4 ${color}`}>
                <div className="flex items-center justify-between">
                    <h3 className="font-semibold text-gray-800">{title}</h3>
                    <span className="bg-white px-2 py-1 rounded-full text-sm font-medium text-gray-600">
                        {jobs.length}
                    </span>
                </div>
            </div>

            <div
                ref={setNodeRef}
                className={`flex-1 border-l-2 border-r-2 border-b-2 rounded-b-lg p-4 space-y-3 min-h-96 transition-colors ${color.replace('bg-', 'border-')
                    } ${isOver ? 'bg-gray-50' : 'bg-white'}`}
            >
                <SortableContext items={jobs.map(job => job.id)} strategy={verticalListSortingStrategy}>
                    {jobs.map(job => (
                        <JobCard
                            key={job.id}
                            job={job}
                            onClick={() => onJobClick(job)}
                        />
                    ))}
                </SortableContext>

                {jobs.length === 0 && (
                    <div className="text-center text-gray-400 py-8">
                        <div className="text-sm">No jobs in this column</div>
                        <div className="text-xs mt-1">Drag jobs here to update their status</div>
                    </div>
                )}
            </div>
        </div>
    );
}
