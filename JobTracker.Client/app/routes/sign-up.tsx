import { SignUp } from "@clerk/react-router";

export default function SignUpPage() {
    return (
        <div className="min-h-screen flex items-center justify-center bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
            <div className="max-w-md w-full">
                <div className="text-center mb-8">
                    <h2 className="text-3xl font-bold text-gray-900">Join JobTracker</h2>
                    <p className="mt-2 text-gray-600">Create an account to start tracking your applications</p>
                </div>
                <SignUp
                    afterSignUpUrl="/"
                    signInUrl="/sign-in"
                    appearance={{
                        elements: {
                            rootBox: "mx-auto",
                            card: "shadow-xl"
                        }
                    }}
                />
            </div>
        </div>
    );
}
