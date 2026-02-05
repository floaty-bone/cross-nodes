"use client";

import React, { useState, useMemo, useEffect, useRef } from 'react';
import { useParams, useRouter } from 'next/navigation';
import {
  CubeIcon,
  SearchIcon,
  PlusIcon,
  ChevronDownIcon,
  ChevronRightIcon,
  WorkflowIcon,
  FileCodeIcon,
  MoreHorizontalIcon,
  CopyIcon,
  TrashIcon,
  Pencil1Icon
} from '@/components/ui/icons';
import { useSession } from '@/contexts/SessionContext';
import { NetworkDeleteDialog } from '@/components/NetworkDeleteDialog';

interface SessionFile {
  id: string;
  name: string;
  type: 'Network' | 'sub-Network' | 'script';
}

interface SessionFolder {
  id: string;
  name: 'Networks' | 'Sub-Networks' | 'Scripts';
  files: SessionFile[];
}

export type SessionStructure = SessionFolder[];

interface SessionExplorerProps {
  SessionName: string;
  files: SessionStructure;
  activeFileId: string | null;
  onFileSelect: (fileId: string, fileType: SessionFile['type']) => void;
  onCreateNetwork: (name: string) => Promise<void>;
  onDeleteNetwork: (id: string) => Promise<void>;
  onRenameNetwork: (id: string, newName: string) => Promise<void>;
}

const getFileIcon = (folderName: SessionFolder['name']) => {
  switch (folderName) {
    case 'Networks':
      return <WorkflowIcon className="w-4 h-4 text-blue-400" />;
    case 'Sub-Networks':
      return <CopyIcon className="w-4 h-4 text-purple-400" />;
    case 'Scripts':
      return <FileCodeIcon className="w-4 h-4 text-green-400" />;
    default:
      return <FileCodeIcon className="w-4 h-4 text-zinc-400" />;
  }
};

const getFileType = (folderName: SessionFolder['name']): SessionFile['type'] => {
  switch (folderName) {
    case 'Networks':
      return 'Network';
    case 'Sub-Networks':
      return 'sub-Network';
    case 'Scripts':
      return 'script';
    default:
      return 'Network';
  }
};

