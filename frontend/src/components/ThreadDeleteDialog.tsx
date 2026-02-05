"use client";

import React, { useState } from 'react';
import { XIcon, AlertCircleIcon } from '@/components/ui/icons';

interface ThreadDeleteDialogProps {
    isOpen: boolean;
    threadName: string | null;
    threadId: string | null;
    onClose: () => void;
    onDelete: (threadId: string) => Promise<void>;
}

export function ThreadDeleteDialog({ isOpen, threadName, threadId, onClose, onDelete }: ThreadDeleteDialogProps) {
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState('');

    if (!isOpen || !threadId || !threadName) return null;

    const handleDelete = async () => {
        setIsLoading(true);
        setError('');

        try {
            await onDelete(threadId);
            onClose();
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to delete thread');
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
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50">
            <div className="bg-zinc-900/95 border border-zinc-700/40 rounded-xl w-full max-w-md shadow-2xl">
                {/* Header */}
                <div className="flex items-center justify-between px-4 py-3 border-b border-zinc-700/40">
                    <h2 className="text-sm font-medium text-zinc-100">Delete Thread</h2>
                    <button
                        onClick={handleClose}
                        disabled={isLoading}
                        className="text-zinc-400 hover:text-white transition-colors text-sm"
                    >
                        <XIcon className="w-4 h-4" />
                    </button>
                </div>

                {/* Content */}
                <div className="p-4 space-y-3">
                    <div className="flex items-start gap-3 p-3 bg-red-500/10 border border-red-500/30 rounded-md">
                        <AlertCircleIcon className="w-4 h-4 text-red-400 flex-shrink-0 mt-0.5" />
                        <div>
                            <p className="text-xs font-medium text-red-400">Warning: This action cannot be undone</p>
                            <p className="text-xs text-zinc-300 mt-1">
                                Are you sure you want to delete "<strong className="text-white">{threadName}</strong>"? All associated data including scheduled tasks will be permanently removed.
                            </p>
                        </div>
                    </div>

                    {error && (
                        <div className="p-2 bg-red-500/10 border border-red-500/30 rounded-md">
                            <p className="text-xs text-red-400">{error}</p>
                        </div>
                    )}
                </div>

                {/* Footer */}
                <div className="flex gap-2 justify-end px-4 py-3 border-t border-zinc-700/40">
                    <button
                        type="button"
                        onClick={handleClose}
                        disabled={isLoading}
                        className="px-3 py-1.5 text-xs text-zinc-300 hover:text-white hover:bg-zinc-800/50 rounded-md transition-colors"
                    >
                        Cancel
                    </button>
                    <button
                        type="button"
                        onClick={handleDelete}
                        disabled={isLoading}
                        className="px-3 py-1.5 bg-red-600 hover:bg-red-700 text-white rounded-md text-xs font-medium transition-colors disabled:opacity-50"
                    >
                        {isLoading ? 'Deleting...' : 'Delete Thread'}
                    </button>
                </div>
            </div>
        </div>
    );
}
