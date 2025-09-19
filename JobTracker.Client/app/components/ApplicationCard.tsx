import React from 'react';
import { useSortable } from '@dnd-kit/sortable';
import { CSS } from '@dnd-kit/utilities';
import type { JobApplication } from '~/types/jobApplication';
import { getApplicationStatusDisplayName } from '~/types/jobApplication';
import { Building2, MapPin, Clock, User, Calendar } from 'lucide-react';

interface ApplicationCardProps {
    application: JobApplication;
    isDragging?: boolean;
    onClick?: (application: JobApplication) => void;
}

export const ApplicationCard: React.FC<ApplicationCardProps> = ({
    application,
    isDragging = false,
    onClick
}) => {
    const {
        attributes,
        listeners,
        setNodeRef,
        transform,
        transition,
        isDragging: isSortableDragging,
    } = useSortable({
        id: application.id,
        data: {
            type: 'application',
            application,
        },
    });

    const style = {
        transform: CSS.Transform.toString(transform),
        transition,
    };

    const formatDate = (dateString?: string) => {
        if (!dateString) return null;
        return new Date(dateString).toLocaleDateString();
    };

    const formatSalary = (min?: number, max?: number, currency?: string) => {
        if (!min && !max) return null;
        if (min && max) {
            return `${currency || 'USD'} ${min.toLocaleString()}-${max.toLocaleString()}`;
        }
        if (min) {
            return `${currency || 'USD'} ${min.toLocaleString()}+`;
        }
        if (max) {
            return `up to ${currency || 'USD'} ${max.toLocaleString()}`;
        }
        return null;
    };

    const handleClick = () => {
        if (onClick && !isDragging && !isSortableDragging) {
            onClick(application);
        }
    };

    return (
        <div
            ref={setNodeRef}
            style={style}
            {...attributes}
            {...listeners}
            onClick={handleClick}
            className={`
                bg-white rounded-lg shadow-sm border border-gray-200 p-4 cursor-pointer
                hover:shadow-md transition-shadow duration-200
                ${isDragging || isSortableDragging ? 'opacity-50 rotate-3 shadow-lg' : ''}
            `}
        >
            <div className="space-y-3">
                {/* Title and Status */}
                <div>
                    <h3 className="font-semibold text-gray-900 text-sm line-clamp-2">
                        {application.title}
                    </h3>
                    <span className="inline-block mt-1 px-2 py-1 text-xs rounded-full bg-blue-100 text-blue-800">
                        {getApplicationStatusDisplayName(application.status)}
                    </span>
                </div>

                {/* Job Details */}
                {application.jobPosting && (
                    <div className="space-y-1">
                        {application.jobPosting.company && (
                            <div className="flex items-center text-gray-600 text-sm">
                                <Building2 className="w-3 h-3 mr-1 flex-shrink-0" />
                                <span className="truncate">{application.jobPosting.company.name}</span>
                            </div>
                        )}

                        {application.jobPosting.location && (
                            <div className="flex items-center text-gray-600 text-sm">
                                <MapPin className="w-3 h-3 mr-1 flex-shrink-0" />
                                <span className="truncate">{application.jobPosting.location}</span>
                            </div>
                        )}
                    </div>
                )}

                {/* Application Details */}
                <div className="space-y-1">
                    {application.applicationSource && (
                        <div className="flex items-center text-gray-600 text-sm">
                            <User className="w-3 h-3 mr-1 flex-shrink-0" />
                            <span className="truncate">{application.applicationSource}</span>
                        </div>
                    )}

                    {application.submittedAt && (
                        <div className="flex items-center text-gray-600 text-sm">
                            <Calendar className="w-3 h-3 mr-1 flex-shrink-0" />
                            <span className="truncate">Applied {formatDate(application.submittedAt)}</span>
                        </div>
                    )}

                    {application.interviewDate && (
                        <div className="flex items-center text-orange-600 text-sm">
                            <Calendar className="w-3 h-3 mr-1 flex-shrink-0" />
                            <span className="truncate">Interview {formatDate(application.interviewDate)}</span>
                        </div>
                    )}

                    {application.nextFollowUpAt && (
                        <div className="flex items-center text-purple-600 text-sm">
                            <Clock className="w-3 h-3 mr-1 flex-shrink-0" />
                            <span className="truncate">Follow up {formatDate(application.nextFollowUpAt)}</span>
                        </div>
                    )}
                </div>

                {/* Salary Expectations */}
                {(application.expectedSalaryMin || application.expectedSalaryMax) && (
                    <div className="pt-2 border-t border-gray-100">
                        <div className="text-xs text-green-600 font-medium">
                            {formatSalary(application.expectedSalaryMin, application.expectedSalaryMax, application.salaryCurrency)}
                        </div>
                    </div>
                )}

                {/* Notes Preview */}
                {application.notes && (
                    <div className="pt-2 border-t border-gray-100">
                        <p className="text-xs text-gray-500 line-clamp-2">
                            {application.notes}
                        </p>
                    </div>
                )}

                {/* Timestamps */}
                <div className="pt-2 border-t border-gray-100">
                    <div className="flex justify-between text-xs text-gray-400">
                        <span>Created {formatDate(application.createdAt)}</span>
                        {application.statusChangedAt && (
                            <span>Updated {formatDate(application.statusChangedAt)}</span>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
};
