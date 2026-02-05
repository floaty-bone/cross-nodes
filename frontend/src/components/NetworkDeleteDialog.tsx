"use client";

import React, { useState } from 'react';
import { XIcon, AlertCircleIcon } from '@/components/ui/icons';

interface NetworkDeleteDialogProps {
    isOpen: boolean;
    networkName: string | null;
    networkId: string | null;
    onClose: () => void;
    onDelete: (networkId: string) => Promise<void>;
}

export function NetworkDeleteDialog({ isOpen, networkName, networkId, onClose, onDelete }: NetworkDeleteDialogProps) {
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState('');

    if (!isOpen || !networkId || !networkName) return null;

    const handleDelete = async () => {
        setIsLoading(true);
        setError('');

        try {
            await onDelete(networkId);
            onClose();
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to delete network');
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
                    <h2 className="text-sm font-medium text-zinc-100">Delete Network</h2>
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
                                Are you sure you want to delete "<strong className="text-white">{networkName}</strong>"? All associated data will be permanently removed.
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
                        {isLoading ? 'Deleting...' : 'Delete'}
                    </button>
                </div>
            </div>
        </div>
    );
}
