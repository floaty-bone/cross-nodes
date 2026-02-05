// src/components/SessionRenameDialog.tsx
"use client";

import React, { useState, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { XIcon } from '@/components/ui/icons';
import { Session } from '@/types';

interface SessionRenameDialogProps {
    isOpen: boolean;
    session: Session | null;
    onClose: () => void;
    onRename: (sessionId: string, data: { name?: string; description?: string }) => Promise<void>;
}

export function SessionRenameDialog({ isOpen, session, onClose, onRename }: SessionRenameDialogProps) {
    const [name, setName] = useState('');
    const [description, setDescription] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState('');

    useEffect(() => {
        if (session) {
            setName(session.name);
            setDescription(session.description || '');
        }
    }, [session]);

    if (!isOpen || !session) return null;

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();

        if (!name.trim()) {
            setError('Session name is required');
            return;
        }

        if (name.length > 255) {
            setError('Session name must be less than 255 characters');
            return;
        }

        if (description && description.length > 500) {
            setError('Description must be less than 500 characters');
            return;
        }

        setIsLoading(true);
        setError('');

        try {
            await onRename(session.id, {
                name: name.trim(),
                description: description.trim() || undefined,
            });
            onClose();
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to update session');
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
                    <h2 className="text-xl font-bold text-white">Edit Session</h2>
                    <button
                        onClick={handleClose}
                        disabled={isLoading}
                        className="text-zinc-400 hover:text-white transition-colors"
                    >
                        <XIcon className="w-5 h-5" />
                    </button>
                </div>

                <form onSubmit={handleSubmit} className="space-y-4">
                    <div>
                        <label htmlFor="session-name-edit" className="block text-sm font-medium text-zinc-300 mb-2">
                            Name <span className="text-red-500">*</span>
                        </label>
                        <Input
                            id="session-name-edit"
                            type="text"
                            value={name}
                            onChange={(e) => setName(e.target.value)}
                            placeholder="Enter session name"
                            disabled={isLoading}
                            className="bg-zinc-900 border-zinc-700 text-white placeholder-zinc-400 focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500"
                            maxLength={255}
                        />
                        <p className="text-xs text-zinc-500 mt-1">{name.length}/255 characters</p>
                    </div>

                    <div>
                        <label htmlFor="session-description-edit" className="block text-sm font-medium text-zinc-300 mb-2">
                            Description (optional)
                        </label>
                        <textarea
                            id="session-description-edit"
                            value={description}
                            onChange={(e) => setDescription(e.target.value)}
                            placeholder="Enter session description"
                            disabled={isLoading}
                            className="w-full px-3 py-2 bg-zinc-900 border border-zinc-700 rounded-md text-white placeholder-zinc-400 focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 resize-none"
                            rows={3}
                            maxLength={500}
                        />
                        <p className="text-xs text-zinc-500 mt-1">{description.length}/500 characters</p>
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
                            type="submit"
                            disabled={isLoading || !name.trim()}
                            className="bg-blue-600 hover:bg-blue-700 text-white"
                        >
                            {isLoading ? 'Saving...' : 'Save Changes'}
                        </Button>
                    </div>
                </form>
            </div>
        </div>
    );
}
