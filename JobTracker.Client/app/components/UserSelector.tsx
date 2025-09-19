import React, { useState, useEffect } from 'react';
import { User, Plus, ChevronDown } from 'lucide-react';
import { jobApi } from '~/services/api';
import type { User as UserType } from '~/types/jobApplication';

interface UserSelectorProps {
    selectedUserId: string | null;
    onUserSelect: (userId: string) => void;
    className?: string;
}

export const UserSelector: React.FC<UserSelectorProps> = ({
    selectedUserId,
    onUserSelect,
    className = ''
}) => {
    const [users, setUsers] = useState<UserType[]>([]);
    const [isOpen, setIsOpen] = useState(false);
    const [isCreating, setIsCreating] = useState(false);
    const [newUserData, setNewUserData] = useState({
        email: '',
        firstName: '',
        lastName: ''
    });
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const loadUsers = async () => {
        try {
            // For now, we'll create a mock user since the Users API might not be fully implemented
            // In a real app, this would be: const users = await jobApi.getUsers();
            const mockUsers: UserType[] = [
                {
                    id: '00000000-0000-0000-0000-000000000001',
                    organizationId: '00000000-0000-0000-0000-000000000001',
                    email: 'john.doe@example.com',
                    firstName: 'John',
                    lastName: 'Doe',
                    role: 1, // User role
                    isActive: true,
                    externalIds: [],
                    createdAt: new Date().toISOString(),
                    updatedAt: new Date().toISOString()
                }
            ];
            setUsers(mockUsers);

            // Auto-select the first user if none selected
            if (!selectedUserId && mockUsers.length > 0) {
                onUserSelect(mockUsers[0].id);
            }
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to load users');
        }
    };

    useEffect(() => {
        loadUsers();
    }, []);

    const selectedUser = users.find(user => user.id === selectedUserId);

    const handleCreateUser = async () => {
        if (!newUserData.email || !newUserData.firstName || !newUserData.lastName) {
            setError('All fields are required');
            return;
        }

        setLoading(true);
        setError(null);

        try {
            // For testing, create a mock user
            const newUser: UserType = {
                id: `user-${Date.now()}`,
                organizationId: '00000000-0000-0000-0000-000000000001',
                email: newUserData.email,
                firstName: newUserData.firstName,
                lastName: newUserData.lastName,
                role: 1,
                isActive: true,
                externalIds: [],
                createdAt: new Date().toISOString(),
                updatedAt: new Date().toISOString()
            };

            setUsers(prev => [...prev, newUser]);
            onUserSelect(newUser.id);
            setIsCreating(false);
            setNewUserData({ email: '', firstName: '', lastName: '' });
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to create user');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className={`relative ${className}`}>
            <button
                onClick={() => setIsOpen(!isOpen)}
                className="flex items-center space-x-2 px-3 py-2 bg-white border border-gray-300 rounded-md shadow-sm hover:bg-gray-50 focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
                <User className="w-4 h-4 text-gray-500" />
                <span className="text-sm text-gray-700">
                    {selectedUser ? `${selectedUser.firstName} ${selectedUser.lastName}` : 'Select User'}
                </span>
                <ChevronDown className="w-4 h-4 text-gray-500" />
            </button>

            {isOpen && (
                <div className="absolute top-full left-0 mt-1 w-64 bg-white border border-gray-300 rounded-md shadow-lg z-50">
                    <div className="p-2">
                        <div className="text-xs font-medium text-gray-500 mb-2">Current User</div>

                        {users.map(user => (
                            <button
                                key={user.id}
                                onClick={() => {
                                    onUserSelect(user.id);
                                    setIsOpen(false);
                                }}
                                className={`w-full text-left px-2 py-2 text-sm rounded hover:bg-gray-100 ${selectedUserId === user.id ? 'bg-blue-50 text-blue-700' : 'text-gray-700'
                                    }`}
                            >
                                <div className="font-medium">{user.firstName} {user.lastName}</div>
                                <div className="text-xs text-gray-500">{user.email}</div>
                            </button>
                        ))}

                        <div className="border-t border-gray-200 mt-2 pt-2">
                            {!isCreating ? (
                                <button
                                    onClick={() => setIsCreating(true)}
                                    className="flex items-center space-x-2 w-full px-2 py-2 text-sm text-blue-600 hover:bg-blue-50 rounded"
                                >
                                    <Plus className="w-4 h-4" />
                                    <span>Add New User</span>
                                </button>
                            ) : (
                                <div className="space-y-2">
                                    <div className="text-xs font-medium text-gray-500">Create New User</div>
                                    <input
                                        type="text"
                                        placeholder="First Name"
                                        value={newUserData.firstName}
                                        onChange={(e) => setNewUserData(prev => ({ ...prev, firstName: e.target.value }))}
                                        className="w-full px-2 py-1 text-sm border border-gray-300 rounded focus:ring-1 focus:ring-blue-500 focus:border-blue-500"
                                    />
                                    <input
                                        type="text"
                                        placeholder="Last Name"
                                        value={newUserData.lastName}
                                        onChange={(e) => setNewUserData(prev => ({ ...prev, lastName: e.target.value }))}
                                        className="w-full px-2 py-1 text-sm border border-gray-300 rounded focus:ring-1 focus:ring-blue-500 focus:border-blue-500"
                                    />
                                    <input
                                        type="email"
                                        placeholder="Email"
                                        value={newUserData.email}
                                        onChange={(e) => setNewUserData(prev => ({ ...prev, email: e.target.value }))}
                                        className="w-full px-2 py-1 text-sm border border-gray-300 rounded focus:ring-1 focus:ring-blue-500 focus:border-blue-500"
                                    />
                                    {error && (
                                        <div className="text-xs text-red-600">{error}</div>
                                    )}
                                    <div className="flex space-x-2">
                                        <button
                                            onClick={handleCreateUser}
                                            disabled={loading}
                                            className="flex-1 px-2 py-1 text-xs bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50"
                                        >
                                            {loading ? 'Creating...' : 'Create'}
                                        </button>
                                        <button
                                            onClick={() => {
                                                setIsCreating(false);
                                                setError(null);
                                                setNewUserData({ email: '', firstName: '', lastName: '' });
                                            }}
                                            className="flex-1 px-2 py-1 text-xs bg-gray-300 text-gray-700 rounded hover:bg-gray-400"
                                        >
                                            Cancel
                                        </button>
                                    </div>
                                </div>
                            )}
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
};
