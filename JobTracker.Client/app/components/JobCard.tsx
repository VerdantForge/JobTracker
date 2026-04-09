import React from 'react';
import { useSortable } from '@dnd-kit/sortable';
import { CSS } from '@dnd-kit/utilities';
import type { JobPosting, ApplicationType, ContractType } from '~/types/job';
import { ApplicationType as AppType, ContractType as ContType } from '~/types/job';
import { Building2, MapPin, Clock, DollarSign } from 'lucide-react';
import { clsx } from 'clsx';

interface JobCardProps {
    job: JobPosting;
    onClick?: () => void;
    isDragging?: boolean;
}

const APPLICATION_TYPE_LABELS = {
    [AppType.LinkedInEasyApply]: 'LinkedIn Easy Apply',
    [AppType.ExternalPortal]: 'External Portal',
    [AppType.InternalATS]: 'Internal ATS',
    [AppType.GenericForm]: 'Generic Form',
};

const CONTRACT_TYPE_LABELS = {
    [ContType.Permanent]: 'Permanent',
    [ContType.Internship]: 'Internship',
    [ContType.Contractor]: 'Contractor',
    [ContType.FixedTerm]: 'Fixed Term',
};

export function JobCard({ job, onClick, isDragging = false }: JobCardProps) {
    const {
        attributes,
        listeners,
        setNodeRef,
        transform,
        transition,
        isDragging: isDraggingFromSortable,
    } = useSortable({ id: job.id });

    const style = {
        transform: CSS.Transform.toString(transform),
        transition,
    };

    const formatSalary = (salary: JobPosting['salaryRange']) => {
        if (!salary) return null;
        const min = salary.minAmount.toLocaleString();
        const max = salary.maxAmount.toLocaleString();
        return `${salary.currency} ${min} - ${max} / ${salary.period}`;
    };

    const formatDate = (dateString: string) => {
        return new Date(dateString).toLocaleDateString();
    };

    return (
        <div
            ref={setNodeRef}
            style={style}
            {...attributes}
            {...listeners}
            onClick={onClick}
            className={clsx(
                'bg-white border border-gray-200 rounded-lg p-4 shadow-sm hover:shadow-md transition-shadow cursor-pointer',
                'space-y-3',
                (isDragging || isDraggingFromSortable) && 'opacity-50 rotate-2 shadow-lg z-50',
            )}
        >
            <div className="space-y-2">
                <h4 className="font-semibold text-gray-900 line-clamp-2">{job.title}</h4>

                {job.company && (
                    <div className="flex items-center text-sm text-gray-600">
                        <Building2 className="h-4 w-4 mr-1 flex-shrink-0" />
                        <span className="truncate">{job.company.name}</span>
                    </div>
                )}

                {job.location && (
                    <div className="flex items-center text-sm text-gray-600">
                        <MapPin className="h-4 w-4 mr-1 flex-shrink-0" />
                        <span className="truncate">{job.location}</span>
                    </div>
                )}
            </div>

            <div className="space-y-2">
                {job.contractType !== undefined && (
                    <div className="flex items-center text-sm text-gray-600">
                        <Clock className="h-4 w-4 mr-1 flex-shrink-0" />
                        <span>{CONTRACT_TYPE_LABELS[job.contractType]}</span>
                        {job.workloadFte && (
                            <span className="ml-1">({Math.round(job.workloadFte * 100)}%)</span>
                        )}
                    </div>
                )}

                {job.salaryRange && (
                    <div className="flex items-center text-sm text-gray-600">
                        <DollarSign className="h-4 w-4 mr-1 flex-shrink-0" />
                        <span className="truncate">{formatSalary(job.salaryRange)}</span>
                    </div>
                )}
            </div>

            <div className="flex items-center justify-between text-xs text-gray-500">
                <div>
                    {job.applicationType !== undefined && (
                        <span className="bg-gray-100 px-2 py-1 rounded">
                            {APPLICATION_TYPE_LABELS[job.applicationType]}
                        </span>
                    )}
                </div>

                {job.publishedAt && (
                    <span>Published {formatDate(job.publishedAt)}</span>
                )}
            </div>

            {job.description && (
                <div className="text-sm text-gray-600 line-clamp-2">
                    {job.description}
                </div>
            )}
        </div>
    );
}
