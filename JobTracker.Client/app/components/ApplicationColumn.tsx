import React from 'react';
import { useDroppable } from '@dnd-kit/core';
import { SortableContext, verticalListSortingStrategy } from '@dnd-kit/sortable';
import type { JobApplication } from '~/types/jobApplication';
import type { ApplicationStatus } from '~/types/jobApplication';
import { ApplicationCard } from './ApplicationCard';

interface ApplicationColumnProps {
    id: ApplicationStatus;
    title: string;
    color: string;
    applications: JobApplication[];
    onApplicationClick: (application: JobApplication) => void;
}

export const ApplicationColumn: React.FC<ApplicationColumnProps> = ({
    id,
    title,
    color,
    applications,
    onApplicationClick
}) => {
    const { setNodeRef, isOver } = useDroppable({
        id: id,
        data: {
            type: 'column',
            status: id,
        },
    });

    return (
        <div className="flex flex-col min-w-[300px] w-80 h-full">
            {/* Column Header */}
            <div className={`
                flex items-center justify-between p-4 rounded-t-lg border-2 border-b-0
                ${color}
                ${isOver ? 'border-blue-400 bg-blue-50' : ''}
            `}>
                <h3 className="font-semibold text-gray-800">{title}</h3>
                <span className="bg-white bg-opacity-70 text-gray-700 text-sm font-medium px-2 py-1 rounded-full">
                    {applications.length}
                </span>
            </div>

            {/* Column Content */}
            <div
                ref={setNodeRef}
                className={`
                    flex-1 p-4 border-2 border-t-0 rounded-b-lg bg-gray-50 min-h-[400px]
                    ${color.replace('bg-', 'border-').replace('-100', '-200')}
                    ${isOver ? 'border-blue-400 bg-blue-50' : ''}
                `}
            >
                <SortableContext items={applications.map(app => app.id)} strategy={verticalListSortingStrategy}>
                    <div className="space-y-3">
                        {applications.map((application) => (
                            <ApplicationCard
                                key={application.id}
                                application={application}
                                onClick={onApplicationClick}
                            />
                        ))}

                        {applications.length === 0 && (
                            <div className="text-center py-8 text-gray-400">
                                <div className="text-sm">No applications</div>
                                <div className="text-xs mt-1">Drag applications here</div>
                            </div>
                        )}
                    </div>
                </SortableContext>
            </div>
        </div>
    );
};
