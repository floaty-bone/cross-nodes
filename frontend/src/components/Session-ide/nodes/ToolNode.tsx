"use client";

import React, { useState, useEffect, useCallback, useRef } from 'react';
import { createPortal } from 'react-dom';
import { Handle, Position, type NodeProps, useReactFlow } from 'reactflow';
import type { ToolNodeData } from '@/types';
import { Play, X, Plus, Trash2, Copy, Save, Terminal, Settings, GitFork, BookOpen, Eye, EyeOff, Code, LayoutTemplate } from 'lucide-react';
import { EditIcon } from '@/components/ui/icons';
import { cn } from '@/lib/utils';
import ReactMarkdown from 'react-markdown';

// --- Icons ---
const toolIcons: Record<string, React.ReactNode> = {
  'HTTP Request': <div className="w-5 h-5 bg-green-500 rounded flex items-center justify-center text-white text-[10px] font-bold">HTTP</div>,
  'Data Transform': <div className="w-5 h-5 bg-blue-500 rounded flex items-center justify-center text-white text-[10px] font-bold">DT</div>,
  'Database Query': <div className="w-5 h-5 bg-orange-500 rounded flex items-center justify-center text-white text-[10px] font-bold">DB</div>,
  'File Operation': <div className="w-5 h-5 bg-purple-500 rounded flex items-center justify-center text-white text-[10px] font-bold">FILE</div>,
  'default': <div className="w-5 h-5 bg-zinc-500 rounded flex items-center justify-center text-white text-[10px] font-bold">TOOL</div>
};

// --- Custom Code Editor with Line Numbers ---

interface CodeEditorProps {
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  readOnly?: boolean;
}

