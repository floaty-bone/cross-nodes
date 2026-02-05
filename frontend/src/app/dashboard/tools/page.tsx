// src/app/dashboard/tools/page.tsx
"use client";

import React, { useState, useEffect } from 'react';
import { useSearchParams, useRouter } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import {
  SearchIcon, PlusIcon, CubeIcon, CodeIcon,
  DatabaseIcon, ZapIcon, GlobeIcon, FilterIcon,
  UsersIcon, MailIcon, FileTextIcon, BarChartIcon,
  UserIcon, ShareIcon
} from '@/components/ui/icons';

// Mock data for custom tools (user's own tools)
const mockCustomTools = [
  {
    id: '1',
    name: 'HTTP Request',
    description: 'Make HTTP requests to external APIs and services',
    category: 'Integration',
    icon: <GlobeIcon className="w-5 h-5 text-blue-500" />,
    status: 'active' as const,
    lastUpdated: '2024-01-15T10:30:00Z',
    publisher: 'You'
  },
  {
    id: '2',
    name: 'Data Transformer',
    description: 'Transform and manipulate data structures',
    category: 'Data Processing',
    icon: <DatabaseIcon className="w-5 h-5 text-green-500" />,
    status: 'active' as const,
    lastUpdated: '2024-01-14T14:20:00Z',
    publisher: 'You'
  },
  {
    id: '3',
    name: 'AI Chat',
    description: 'Integrate with AI models for chat completions',
    category: 'AI',
    icon: <ZapIcon className="w-5 h-5 text-purple-500" />,
    status: 'active' as const,
    lastUpdated: '2024-01-13T09:15:00Z',
    publisher: 'You'
  },
  {
    id: '5',
    name: 'File Processor',
    description: 'Read, write, and process files',
    category: 'Storage',
    icon: <FileTextIcon className="w-5 h-5 text-yellow-500" />,
    status: 'draft' as const,
    lastUpdated: '2024-01-11T11:20:00Z',
    publisher: 'You'
  }
];

// Mock data for shared/public tools
const mockSharedTools = [
  {
    id: '4',
    name: 'Email Sender',
    description: 'Send emails with templates and attachments',
    category: 'Communication',
    icon: <MailIcon className="w-5 h-5 text-orange-500" />,
    status: 'active' as const,
    lastUpdated: '2024-01-12T16:45:00Z',
    publisher: 'ToolHub Community',
    downloads: 1247,
    rating: 4.8
  },
  {
    id: '6',
    name: 'User Auth',
    description: 'Handle user authentication and authorization',
    category: 'Security',
    icon: <UsersIcon className="w-5 h-5 text-red-500" />,
    status: 'active' as const,
    lastUpdated: '2024-01-10T08:30:00Z',
    publisher: 'AuthSystems Inc',
    downloads: 892,
    rating: 4.6
  },
  {
    id: '7',
    name: 'Analytics',
    description: 'Track and analyze workflow metrics',
    category: 'Monitoring',
    icon: <BarChartIcon className="w-5 h-5 text-indigo-500" />,
    status: 'active' as const,
    lastUpdated: '2024-01-09T13:15:00Z',
    publisher: 'DataCorp',
    downloads: 567,
    rating: 4.9
  },
  {
    id: '8',
    name: 'Webhook',
    description: 'Create and manage webhook endpoints',
    category: 'Integration',
    icon: <CodeIcon className="w-5 h-5 text-pink-500" />,
    status: 'active' as const,
    lastUpdated: '2024-01-08T15:40:00Z',
    publisher: 'WebTech Solutions',
    downloads: 2103,
    rating: 4.7
  },
  {
    id: '9',
    name: 'Payment Gateway',
    description: 'Process payments with multiple providers',
    category: 'E-commerce',
    icon: <BarChartIcon className="w-5 h-5 text-emerald-500" />,
    status: 'active' as const,
    lastUpdated: '2024-01-07T12:00:00Z',
    publisher: 'PayTech',
    downloads: 3451,
    rating: 4.5
  },
  {
    id: '10',
    name: 'SMS Notifications',
    description: 'Send SMS messages globally',
    category: 'Communication',
    icon: <MailIcon className="w-5 h-5 text-cyan-500" />,
    status: 'active' as const,
    lastUpdated: '2024-01-06T09:30:00Z',
    publisher: 'CommBridge',
    downloads: 783,
    rating: 4.4
  }
];

type ViewType = 'custom' | 'shared';

