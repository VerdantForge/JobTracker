import React, { useState, useEffect } from 'react';
import { Building2, ChevronDown } from 'lucide-react';

interface Organization {
    id: string;
    name: string;
}

interface OrganizationSelectorProps {
    selectedOrganizationId: string | null;
    onOrganizationSelect: (organizationId: string) => void;
    className?: string;
}

export const OrganizationSelector: React.FC<OrganizationSelectorProps> = ({
    selectedOrganizationId,
    onOrganizationSelect,
    className = ''
}) => {
    const [organizations, setOrganizations] = useState<Organization[]>([]);
    const [isOpen, setIsOpen] = useState(false);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const loadOrganizations = async () => {
        try {
            setLoading(true);
            setError(null);

            const response = await fetch('http://localhost:5138/api/organizations');
            if (!response.ok) {
                throw new Error('Failed to load organizations');
            }

            const fetchedOrganizations = await response.json();
            setOrganizations(fetchedOrganizations);

            // Auto-select the first organization if none selected
            if (!selectedOrganizationId && fetchedOrganizations.length > 0) {
                onOrganizationSelect(fetchedOrganizations[0].id);
            }
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to load organizations');
            console.error('Error loading organizations:', err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        loadOrganizations();
    }, []);

    const selectedOrganization = organizations.find(org => org.id === selectedOrganizationId);

    return (
        <div className={`relative ${className}`}>
            <button
                onClick={() => setIsOpen(!isOpen)}
                className="flex items-center space-x-2 px-3 py-2 bg-white border border-gray-300 rounded-md shadow-sm hover:bg-gray-50 focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
                <Building2 className="w-4 h-4 text-gray-500" />
                <span className="text-sm text-gray-700">
                    {selectedOrganization ? selectedOrganization.name : 'Select Organization'}
                </span>
                <ChevronDown className="w-4 h-4 text-gray-500" />
            </button>

            {isOpen && (
                <div className="absolute top-full left-0 mt-1 w-64 bg-white border border-gray-300 rounded-md shadow-lg z-50">
                    <div className="p-2">
                        <div className="text-xs font-medium text-gray-500 mb-2">Organization</div>

                        {error && (
                            <div className="text-xs text-red-600 mb-2">{error}</div>
                        )}

                        {loading ? (
                            <div className="text-sm text-gray-500 py-2">Loading...</div>
                        ) : (
                            organizations.map(org => (
                                <button
                                    key={org.id}
                                    onClick={() => {
                                        onOrganizationSelect(org.id);
                                        setIsOpen(false);
                                    }}
                                    className={`w-full text-left px-2 py-2 text-sm rounded hover:bg-gray-100 ${selectedOrganizationId === org.id ? 'bg-blue-50 text-blue-700' : 'text-gray-700'
                                        }`}
                                >
                                    <div className="font-medium">{org.name}</div>
                                </button>
                            ))
                        )}

                        {!loading && organizations.length === 0 && (
                            <div className="text-sm text-gray-500 py-2">No organizations available</div>
                        )}
                    </div>
                </div>
            )}
        </div>
    );
};