const CodeEditor: React.FC<CodeEditorProps> = ({ value, onChange, placeholder, readOnly = false }) => {
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const lineNumbersRef = useRef<HTMLDivElement>(null);

  const lines = value.split('\n');
  const lineCount = lines.length;

  const handleScroll = () => {
    if (textareaRef.current && lineNumbersRef.current) {
      lineNumbersRef.current.scrollTop = textareaRef.current.scrollTop;
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (readOnly) return;
    if (e.key === 'Tab') {
      e.preventDefault();
      const start = e.currentTarget.selectionStart;
      const end = e.currentTarget.selectionEnd;
      const newValue = value.substring(0, start) + '    ' + value.substring(end);
      onChange(newValue);

      // Restore cursor position after state update
      setTimeout(() => {
        if (textareaRef.current) {
          textareaRef.current.selectionStart = textareaRef.current.selectionEnd = start + 4;
        }
      }, 0);
    }
  };

  return (
    <div className="relative flex h-full font-mono text-sm bg-[#1e1e1e] rounded-b-lg border-t-0 p-1">
      {/* Line Numbers */}
      <div
        ref={lineNumbersRef}
        className="w-10 flex-shrink-0 text-right pr-3 pt-3 text-zinc-600 select-none overflow-hidden bg-[#1e1e1e]"
        style={{ fontFamily: 'monospace' }}
      >
        {Array.from({ length: Math.max(lineCount, 1) }).map((_, i) => (
          <div key={i} className="leading-6">{i + 1}</div>
        ))}
      </div>

      {/* Text Area */}
      <textarea
        ref={textareaRef}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onScroll={handleScroll}
        onKeyDown={handleKeyDown}
        readOnly={readOnly}
        placeholder={placeholder}
        className="flex-1 bg-transparent border-none text-zinc-200 resize-none focus:outline-none p-0 pt-3 leading-6 w-full custom-scrollbar"
        spellCheck={false}
        style={{ fontFamily: 'monospace' }}
      />
    </div>
  );
};

// --- Notebook Cell Wrapper ---

interface NotebookCellProps {
  value: string;
  onChange: (value: string) => void;
  title?: string;
  readOnly?: boolean;
}

const NotebookCell: React.FC<NotebookCellProps> = ({ value, onChange, title, readOnly = false }) => {
  const [isFocused, setIsFocused] = useState(false);
  const [isPlaying, setIsPlaying] = useState(false);

  const handleRun = () => {
    setIsPlaying(true);
    // Simulate run delay
    setTimeout(() => setIsPlaying(false), 800);
  };

  return (
    <div
      className={cn(
        "flex group relative rounded-lg border bg-[#1e1e1e] transition-colors overflow-hidden",
        isFocused ? "border-blue-500 shadow-md shadow-blue-500/10" : "border-zinc-800"
      )}
      onFocus={() => setIsFocused(true)}
      onBlur={() => setIsFocused(false)}
    >
      {/* Gutter / Play Button Area */}
      <div className="w-12 flex-shrink-0 bg-[#252526] border-r border-[#333] flex flex-col items-center pt-3 gap-2 select-none z-10">
        <button
          onClick={handleRun}
          className="w-6 h-6 rounded-full flex items-center justify-center text-zinc-400 hover:bg-zinc-700 hover:text-green-400 transition-all border border-transparent hover:border-zinc-600"
          title="Run cell"
        >
          {isPlaying ? (
            <div className="w-3 h-3 border-2 border-green-500 border-t-transparent rounded-full animate-spin" />
          ) : (
            <Play size={12} fill="currentColor" />
          )}
        </button>
      </div>

      {/* Content Area */}
      <div className="flex-1 flex flex-col min-h-[300px]">
        {/* Cell Toolbar */}
        <div className="flex items-center justify-between px-3 py-1.5 border-b border-[#333] bg-[#2d2d2d]">
          <span className="text-xs text-zinc-400 font-medium select-none">{title || "Python Code"}</span>
          <div className="flex items-center gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
            <button className="p-1 hover:bg-zinc-700 rounded text-zinc-400 hover:text-zinc-200" title="Copy code">
              <Copy size={12} />
            </button>
            {!readOnly && (
              <button className="p-1 hover:bg-zinc-700 rounded text-zinc-400 hover:text-zinc-200" title="Settings">
                <Settings size={12} />
              </button>
            )}
          </div>
        </div>

        {/* Editor */}
        <CodeEditor
          value={value}
          onChange={onChange}
          readOnly={readOnly}
          placeholder="# Write your Python code here..."
        />
      </div>
    </div>
  );
};

// --- Tool Node Modal ---

interface ExtendedToolNodeData extends ToolNodeData {
  isShared?: boolean;
  documentation?: string;
}

interface ToolNodeModalProps {
  isOpen: boolean;
  onClose: () => void;
  data: ExtendedToolNodeData;
  onUpdate: (data: Partial<ExtendedToolNodeData>) => void;
}

const ToolNodeModal: React.FC<ToolNodeModalProps> = ({ isOpen, onClose, data, onUpdate }) => {
  // Default to consumer view for all users as per request
  const [viewMode, setViewMode] = useState<'consumer' | 'builder'>('consumer');
  const [activeTab, setActiveTab] = useState<string>('overview');

  const [code, setCode] = useState(data.code || '');
  const [documentation, setDocumentation] = useState(data.documentation || '');
  const [envVars, setEnvVars] = useState<Record<string, string>>(data.envVars || {});

  // State for adding new env var
  const [newEnvKey, setNewEnvKey] = useState('');
  const [newEnvValue, setNewEnvValue] = useState('');

  // Sync state when data changes
  useEffect(() => {
    if (isOpen) {
      setCode(data.code || '');
      setDocumentation(data.documentation || '');
      setEnvVars(data.envVars || {});
      // Always reset to consumer view on open unless we want to persist user preference
      setViewMode('consumer');
      setActiveTab('overview');
    }
  }, [isOpen, data]);

  const handleSave = useCallback(() => {
    onUpdate({
      code,
      documentation,
      envVars,
      isShared: true // Implicitly keeping this
    });
    onClose();
  }, [onUpdate, onClose, code, documentation, envVars]);

  const toggleViewMode = () => {
    if (viewMode === 'consumer') {
      setViewMode('builder');
      setActiveTab('code');
    } else {
      setViewMode('consumer');
      setActiveTab('overview');
    }
  };

  const addEnvVar = () => {
    if (!newEnvKey.trim()) return;
    setEnvVars(prev => ({
      ...prev,
      [newEnvKey.trim()]: newEnvValue
    }));
    setNewEnvKey('');
    setNewEnvValue('');
  };

  const removeEnvVar = (key: string) => {
    setEnvVars(prev => {
      const next = { ...prev };
      delete next[key];
      return next;
    });
  };

  const updateEnvVarValue = (key: string, newValue: string) => {
    setEnvVars(prev => ({
      ...prev,
      [key]: newValue
    }));
  };

  if (!isOpen) return null;

  const renderTabs = () => {
    if (viewMode === 'consumer') {
      return (
        <div className="flex items-center bg-zinc-900 rounded-lg p-1 border border-zinc-800">
          <button
            onClick={() => setActiveTab('overview')}
            className={cn(
              "px-4 py-1.5 rounded-md text-xs font-medium transition-all",
              activeTab === 'overview' ? "bg-zinc-800 text-white shadow-sm" : "text-zinc-500 hover:text-zinc-300"
            )}
          >
            Overview
          </button>
          <button
            onClick={() => setActiveTab('configuration')}
            className={cn(
              "px-4 py-1.5 rounded-md text-xs font-medium transition-all",
              activeTab === 'configuration' ? "bg-zinc-800 text-white shadow-sm" : "text-zinc-500 hover:text-zinc-300"
            )}
          >
            Configuration
          </button>
        </div>
      );
    } else {
      return (
        <div className="flex items-center bg-zinc-900 rounded-lg p-1 border border-zinc-800">
          <button
            onClick={() => setActiveTab('code')}
            className={cn(
              "px-4 py-1.5 rounded-md text-xs font-medium transition-all",
              activeTab === 'code' ? "bg-zinc-800 text-white shadow-sm" : "text-zinc-500 hover:text-zinc-300"
            )}
          >
            Code
          </button>
          <button
            onClick={() => setActiveTab('environment')}
            className={cn(
              "px-4 py-1.5 rounded-md text-xs font-medium transition-all",
              activeTab === 'environment' ? "bg-zinc-800 text-white shadow-sm" : "text-zinc-500 hover:text-zinc-300"
            )}
          >
            Environment
          </button>
          <button
            onClick={() => setActiveTab('documentation')}
            className={cn(
              "px-4 py-1.5 rounded-md text-xs font-medium transition-all",
              activeTab === 'documentation' ? "bg-zinc-800 text-white shadow-sm" : "text-zinc-500 hover:text-zinc-300"
            )}
          >
            Documentation
          </button>
        </div>
      );
    }
  };

  const modalContent = (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm animate-fade-in">
      <div
        className="relative bg-[#1e1e1e] border border-zinc-700/50 rounded-xl w-[85vw] h-[85vh] shadow-2xl flex flex-col text-sm text-zinc-200 overflow-hidden box-border animate-slide-in-down"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Top Navigation Bar */}
        <div className="flex items-center justify-between px-4 py-3 border-b border-zinc-800 bg-[#1e1e1e] select-none">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded bg-zinc-800 border border-zinc-700 flex items-center justify-center text-zinc-400">
              <Terminal size={16} />
            </div>
            <div>
              <h2 className="text-zinc-100 font-semibold">{data.name}</h2>
              <div className="text-xs text-zinc-500 flex items-center gap-2">
                <span className={cn("w-2 h-2 rounded-full inline-block", viewMode === 'consumer' ? "bg-blue-500" : "bg-orange-500")} />
                {viewMode === 'consumer' ? 'View Mode' : 'Edit Mode'}
              </div>
            </div>
          </div>

          {renderTabs()}

          <div className="flex items-center gap-2">
            {/* Toggle Switch */}
            <button
              onClick={toggleViewMode}
              className="flex items-center gap-2 px-3 py-1.5 bg-zinc-800 hover:bg-zinc-700 text-zinc-300 rounded-md text-xs font-medium transition-colors border border-zinc-700"
              title={viewMode === 'consumer' ? "Switch to Builder Mode" : "Switch to Consumer Mode"}
            >
              {viewMode === 'consumer' ? (
                <>
                  <Code size={14} />
                  <span>Edit</span>
                </>
              ) : (
                <>
                  <Eye size={14} />
                  <span>View</span>
                </>
              )}
            </button>

            <button
              onClick={handleSave}
              className="flex items-center gap-2 px-3 py-1.5 bg-blue-600 hover:bg-blue-500 text-white rounded-md text-xs font-medium transition-colors"
            >
              <Save size={14} />
              Save
            </button>

            <button
              onClick={onClose}
              className="p-2 hover:bg-zinc-800 rounded-md text-zinc-500 hover:text-zinc-300 transition-colors"
            >
              <X size={16} />
            </button>
          </div>
        </div>

        {/* Main Content Area */}
        <div className="flex-1 overflow-auto bg-[#18181b] p-6">
          <div className="max-w-5xl mx-auto space-y-6">

            {/* --- CONSUMER VIEW CONTENT --- */}

            {viewMode === 'consumer' && activeTab === 'overview' && (
              <div className="animate-fade-in prose prose-invert max-w-none">
                {documentation ? (
                  <ReactMarkdown>{documentation}</ReactMarkdown>
                ) : (
                  <div className="flex flex-col items-center justify-center p-12 border-2 border-dashed border-zinc-800 rounded-xl text-zinc-500">
                    <BookOpen size={48} className="mb-4 opacity-50" />
                    <p>No documentation provided for this tool.</p>
                  </div>
                )}
              </div>
            )}

            {viewMode === 'consumer' && activeTab === 'configuration' && (
              <div className="animate-fade-in max-w-2xl mx-auto">
                <div className="mb-6">
                  <h3 className="text-lg font-medium text-zinc-100">Tool Configuration</h3>
                  <p className="text-zinc-500 text-xs mt-1">Configure environment variables and secrets required to run this tool.</p>
                </div>
                <div className="space-y-3">
                  {Object.entries(envVars).map(([key, value]) => (
                    <div key={key} className="flex items-center gap-4 p-4 bg-[#1e1e1e] border border-zinc-800 rounded-lg">
                      <div className="w-8 h-8 rounded-full bg-blue-500/10 flex items-center justify-center text-blue-500 flex-shrink-0">
                        <div className="text-[10px] font-bold">VAR</div>
                      </div>
                      <div className="flex-1">
                        <label className="text-xs text-blue-400 font-mono mb-1 block">{key}</label>
                        <input
                          type="text"
                          value={value}
                          onChange={(e) => updateEnvVarValue(key, e.target.value)}
                          placeholder="Enter value..."
                          className="w-full bg-zinc-900 border border-zinc-700/50 rounded px-2 py-1.5 text-xs text-zinc-200 placeholder-zinc-600 focus:outline-none focus:border-blue-500/50 transition-colors"
                        />
                      </div>
                    </div>
                  ))}
                  {Object.keys(envVars).length === 0 && (
                    <div className="text-center py-10 border-2 border-dashed border-zinc-800 rounded-xl">
                      <div className="text-zinc-600 text-sm">No configuration required</div>
                    </div>
                  )}
                </div>
              </div>
            )}


            {/* --- BUILDER VIEW CONTENT --- */}

            {viewMode === 'builder' && activeTab === 'code' && (
              <div className="animate-fade-in">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-sm font-medium text-zinc-400">Main Implementation Block</h3>
                  <span className="text-xs text-zinc-500 font-mono">runtime: python 3.10</span>
                </div>

                <NotebookCell
                  value={code}
                  onChange={setCode}
                  title="main.py"
                />

                <div className="mt-4 p-4 border border-zinc-800 rounded-lg bg-[#1e1e1e]">
                  <div className="text-xs text-zinc-500 font-medium mb-2 uppercase tracking-wide">Output</div>
                  <div className="font-mono text-xs text-zinc-400">
                    Ready to execute. Click the play button to simulate a run.
                  </div>
                </div>
              </div>
            )}

            {viewMode === 'builder' && activeTab === 'environment' && (
              <div className="animate-fade-in max-w-2xl mx-auto">
                <div className="mb-6">
                  <h3 className="text-lg font-medium text-zinc-100">Environment Variables</h3>
                  <p className="text-zinc-500 text-xs mt-1">Manage secret keys and configuration map for this tool.</p>
                </div>

                {/* Add New Variable Card */}
                <div className="p-4 bg-[#1e1e1e] border border-zinc-800 rounded-xl mb-6 shadow-sm">
                  <label className="text-xs font-medium text-zinc-400 mb-3 block">Add New Variable</label>
                  <div className="flex gap-3">
                    <input
                      type="text"
                      value={newEnvKey}
                      onChange={(e) => setNewEnvKey(e.target.value)}
                      placeholder="VARIABLE_NAME"
                      className="flex-1 bg-zinc-900 border border-zinc-700/50 rounded-lg px-3 py-2 text-sm font-mono text-zinc-200 placeholder-zinc-600 focus:outline-none focus:border-blue-500/50 transition-colors"
                    />
                    <input
                      type="text"
                      value={newEnvValue}
                      onChange={(e) => setNewEnvValue(e.target.value)}
                      placeholder="Default Value"
                      className="flex-1 bg-zinc-900 border border-zinc-700/50 rounded-lg px-3 py-2 text-sm font-mono text-zinc-200 placeholder-zinc-600 focus:outline-none focus:border-blue-500/50 transition-colors"
                    />
                    <button
                      onClick={addEnvVar}
                      disabled={!newEnvKey.trim()}
                      className="px-4 py-2 bg-zinc-800 hover:bg-zinc-700 disabled:opacity-50 disabled:cursor-not-allowed text-white rounded-lg flex items-center justify-center transition-colors"
                    >
                      <Plus size={16} />
                    </button>
                  </div>
                </div>

                {/* Variables List */}
                <div className="space-y-3">
                  {Object.entries(envVars).map(([key, value]) => (
                    <div key={key} className="group flex items-center gap-3 p-3 bg-[#1e1e1e] hover:bg-zinc-800/50 border border-zinc-800 rounded-lg transition-all">
                      <div className="w-8 h-8 rounded-full bg-blue-500/10 flex items-center justify-center text-blue-500">
                        <div className="text-[10px] font-bold">VAR</div>
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="text-xs text-blue-400 font-mono mb-0.5">{key}</div>
                        <div className="flex items-center gap-2">
                          <div className="text-xs text-zinc-500 font-mono truncate max-w-[200px]" title={value}>
                            {value}
                          </div>
                        </div>
                      </div>
                      <button
                        onClick={() => removeEnvVar(key)}
                        className="opacity-0 group-hover:opacity-100 p-2 hover:bg-red-500/10 text-zinc-500 hover:text-red-500 rounded-lg transition-all"
                        title="Delete variable"
                      >
                        <Trash2 size={14} />
                      </button>
                    </div>
                  ))}

                  {Object.keys(envVars).length === 0 && (
                    <div className="text-center py-10 border-2 border-dashed border-zinc-800 rounded-xl">
                      <div className="text-zinc-600 text-sm">No environment variables defined</div>
                    </div>
                  )}
                </div>
              </div>
            )}

            {viewMode === 'builder' && activeTab === 'documentation' && (
              <div className="animate-fade-in h-full flex flex-col">
                <div className="mb-4">
                  <h3 className="text-lg font-medium text-zinc-100">Tool Documentation</h3>
                  <p className="text-zinc-500 text-xs mt-1">Write instructions on how to use this tool (Markdown supported).</p>
                </div>
                <div className="flex-1 bg-[#1e1e1e] border border-zinc-800 rounded-xl p-4 flex flex-col">
                  <textarea
                    value={documentation}
                    onChange={(e) => setDocumentation(e.target.value)}
                    placeholder="# Tool Overview&#10;&#10;Explain what this tool does and how to configure it..."
                    className="flex-1 w-full bg-transparent border-none text-zinc-200 resize-none focus:outline-none font-mono text-sm leading-6"
                  />
                </div>
                <div className="mt-2 text-xs text-zinc-500 text-right">
                  Supports Basic Markdown
                </div>
              </div>
            )}

          </div>
        </div>
      </div>
    </div>
  );

  return createPortal(modalContent, document.body);
};


