"use client";

import React, { use } from 'react';
import { WorkflowIcon } from '@/components/ui/icons';

import { useSession } from '@/contexts/SessionContext';

// A simple, reusable Button component defined outside the main App component
// to prevent re-creation on every render, following React best practices.
const Button: React.FC<{
  onClick: () => void;
  className?: string;
  children: React.ReactNode;
}> = ({ onClick, className, children }) => {
  return (
    <button
      onClick={onClick}
      className={`px-5 py-2.5 rounded-lg font-semibold text-sm transition-all duration-300 focus:outline-none focus:ring-4 ${className}`}
    >
      {children}
    </button>
  );
};

export default function App() {
  const { setIsCreatingNetwork } = useSession();

  const handleCreateNetwork = () => {
    setIsCreatingNetwork(true);
  };

  return (
    <main className="flex flex-col h-screen bg-[#0C0D10] text-white">
      {/* 
        This is the main content area, styled to be a welcome/placeholder screen.
        The header has been removed as per the user's request to match the desired styling.
      */}
      <div className="flex-grow p-6 flex flex-col items-center justify-center bg-zinc-900/30">
        <div className="text-center max-w-md">
          <WorkflowIcon className="w-16 h-16 text-zinc-700 mx-auto mb-4" />
          <h1 className="text-2xl font-semibold text-white mb-2">
            Welcome to Your Project
          </h1>
          <p className="text-zinc-500 mb-8 leading-relaxed">
            Get started by selecting an existing Network from the sidebar or create a new one to begin building your automation.
          </p>
          <Button
            onClick={handleCreateNetwork}
            className="bg-blue-600 hover:bg-blue-700 text-white shadow-lg shadow-blue-500/20 focus:ring-blue-500/50"
          >
            Create New Network
          </Button>
        </div>
      </div>
    </main>
  );
}