const FolderItem: React.FC<{
  folder: SessionFolder;
  activeFileId: string | null;
  onFileSelect: (fileId: string, fileType: SessionFile['type']) => void;
  filteredFiles: SessionFile[];
  onDelete: (id: string) => void;
  onRename: (id: string, newName: string) => Promise<void>;
  onCreateNetwork: (name: string) => Promise<void>;
}> = ({ folder, activeFileId, onFileSelect, filteredFiles, onDelete, onRename, onCreateNetwork }) => {
  const [isOpen, setIsOpen] = useState(true);
  const { isCreatingNetwork, setIsCreatingNetwork } = useSession();
  const [newNetworkName, setNewNetworkName] = useState("");
  const [contextMenu, setContextMenu] = useState<{ x: number; y: number } | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // Renaming state
  const [renamingId, setRenamingId] = useState<string | null>(null);
  const [renameName, setRenameName] = useState("");
  const renameInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (isCreatingNetwork && folder.name === 'Networks') {
      setIsOpen(true);
      setTimeout(() => inputRef.current?.focus(), 100);
    }
  }, [isCreatingNetwork, folder.name]);

  useEffect(() => {
    if (renamingId && renameInputRef.current) {
      renameInputRef.current.focus();
    }
  }, [renamingId]);

  const handleCreateSubmit = async () => {
    if (newNetworkName.trim()) {
      await onCreateNetwork(newNetworkName);
      setNewNetworkName("");
      setIsCreatingNetwork(false);
    } else {
      setIsCreatingNetwork(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleCreateSubmit();
    } else if (e.key === 'Escape') {
      setIsCreatingNetwork(false);
      setNewNetworkName("");
    }
  };

  const handleRenameSubmit = async (id: string) => {
    if (renameName.trim() && renameName !== filteredFiles.find(f => f.id === id)?.name) {
      await onRename(id, renameName);
    }
    setRenamingId(null);
    setRenameName("");
  };

  const handleRenameKeyDown = (e: React.KeyboardEvent, id: string) => {
    if (e.key === 'Enter') {
      handleRenameSubmit(id);
    } else if (e.key === 'Escape') {
      setRenamingId(null);
      setRenameName("");
    }
  };

  const handleContextMenu = (e: React.MouseEvent) => {
    if (folder.name === 'Networks') {
      e.preventDefault();
      setContextMenu({ x: e.clientX, y: e.clientY });
    }
  };

  useEffect(() => {
    const handleClickOutside = () => setContextMenu(null);
    document.addEventListener('click', handleClickOutside);
    return () => document.removeEventListener('click', handleClickOutside);
  }, []);

  return (
    <div className="relative">
      <div
        className="flex items-center justify-between w-full text-left px-2 py-1.5 text-xs font-semibold text-zinc-400 hover:bg-zinc-800 rounded-md group cursor-pointer"
        onContextMenu={handleContextMenu}
        onClick={() => setIsOpen(!isOpen)}
      >
        <div className="flex items-center select-none">
          {isOpen ? <ChevronDownIcon className="w-4 h-4 mr-1 transition-transform" /> : <ChevronRightIcon className="w-4 h-4 mr-1 transition-transform" />}
          {folder.name}
        </div>
        <div className="flex items-center gap-2">
          {folder.name === 'Networks' && (
            <button
              onClick={(e) => {
                e.stopPropagation();
                setIsCreatingNetwork(true);
                setIsOpen(true);
              }}
              className="opacity-0 group-hover:opacity-100 p-0.5 hover:bg-zinc-700 rounded text-zinc-400 hover:text-white transition-all duration-200"
            >
              <PlusIcon className="w-3.5 h-3.5" />
            </button>
          )}
          <span className="text-zinc-500 w-4 text-center">{filteredFiles.length}</span>
        </div>
      </div>

      {contextMenu && (
        <div
          className="fixed z-50 w-32 bg-[#1a1b21] border border-zinc-800 rounded-md shadow-lg py-1"
          style={{ top: contextMenu.y, left: contextMenu.x }}
        >
          <button
            className="w-full text-left px-3 py-1.5 text-sm text-zinc-300 hover:bg-zinc-800 hover:text-white"
            onClick={() => {
              setIsCreatingNetwork(true);
              setIsOpen(true);
              setContextMenu(null);
            }}
          >
            Create
          </button>
        </div>
      )}

      {isOpen && (
        <div className="pl-4">
          {folder.name === 'Networks' && isCreatingNetwork && (
            <div className="flex items-center gap-2 px-2 py-1.5 text-sm rounded-md bg-zinc-800/50">
              <WorkflowIcon className="w-4 h-4 text-blue-400" />
              <input
                ref={inputRef}
                type="text"
                value={newNetworkName}
                onChange={(e) => setNewNetworkName(e.target.value)}
                onKeyDown={handleKeyDown}
                onBlur={() => {
                  if (!newNetworkName.trim()) setIsCreatingNetwork(false);
                }}
                className="bg-transparent border-none focus:outline-none text-white w-full text-sm placeholder-zinc-500"
                placeholder="Network Name"
              />
            </div>
          )}
          {filteredFiles.map((file) => (
            <div
              key={file.id}
              className={`group w-full flex items-center justify-between px-2 py-1.5 text-sm rounded-md transition-all duration-200 ${activeFileId === file.id
                ? 'bg-blue-600/20 text-white'
                : 'text-zinc-400 hover:bg-zinc-800 hover:text-white'
                }`}
            >
              {renamingId === file.id ? (
                <div className="flex items-center gap-2 flex-grow">
                  {getFileIcon(folder.name)}
                  <input
                    ref={renameInputRef}
                    type="text"
                    value={renameName}
                    onChange={(e) => setRenameName(e.target.value)}
                    onKeyDown={(e) => handleRenameKeyDown(e, file.id)}
                    onBlur={() => handleRenameSubmit(file.id)}
                    onClick={(e) => e.stopPropagation()}
                    className="bg-transparent border-none focus:outline-none text-white w-full text-sm"
                  />
                </div>
              ) : (
                <button
                  onClick={() => onFileSelect(file.id, getFileType(folder.name))}
                  className="flex items-center gap-2 flex-grow text-left truncate"
                >
                  {getFileIcon(folder.name)}
                  <span className="truncate">{file.name}</span>
                </button>
              )}

              {/* Action Buttons (Visible on Hover - no twitch) */}
              {renamingId !== file.id && (
                <div className="flex opacity-0 group-hover:opacity-100 items-center gap-1 transition-opacity duration-200">
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      setRenamingId(file.id);
                      setRenameName(file.name);
                    }}
                    className="p-1 hover:bg-zinc-700 rounded text-zinc-400 hover:text-white transition-colors"
                    title="Rename"
                  >
                    <Pencil1Icon className="w-3 h-3" />
                  </button>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      onDelete(file.id);
                    }}
                    className="p-1 hover:bg-red-900/30 rounded text-zinc-400 hover:text-red-400 transition-colors"
                    title="Delete"
                  >
                    <TrashIcon className="w-3 h-3" />
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

const SessionExplorer: React.FC<SessionExplorerProps> = ({
  SessionName,
  files,
  activeFileId,
  onFileSelect,
  onCreateNetwork,
  onDeleteNetwork,
  onRenameNetwork
}) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
  const [networkToDelete, setNetworkToDelete] = useState<{ id: string; name: string } | null>(null);
  const params = useParams();
  const router = useRouter();

  const SessionId = params.SessionId as string;

  const filteredData = useMemo(() => {
    if (!searchTerm) return files;

    const lowercasedFilter = searchTerm.toLowerCase();

    return files.map(folder => ({
      ...folder,
      files: folder.files.filter(file =>
        file.name.toLowerCase().includes(lowercasedFilter)
      ),
    })).filter(folder => folder.files.length > 0 || folder.name === 'Networks'); // Always show Networks folder if it exists
  }, [files, searchTerm]);

  const handleDelete = (id: string) => {
    const network = files.flatMap(f => f.files).find(f => f.id === id);
    if (network) {
      setNetworkToDelete({ id: network.id, name: network.name });
      setDeleteDialogOpen(true);
    }
  };

  const handleConfirmDelete = async (id: string) => {
    try {
      await onDeleteNetwork(id);
    } catch (error) {
      console.error("Failed to delete network:", error);
      throw error;
    }
  };

  const handleRename = async (id: string, newName: string) => {
    try {
      await onRenameNetwork(id, newName);
    } catch (error) {
      console.error("Failed to rename network:", error);
      alert("Failed to rename network");
    }
  };

  return (
    <aside className="w-64 bg-[#1a1b21] border-r border-zinc-800 flex flex-col h-full overflow-hidden">
      <div className="p-4 border-b border-zinc-800">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="p-1.5 bg-zinc-800 rounded-lg">
              <CubeIcon className="w-5 h-5 text-zinc-300" />
            </div>
            <h2 className="font-bold text-white text-sm truncate max-w-[140px]">{SessionName}</h2>
          </div>
          <button className="text-zinc-400 hover:text-white transition-colors">
            <MoreHorizontalIcon className="w-5 h-5" />
          </button>
        </div>
      </div>

      <div className="p-2">
        <div className="relative">
          <SearchIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 text-zinc-500 w-4 h-4" />
          <input
            type="text"
            placeholder="Search files..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full pl-9 pr-3 py-1.5 bg-zinc-900 border border-zinc-700 rounded-md text-sm text-white placeholder-zinc-500 focus:outline-none focus:ring-1 focus:ring-blue-500 transition-all"
          />
        </div>
      </div>

      <div className="flex-grow p-2 overflow-y-auto space-y-2 custom-scrollbar">
        {filteredData.map((folder) => (
          <FolderItem
            key={folder.id}
            folder={folder}
            activeFileId={activeFileId}
            onFileSelect={onFileSelect}
            filteredFiles={folder.files}
            onDelete={handleDelete}
            onRename={handleRename}
            onCreateNetwork={onCreateNetwork}
          />
        ))}
        {filteredData.length === 0 && (
          <div className="text-center py-10 px-4">
            <p className="text-sm text-zinc-500">No files found matching "{searchTerm}"</p>
          </div>
        )}
      </div>

      <NetworkDeleteDialog
        isOpen={deleteDialogOpen}
        networkName={networkToDelete?.name || null}
        networkId={networkToDelete?.id || null}
        onClose={() => {
          setDeleteDialogOpen(false);
          setNetworkToDelete(null);
        }}
        onDelete={handleConfirmDelete}
      />
    </aside>
  );
};

export default SessionExplorer;