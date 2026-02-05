// src/app/dashboard/Sessions/page.tsx
"use client";

import React, { useState, useEffect } from 'react';
import { useSearchParams, useRouter } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import {
  SearchIcon, PlusIcon, PlayIcon, ClockIcon,
  CheckCircleIcon, XCircleIcon, AlertCircleIcon,
  UsersIcon, ActivityIcon, FolderIcon, Pencil1Icon, TrashIcon
} from '@/components/ui/icons';
import { apiClient } from '@/lib/api';
import { Session } from '@/types';
import { SessionCreateDialog } from '@/components/SessionCreateDialog';
import { SessionRenameDialog } from '@/components/SessionRenameDialog';
import { SessionDeleteDialog } from '@/components/SessionDeleteDialog';

type ViewType = 'explorer' | 'monitor' | 'activity';

export default function SessionsHub() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const [activeView, setActiveView] = useState<ViewType>('explorer');
  const [searchQuery, setSearchQuery] = useState('');
  const [sessions, setSessions] = useState<Session[]>([]);
  const [filteredSessions, setFilteredSessions] = useState<Session[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  // Dialog states
  const [isCreateDialogOpen, setIsCreateDialogOpen] = useState(false);
  const [isRenameDialogOpen, setIsRenameDialogOpen] = useState(false);
  const [isDeleteDialogOpen, setIsDeleteDialogOpen] = useState(false);
  const [selectedSession, setSelectedSession] = useState<Session | null>(null);

  // Initialize view from URL params
  useEffect(() => {
    const view = searchParams.get('view') as ViewType;
    if (view && ['explorer', 'monitor', 'activity'].includes(view)) {
      setActiveView(view);
    }
  }, [searchParams]);

  // Fetch sessions on mount
  useEffect(() => {
    fetchSessions();
  }, []);

  // Filter sessions based on search
  useEffect(() => {
    if (!searchQuery) {
      setFilteredSessions(sessions);
    } else {
      const filtered = sessions.filter(session =>
        session.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        (session.description && session.description.toLowerCase().includes(searchQuery.toLowerCase()))
      );
      setFilteredSessions(filtered);
    }
  }, [searchQuery, sessions]);

  const fetchSessions = async () => {
    try {
      setIsLoading(true);
      setError('');
      const response = await apiClient.listSessions();
      setSessions(response.items || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load sessions');
      console.error('Failed to fetch sessions:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleViewChange = (view: ViewType) => {
    setActiveView(view);
    const newParams = new URLSearchParams(searchParams);
    if (view === 'explorer') {
      newParams.delete('view');
    } else {
      newParams.set('view', view);
    }
    router.replace(`/dashboard/Sessions?${newParams.toString()}`);
  };

  const handleCreateSession = async (data: { name: string; description?: string }) => {
    try {
      await apiClient.createSession(data);
      await fetchSessions(); // Refresh the list
    } catch (err) {
      throw err; // Let the dialog handle the error
    }
  };

  const handleRenameSession = async (sessionId: string, data: { name?: string; description?: string }) => {
    try {
      await apiClient.updateSession(sessionId, data);
      await fetchSessions(); // Refresh the list
    } catch (err) {
      throw err; // Let the dialog handle the error
    }
  };

  const handleDeleteSession = async (sessionId: string) => {
    try {
      await apiClient.deleteSession(sessionId);
      await fetchSessions(); // Refresh the list
    } catch (err) {
      throw err; // Let the dialog handle the error
    }
  };

  const handleOpenSession = (sessionId: string) => {
    router.push(`/Sessions/${sessionId}`);
  };

  const openRenameDialog = (session: Session, e: React.MouseEvent) => {
    e.stopPropagation(); // Prevent card click
    setSelectedSession(session);
    setIsRenameDialogOpen(true);
  };

  const openDeleteDialog = (session: Session, e: React.MouseEvent) => {
    e.stopPropagation(); // Prevent card click
    setSelectedSession(session);
    setIsDeleteDialogOpen(true);
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  return (
    <div className="min-h-screen bg-[#111217]">
      <div className="p-8 space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-white">Sessions</h1>
            <p className="text-zinc-400 mt-1">
              {activeView === 'explorer' && 'Manage and organize your workflow sessions'}
              {activeView === 'monitor' && 'Monitor workflow executions across all sessions'}
              {activeView === 'activity' && 'Audit log of system and user activities'}
            </p>
          </div>
          {activeView === 'explorer' && (
            <Button
              onClick={() => setIsCreateDialogOpen(true)}
              className="bg-blue-600 hover:bg-blue-700 text-white"
            >
              <PlusIcon className="w-4 h-4 mr-2" />
              New Session
            </Button>
          )}
        </div>

        {/* View Tabs */}
        <div className="flex space-x-1 border-b border-zinc-800">
          <button
            onClick={() => handleViewChange('explorer')}
            className={`px-4 py-2 text-sm font-medium border-b-2 transition-colors ${activeView === 'explorer'
              ? 'border-blue-500 text-white'
              : 'border-transparent text-zinc-400 hover:text-zinc-300'
              }`}
          >
            Explorer
          </button>
          <button
            onClick={() => handleViewChange('monitor')}
            className={`px-4 py-2 text-sm font-medium border-b-2 transition-colors ${activeView === 'monitor'
              ? 'border-blue-500 text-white'
              : 'border-transparent text-zinc-400 hover:text-zinc-300'
              }`}
          >
            Monitor
          </button>
          <button
            onClick={() => handleViewChange('activity')}
            className={`px-4 py-2 text-sm font-medium border-b-2 transition-colors ${activeView === 'activity'
              ? 'border-blue-500 text-white'
              : 'border-transparent text-zinc-400 hover:text-zinc-300'
              }`}
          >
            Activity
          </button>
        </div>

        {/* Explorer View */}
        {activeView === 'explorer' && (
          <div className="space-y-4">
            {/* Search Bar */}
            <div className="relative">
              <SearchIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 text-zinc-400 w-4 h-4" />
              <Input
                type="text"
                placeholder="Search sessions..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-10 bg-zinc-900 border-zinc-700 text-white placeholder-zinc-400 focus:outline-none focus:ring-1 focus:ring-white focus:border-white"
              />
            </div>

            {/* Error Message */}
            {error && (
              <div className="p-4 bg-red-500/10 border border-red-500/50 rounded-md">
                <p className="text-sm text-red-400">{error}</p>
                <Button
                  onClick={fetchSessions}
                  variant="outline"
                  size="sm"
                  className="mt-2 border-red-500/50 hover:bg-red-500/20 text-red-400"
                >
                  Retry
                </Button>
              </div>
            )}

            {/* Loading State */}
            {isLoading && (
              <div className="text-center py-12">
                <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500"></div>
                <p className="text-zinc-400 mt-4">Loading sessions...</p>
              </div>
            )}

            {/* Sessions Grid */}
            {!isLoading && !error && (
              <>
                {filteredSessions.length > 0 ? (
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {filteredSessions.map((session) => (
                      <div
                        key={session.id}
                        className="bg-[#1a1b21] border border-zinc-800 rounded-lg p-6 hover:border-zinc-600 transition-colors cursor-pointer relative group"
                        onClick={() => handleOpenSession(session.id)}
                      >
                        <div className="flex items-start justify-between mb-3">
                          <h3 className="font-semibold text-white text-lg pr-2">{session.name}</h3>
                          <div className="flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                            <button
                              onClick={(e) => openRenameDialog(session, e)}
                              className="p-1.5 rounded hover:bg-zinc-700 text-zinc-400 hover:text-white transition-colors"
                              title="Edit session"
                            >
                              <Pencil1Icon className="w-4 h-4" />
                            </button>
                            <button
                              onClick={(e) => openDeleteDialog(session, e)}
                              className="p-1.5 rounded hover:bg-zinc-700 text-zinc-400 hover:text-red-400 transition-colors"
                              title="Delete session"
                            >
                              <TrashIcon className="w-4 h-4" />
                            </button>
                          </div>
                        </div>
                        <p className="text-zinc-400 text-sm mb-4 line-clamp-2">
                          {session.description || 'No description'}
                        </p>
                        <div className="flex items-center justify-between text-xs text-zinc-500">
                          <span>Created {formatDate(session.created_at)}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="text-center py-12">
                    <FolderIcon className="w-12 h-12 text-zinc-600 mx-auto mb-4" />
                    <h3 className="text-lg font-medium text-zinc-300 mb-2">No sessions found</h3>
                    <p className="text-zinc-500 mb-4">
                      {searchQuery ? 'Try adjusting your search terms' : 'Get started by creating your first session'}
                    </p>
                    {!searchQuery && (
                      <Button
                        onClick={() => setIsCreateDialogOpen(true)}
                        className="bg-blue-600 hover:bg-blue-700 text-white"
                      >
                        <PlusIcon className="w-4 h-4 mr-2" />
                        Create Session
                      </Button>
                    )}
                  </div>
                )}
              </>
            )}
          </div>
        )}

        {/* Monitor View */}
        {activeView === 'monitor' && (
          <div className="bg-[#1a1b21] border border-zinc-800 rounded-lg overflow-hidden">
            <div className="p-6 border-b border-zinc-800">
              <h3 className="text-lg font-semibold text-white">Recent Executions</h3>
              <p className="text-zinc-400 text-sm mt-1">Monitor all workflow runs across your sessions</p>
            </div>
            <div className="p-6 text-center text-zinc-500">
              <p>Monitoring features coming soon...</p>
            </div>
          </div>
        )}

        {/* Activity View */}
        {activeView === 'activity' && (
          <div className="bg-[#1a1b21] border border-zinc-800 rounded-lg overflow-hidden">
            <div className="p-6 border-b border-zinc-800">
              <h3 className="text-lg font-semibold text-white">Activity Log</h3>
              <p className="text-zinc-400 text-sm mt-1">System-level and user actions audit trail</p>
            </div>
            <div className="p-6 text-center text-zinc-500">
              <p>Activity log features coming soon...</p>
            </div>
          </div>
        )}
      </div>

      {/* Dialogs */}
      <SessionCreateDialog
        isOpen={isCreateDialogOpen}
        onClose={() => setIsCreateDialogOpen(false)}
        onCreate={handleCreateSession}
      />

      <SessionRenameDialog
        isOpen={isRenameDialogOpen}
        session={selectedSession}
        onClose={() => {
          setIsRenameDialogOpen(false);
          setSelectedSession(null);
        }}
        onRename={handleRenameSession}
      />

      <SessionDeleteDialog
        isOpen={isDeleteDialogOpen}
        session={selectedSession}
        onClose={() => {
          setIsDeleteDialogOpen(false);
          setSelectedSession(null);
        }}
        onDelete={handleDeleteSession}
      />
    </div>
  );
}