export default function ToolsHub() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const [activeView, setActiveView] = useState<ViewType>('custom');
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState<string>('all');
  const [customTools, setCustomTools] = useState(mockCustomTools);
  const [sharedTools, setSharedTools] = useState(mockSharedTools);
  const [filteredCustomTools, setFilteredCustomTools] = useState(mockCustomTools);
  const [filteredSharedTools, setFilteredSharedTools] = useState(mockSharedTools);

  // Initialize view from URL params
  useEffect(() => {
    const view = searchParams.get('view') as ViewType;
    if (view && ['custom', 'shared'].includes(view)) {
      setActiveView(view);
    }
  }, [searchParams]);

  // Filter tools based on search and category
  useEffect(() => {
    const filterTools = (tools: any[]) => {
      let filtered = tools;

      if (searchQuery) {
        filtered = filtered.filter(tool =>
          tool.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
          tool.description.toLowerCase().includes(searchQuery.toLowerCase()) ||
          tool.category.toLowerCase().includes(searchQuery.toLowerCase()) ||
          tool.publisher.toLowerCase().includes(searchQuery.toLowerCase())
        );
      }

      if (selectedCategory !== 'all') {
        filtered = filtered.filter(tool => tool.category === selectedCategory);
      }

      return filtered;
    };

    setFilteredCustomTools(filterTools(customTools));
    setFilteredSharedTools(filterTools(sharedTools));
  }, [searchQuery, selectedCategory, customTools, sharedTools]);

  const handleViewChange = (view: ViewType) => {
    setActiveView(view);
    const newParams = new URLSearchParams(searchParams);
    if (view === 'custom') {
      newParams.delete('view');
    } else {
      newParams.set('view', view);
    }
    router.replace(`/dashboard/tools?${newParams.toString()}`);
  };

  const handleCreateTool = () => {
    // TODO: Implement tool creation
    console.log('Create new tool');
  };

  const handleEditTool = (toolId: string) => {
    // TODO: Implement tool editing
    console.log('Edit tool:', toolId);
  };

  const handleUseTool = (toolId: string) => {
    // TODO: Implement using shared tool
    console.log('Use shared tool:', toolId);
  };

  const getAllCategories = () => {
    const allTools = [...customTools, ...sharedTools];
    const categories = Array.from(new Set(allTools.map(tool => tool.category)));
    return ['all', ...categories];
  };

  const categories = getAllCategories();

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric'
    });
  };

  return (
    <div className="min-h-screen bg-[#111217]">
      <div className="p-8 space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-white">Tools Hub</h1>
            <p className="text-zinc-400 mt-1">
              {activeView === 'custom' && 'Create and manage your custom tools'}
              {activeView === 'shared' && 'Browse and use shared tools from the community'}
            </p>
          </div>
          {activeView === 'custom' && (
            <Button
              onClick={handleCreateTool}
              className="bg-blue-600 hover:bg-blue-700 text-white"
            >
              <PlusIcon className="w-4 h-4 mr-2" />
              New Tool
            </Button>
          )}
        </div>

        {/* View Tabs */}
        <div className="flex space-x-1 border-b border-zinc-800">
          <button
            onClick={() => handleViewChange('custom')}
            className={`px-4 py-2 text-sm font-medium border-b-2 transition-colors ${activeView === 'custom'
                ? 'border-blue-500 text-white'
                : 'border-transparent text-zinc-400 hover:text-zinc-300'
              }`}
          >
            <UserIcon className="w-4 h-4 inline mr-2" />
            My Tools
          </button>
          <button
            onClick={() => handleViewChange('shared')}
            className={`px-4 py-2 text-sm font-medium border-b-2 transition-colors ${activeView === 'shared'
                ? 'border-blue-500 text-white'
                : 'border-transparent text-zinc-400 hover:text-zinc-300'
              }`}
          >
            <ShareIcon className="w-4 h-4 inline mr-2" />
            Shared Tools
          </button>
        </div>

        {/* Search and Filter Bar */}
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="relative flex-1">
            <SearchIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 text-zinc-400 w-4 h-4" />
            <Input
              type="text"
              placeholder={
                activeView === 'custom'
                  ? "Search your tools..."
                  : "Search shared tools..."
              }
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-10 bg-zinc-900 border-zinc-700 text-white placeholder-zinc-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>
          <div className="flex gap-2">
            <FilterIcon className="w-4 h-4 text-zinc-400 mt-2" />
            <select
              value={selectedCategory}
              onChange={(e) => setSelectedCategory(e.target.value)}
              className="bg-zinc-900 border border-zinc-700 rounded-md px-3 py-2 text-sm text-white focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              {categories.map(category => (
                <option key={category} value={category} className="bg-zinc-900">
                  {category.charAt(0).toUpperCase() + category.slice(1)}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Custom Tools View */}
        {activeView === 'custom' && (
          <div className="space-y-4">
            {/* Tools Grid */}
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
              {filteredCustomTools.map((tool) => (
                <div
                  key={tool.id}
                  className="bg-[#1a1b21] border border-zinc-800 rounded-lg p-6 hover:border-zinc-600 transition-colors cursor-pointer group"
                  onClick={() => handleEditTool(tool.id)}
                >
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-zinc-800 rounded-lg group-hover:bg-zinc-700 transition-colors">
                        {tool.icon}
                      </div>
                      <div>
                        <h3 className="font-semibold text-white text-sm">{tool.name}</h3>
                        <span className={`px-2 py-1 text-xs rounded-full ${tool.status === 'active'
                            ? 'bg-green-500/20 text-green-400'
                            : 'bg-yellow-500/20 text-yellow-400'
                          }`}>
                          {tool.status}
                        </span>
                      </div>
                    </div>
                  </div>
                  <p className="text-zinc-400 text-sm mb-4 leading-relaxed">{tool.description}</p>
                  <div className="flex items-center justify-between text-xs text-zinc-500">
                    <span className="bg-zinc-800 px-2 py-1 rounded">{tool.category}</span>
                    <div className="flex items-center gap-2">
                      <UserIcon className="w-3 h-3" />
                      <span>{tool.publisher}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>

            {filteredCustomTools.length === 0 && (
              <div className="text-center py-12">
                <CubeIcon className="w-12 h-12 text-zinc-600 mx-auto mb-4" />
                <h3 className="text-lg font-medium text-zinc-300 mb-2">No tools found</h3>
                <p className="text-zinc-500 mb-4">
                  {searchQuery || selectedCategory !== 'all'
                    ? 'Try adjusting your search terms or filters'
                    : 'Get started by creating your first custom tool'}
                </p>
                <Button
                  onClick={handleCreateTool}
                  className="bg-blue-600 hover:bg-blue-700 text-white"
                >
                  <PlusIcon className="w-4 h-4 mr-2" />
                  Create Tool
                </Button>
              </div>
            )}
          </div>
        )}

        {/* Shared Tools View */}
        {activeView === 'shared' && (
          <div className="space-y-4">
            {/* Tools Grid */}
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
              {filteredSharedTools.map((tool) => (
                <div
                  key={tool.id}
                  className="bg-[#1a1b21] border border-zinc-800 rounded-lg p-6 hover:border-zinc-600 transition-colors group"
                >
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-zinc-800 rounded-lg group-hover:bg-zinc-700 transition-colors">
                        {tool.icon}
                      </div>
                      <div>
                        <h3 className="font-semibold text-white text-sm">{tool.name}</h3>
                        <div className="flex items-center gap-1 mt-1">
                          <span className="text-yellow-400 text-xs">★ {tool.rating}</span>
                          <span className="text-zinc-500 text-xs">({tool.downloads})</span>
                        </div>
                      </div>
                    </div>
                  </div>
                  <p className="text-zinc-400 text-sm mb-4 leading-relaxed">{tool.description}</p>

                  <div className="flex items-center justify-between text-xs text-zinc-500 mb-4">
                    <span className="bg-zinc-800 px-2 py-1 rounded">{tool.category}</span>
                    <span>Updated {formatDate(tool.lastUpdated)}</span>
                  </div>

                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-1 text-xs text-zinc-400">
                      <UserIcon className="w-3 h-3" />
                      <span>{tool.publisher}</span>
                    </div>
                    <Button
                      onClick={() => handleUseTool(tool.id)}
                      size="sm"
                      className="bg-green-600 hover:bg-green-700 text-white text-xs"
                    >
                      Use Tool
                    </Button>
                  </div>
                </div>
              ))}
            </div>

            {filteredSharedTools.length === 0 && (
              <div className="text-center py-12">
                <ShareIcon className="w-12 h-12 text-zinc-600 mx-auto mb-4" />
                <h3 className="text-lg font-medium text-zinc-300 mb-2">No shared tools found</h3>
                <p className="text-zinc-500 mb-4">
                  {searchQuery || selectedCategory !== 'all'
                    ? 'Try adjusting your search terms or filters'
                    : 'No shared tools match your criteria'}
                </p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}