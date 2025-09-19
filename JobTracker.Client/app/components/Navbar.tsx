import { Link, useLocation } from "react-router";
import { Home, List, Briefcase } from "lucide-react";

export function Navbar() {
    const location = useLocation();

    const navItems = [
        {
            to: "/",
            label: "Dashboard",
            icon: Home,
            description: "Job Applications Kanban"
        },
        {
            to: "/job-postings",
            label: "Job Postings",
            icon: List,
            description: "Browse Available Jobs"
        }
    ];

    return (
        <nav className="bg-white shadow-sm border-b border-gray-200 sticky top-0 z-50">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div className="flex justify-between items-center h-16">
                    {/* Logo/Brand */}
                    <div className="flex items-center">
                        <Link to="/" className="flex items-center space-x-2">
                            <Briefcase className="w-8 h-8 text-blue-600" />
                            <span className="text-xl font-bold text-gray-900">JobTracker</span>
                        </Link>
                    </div>

                    {/* Navigation Links */}
                    <div className="hidden md:flex items-center space-x-1">
                        {navItems.map((item) => {
                            const Icon = item.icon;
                            const isActive = location.pathname === item.to;

                            return (
                                <Link
                                    key={item.to}
                                    to={item.to}
                                    className={`
                                        flex items-center space-x-2 px-4 py-2 rounded-md text-sm font-medium transition-colors
                                        ${isActive
                                            ? 'bg-blue-100 text-blue-700 border border-blue-200'
                                            : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
                                        }
                                    `}
                                >
                                    <Icon className="w-4 h-4" />
                                    <span>{item.label}</span>
                                </Link>
                            );
                        })}
                    </div>

                    {/* Mobile menu button */}
                    <div className="md:hidden">
                        <div className="flex flex-col space-y-1">
                            {navItems.map((item) => {
                                const Icon = item.icon;
                                const isActive = location.pathname === item.to;

                                return (
                                    <Link
                                        key={item.to}
                                        to={item.to}
                                        className={`
                                            flex items-center space-x-2 px-3 py-2 rounded-md text-xs font-medium transition-colors
                                            ${isActive
                                                ? 'bg-blue-100 text-blue-700'
                                                : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
                                            }
                                        `}
                                    >
                                        <Icon className="w-3 h-3" />
                                        <span className="sr-only md:not-sr-only">{item.label}</span>
                                    </Link>
                                );
                            })}
                        </div>
                    </div>
                </div>
            </div>
        </nav>
    );
}
