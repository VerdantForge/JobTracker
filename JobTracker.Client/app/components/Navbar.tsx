import { Link, useLocation } from "react-router";
import { SignInButton, SignOutButton, SignedIn, SignedOut, UserButton } from "@clerk/react-router";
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

                    {/* User Menu */}
                    <div className="flex items-center space-x-4">
                        <SignedIn>
                            <UserButton
                                afterSignOutUrl="/"
                                appearance={{
                                    elements: {
                                        avatarBox: "w-10 h-10"
                                    }
                                }}
                            />
                        </SignedIn>
                        <SignedOut>
                            <SignInButton mode="modal">
                                <button className="px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded-md hover:bg-blue-700 transition-colors">
                                    Sign In
                                </button>
                            </SignInButton>
                        </SignedOut>
                    </div>
                </div>
            </div>
        </nav>
    );
}
