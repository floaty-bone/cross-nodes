"use client";

import React, { useEffect, useState, useCallback } from 'react';
import { useParams, useRouter } from 'next/navigation';
import SessionExplorer from '@/components/Session-ide/IDESidebar';
import { SessionStructure } from '@/components/Session-ide/IDESidebar';
import { apiClient } from '@/lib/api';
import { SessionProvider } from '@/contexts/SessionContext';

export default function SessionLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const params = useParams();
  const router = useRouter();
  const SessionId = params.SessionId as string;

  const [sessionStructure, setSessionStructure] = useState<SessionStructure>([
    { id: '1', name: 'Networks', files: [] },
    { id: '2', name: 'Sub-Networks', files: [] },
    { id: '3', name: 'Scripts', files: [] }
  ]);
  const [sessionName, setSessionName] = useState<string>('Loading...');

  const fetchSessionData = useCallback(async () => {
    try {
      // Fetch session details
      const session = await apiClient.getSession(SessionId);
      setSessionName(session.name);

      // Fetch networks
      const networksData = await apiClient.listNetworks(SessionId);

      // Update structure
      setSessionStructure(prev => {
        const newStructure = [...prev];
        // Update Networks folder
        newStructure[0] = {
          ...newStructure[0],
          files: networksData.items.map((n: any) => ({
            id: n.id,
            name: n.name,
            type: 'Network'
          }))
        };
        return newStructure;
      });
    } catch (error) {
      console.error("Failed to fetch session data:", error);
      // Handle error (e.g., redirect to dashboard if 404/403)
    }
  }, [SessionId]);

  useEffect(() => {
    if (SessionId) {
      fetchSessionData();
    }
  }, [SessionId, fetchSessionData]);

  const handleFileSelect = (fileId: string, fileType: 'Network' | 'sub-Network' | 'script') => {
    if (fileType === 'Network' || fileType === 'sub-Network') {
      // Use Next.js router for proper navigation
      router.push(`/Sessions/${SessionId}/Networks/${fileId}`);
    } else {
      console.log('Open script:', fileId);
    }
  };

  const handleCreateNetwork = async (name: string) => {
    try {
      await apiClient.createNetwork({
        name,
        session_id: SessionId
      });
      await fetchSessionData(); // Refresh list
    } catch (error) {
      console.error("Failed to create network:", error);
      throw error;
    }
  };

  const handleDeleteNetwork = async (id: string) => {
    try {
      await apiClient.deleteNetwork(id);
      await fetchSessionData(); // Refresh list
      // If we are currently viewing the deleted network, redirect to session root
      // This check is a bit loose, but good enough for now
      if (window.location.pathname.includes(id)) {
        router.push(`/Sessions/${SessionId}`);
      }
    } catch (error) {
      console.error("Failed to delete network:", error);
      throw error;
    }
  };

  const handleRenameNetwork = async (id: string, newName: string) => {
    try {
      await apiClient.updateNetwork(id, { name: newName });
      await fetchSessionData(); // Refresh list
    } catch (error) {
      console.error("Failed to rename network:", error);
      throw error;
    }
  };

  return (
    <SessionProvider refreshSession={fetchSessionData}>
      <div className="flex h-screen bg-[#0C0D10]">
        <SessionExplorer
          SessionName={sessionName}
          files={sessionStructure}
          activeFileId={null} // Let the page component handle active state
          onFileSelect={handleFileSelect}
          onCreateNetwork={handleCreateNetwork}
          onDeleteNetwork={handleDeleteNetwork}
          onRenameNetwork={handleRenameNetwork}
        />
        <main className="flex-1 overflow-auto">
          {children}
        </main>
      </div>
    </SessionProvider>
  );
}