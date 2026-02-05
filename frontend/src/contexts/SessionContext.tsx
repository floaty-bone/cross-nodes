"use client";

import React, { createContext, useContext, useState, useCallback } from 'react';

interface SessionContextType {
    isCreatingNetwork: boolean;
    setIsCreatingNetwork: (value: boolean) => void;
    refreshSession: () => Promise<void>;
}

const SessionContext = createContext<SessionContextType | undefined>(undefined);

export function SessionProvider({
    children,
    refreshSession
}: {
    children: React.ReactNode;
    refreshSession: () => Promise<void>;
}) {
    const [isCreatingNetwork, setIsCreatingNetwork] = useState(false);

    return (
        <SessionContext.Provider value={{
            isCreatingNetwork,
            setIsCreatingNetwork,
            refreshSession
        }}>
            {children}
        </SessionContext.Provider>
    );
}

export function useSession() {
    const context = useContext(SessionContext);
    if (context === undefined) {
        throw new Error('useSession must be used within a SessionProvider');
    }
    return context;
}
