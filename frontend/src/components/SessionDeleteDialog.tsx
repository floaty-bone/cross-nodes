// src/components/SessionDeleteDialog.tsx
"use client";

import React, { useState } from 'react';
import { Button } from '@/components/ui/button';
import { XIcon, AlertCircleIcon } from '@/components/ui/icons';
import { Session } from '@/types';

interface SessionDeleteDialogProps {
    isOpen: boolean;
    session: Session | null;
    onClose: () => void;
    onDelete: (sessionId: string) => Promise<void>;
}

export function SessionDeleteDialog({ isOpen, session, onClose, onDelete }: SessionDeleteDialogProps) {
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState('');

    if (!isOpen || !session) return null;

    const handleDelete = async () => {
        setIsLoading(true);
        setError('');

        try {
            await onDelete(session.id);
            onClose();
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to delete session');
        } finally {
            setIsLoading(false);
        }
    };

    const handleClose = () => {
        if (!isLoading) {
            setError('');
            onClose();
        }
    };

    return (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
            <div className="bg-[#1a1b21] border border-zinc-800 rounded-lg p-6 w-full max-w-md">
                <div className="flex items-center justify-between mb-4">
                    <h2 className="text-xl font-bold text-white">Delete Session</h2>
                    <button
                        onClick={handleClose}
                        disabled={isLoading}
                        className="text-zinc-400 hover:text-white transition-colors"
                    >
                        <XIcon className="w-5 h-5" />
                    </button>
                </div>

                <div className="space-y-4">
                    <div className="flex items-start gap-3 p-4 bg-red-500/10 border border-red-500/50 rounded-md">
                        <AlertCircleIcon className="w-5 h-5 text-red-400 flex-shrink-0 mt-0.5" />
                        <div>
                            <p className="text-sm text-red-400 font-medium">Warning: This action cannot be undone</p>
                            <p className="text-sm text-zinc-300 mt-1">
                                Are you sure you want to delete the session "<strong>{session.name}</strong>"? All associated data will be permanently removed.
                            </p>
                        </div>
                    </div>

                    {error && (
                        <div className="p-3 bg-red-500/10 border border-red-500/50 rounded-md">
                            <p className="text-sm text-red-400">{error}</p>
                        </div>
                    )}

                    <div className="flex gap-3 justify-end">
                        <Button
                            type="button"
                            onClick={handleClose}
                            disabled={isLoading}
                            variant="outline"
                            className="border-zinc-600 hover:bg-zinc-700 text-zinc-300"
                        >
                            Cancel
                        </Button>
                        <Button
                            type="button"
                            onClick={handleDelete}
                            disabled={isLoading}
                            className="bg-red-600 hover:bg-red-700 text-white"
                        >
                            {isLoading ? 'Deleting...' : 'Delete Session'}
                        </Button>
                    </div>
                </div>
            </div>
        </div>
    );
}