// --- Main ToolNode Component ---

const ToolNode: React.FC<NodeProps<ExtendedToolNodeData>> = ({ id, data, selected }) => {
  const [isModalOpen, setIsModalOpen] = useState(false);
  const { setNodes } = useReactFlow();
  const icon = toolIcons[data.name] || toolIcons.default;
  // Temporary mock to test consumer view - randomly assign share status if not present or check for a specific name
  // In real app, this comes from DB
  const isShared = data.isShared;

  return (
    <>
      <div
        className={cn(
          "px-4 py-3 shadow-lg rounded-lg border-2 min-w-[200px] transition-all cursor-pointer backdrop-blur-md",
          selected
            ? 'border-green-500 bg-green-500/10'
            : 'border-zinc-600 bg-zinc-800 hover:border-zinc-500'
        )}
        onDoubleClick={() => setIsModalOpen(true)}
      >
        <Handle
          type="target"
          position={Position.Top}
          className="w-3 h-3 bg-green-400 border-2 border-white"
        />

        <div className="flex items-center gap-3 mb-2">
          <div className="p-2 bg-green-500/20 rounded-lg">
            <div className="flex-shrink-0">
              {icon}
            </div>
          </div>
          <div className="flex-1 min-w-0">
            <h3 className="font-semibold text-white text-sm truncate">{data.name}</h3>
            <p className="text-xs text-zinc-400 truncate">{data.description || 'No description'}</p>
          </div>
          <button
            onClick={(e) => {
              e.stopPropagation();
              setIsModalOpen(true);
            }}
            aria-label="Edit tool"
            title="Edit tool"
            className="p-1 rounded hover:bg-zinc-700/30 transition-colors"
          >
            <EditIcon className="w-4 h-4 text-zinc-400 hover:text-white" />
          </button>
        </div>

        <div className="flex items-center justify-between text-xs font-medium">
          <span className="text-zinc-400">{data.category || 'Utility'}</span>
          <span className="text-green-500 bg-green-500/10 px-1.5 py-0.5 rounded">Tool</span>
        </div>
      </div>

      <ToolNodeModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        data={{ ...data, isShared }} // Pass mock/real shared state
        onUpdate={(updatedData) => {
          setNodes((nodes) => nodes.map((node) => {
            if (node.id === id) {
              return {
                ...node,
                data: {
                  ...node.data,
                  ...updatedData
                }
              };
            }
            return node;
          }));
        }}
      />
    </>
  );
};

export default ToolNode;