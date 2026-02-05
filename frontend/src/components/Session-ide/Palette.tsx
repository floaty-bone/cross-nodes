"use client";
import React, { useState, useMemo, forwardRef } from 'react';
import type { NodeItem, TemplateItem } from '@/types/index';
import { 
  SearchIcon, 
  ShapesIcon, 
  LayoutTemplateIcon 
} from '@/components/ui/icons'; // Fixed imports

interface AddMenuProps {
  nodes: NodeItem[];
  templates: TemplateItem[];
  onItemDoubleClick: (item: NodeItem | TemplateItem, type: 'node' | 'template') => void;
}

const onNodeDragStart = (event: React.DragEvent, node: NodeItem) => {
  event.dataTransfer.setData('application/reactflow-item', JSON.stringify({ ...node, type: 'node' }));
  event.dataTransfer.effectAllowed = 'move';
};

const onTemplateDragStart = (event: React.DragEvent, template: TemplateItem) => {
  event.dataTransfer.setData('application/reactflow-item', JSON.stringify({ ...template, type: 'template' }));
  event.dataTransfer.effectAllowed = 'move';
};

const AddMenu = forwardRef<HTMLDivElement, AddMenuProps>(({ nodes, templates, onItemDoubleClick }, ref) => {
  const [activeTab, setActiveTab] = useState<'nodes' | 'templates'>('nodes');
  const [searchTerm, setSearchTerm] = useState('');

  const filteredNodes = useMemo(() =>
    nodes.filter(node =>
      node.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      node.description.toLowerCase().includes(searchTerm.toLowerCase())
    ), [nodes, searchTerm]);

  const filteredTemplates = useMemo(() =>
    templates.filter(template =>
      template.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      template.description.toLowerCase().includes(searchTerm.toLowerCase())
    ), [templates, searchTerm]);
  
  const nodeCategories = useMemo(() => {
    const categories = new Map<string, NodeItem[]>();
    filteredNodes.forEach(node => {
        if (!categories.has(node.category)) {
            categories.set(node.category, []);
        }
        categories.get(node.category)!.push(node);
    });
    return Array.from(categories.entries());
  }, [filteredNodes]);

  return (
    <div
      ref={ref}
      className="absolute top-0 right-0 z-50 h-full w-[280px] bg-zinc-900/60 backdrop-blur-xl border-l border-zinc-700/60 shadow-2xl flex flex-col animate-slide-in-right"
    >
      <div className="p-3 border-b border-zinc-700/60">
        <div className="relative">
          <input
            type="text"
            placeholder="Search..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full bg-zinc-800/50 border border-zinc-700/60 rounded-lg px-3 py-1 text-sm text-zinc-200 placeholder-zinc-400 focus:outline-none focus:ring-1 focus:ring-blue-500"
          />
        </div>
      </div>
      <div className="flex-shrink-0 p-2">
        <div className="flex items-center bg-zinc-800/50 rounded-lg p-1 space-x-1">
          <button
            onClick={() => setActiveTab('nodes')}
            className={`w-full flex items-center justify-center gap-1.5 px-2 py-1 text-xs font-medium rounded-md transition-all ${
              activeTab === 'nodes' ? 'bg-zinc-700 text-white' : 'text-zinc-400 hover:bg-zinc-700/50 hover:text-white'
            }`}
          >
            <ShapesIcon className="w-3.5 h-3.5" />
            Nodes
          </button>
          <button
            onClick={() => setActiveTab('templates')}
            className={`w-full flex items-center justify-center gap-1.5 px-2 py-1 text-xs font-medium rounded-md transition-all ${
              activeTab === 'templates' ? 'bg-zinc-700 text-white' : 'text-zinc-400 hover:bg-zinc-700/50 hover:text-white'
            }`}
          >
            <LayoutTemplateIcon className="w-3.5 h-3.5" />
            Templates
          </button>
        </div>
      </div>
      <div className="flex-1 overflow-y-auto p-3 space-y-4 custom-scrollbar">
        {activeTab === 'nodes' && (
          <div>
            {nodeCategories.map(([category, items]) => (
                <div key={category} className="mb-3">
                    <h3 className="text-xs font-semibold text-zinc-400 mb-2 px-1">{category}</h3>
                    <div className="grid grid-cols-2 gap-1.5">
                        {items.map(node => (
                            <div
                                key={node.id}
                                onDragStart={(event) => onNodeDragStart(event, node)}
                                onDoubleClick={() => onItemDoubleClick(node, 'node')}
                                draggable
                                className="flex items-center space-x-2 p-2 bg-zinc-800/50 rounded-lg cursor-grab hover:bg-zinc-700/70 transition-all border border-transparent hover:border-zinc-600"
                            >
                                <div className="flex-shrink-0">
                                    {node.icon}
                                </div>
                                <div className="flex-1 overflow-hidden">
                                    <p className="font-semibold text-zinc-100 text-xs truncate">{node.name}</p>
                                    <p className="text-xs text-zinc-400 truncate">{node.description}</p>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            ))}
          </div>
        )}
        {activeTab === 'templates' && (
          <div className="space-y-1.5">
            {filteredTemplates.map(template => (
              <div
                key={template.id}
                onDragStart={(event) => onTemplateDragStart(event, template)}
                onDoubleClick={() => onItemDoubleClick(template, 'template')}
                draggable
                className="flex items-center space-x-2 p-2 bg-zinc-800/50 rounded-lg cursor-grab hover:bg-zinc-700/70 transition-all border border-transparent hover:border-zinc-600"
              >
                <div className="flex-shrink-0">
                  {template.icon}
                </div>
                <div className="flex-1 overflow-hidden">
                  <p className="font-semibold text-zinc-100 text-xs truncate">{template.name}</p>
                  <p className="text-xs text-zinc-400 truncate">{template.description}</p>
                  <p className="text-[11px] text-zinc-500 mt-0.5">{template.nodeCount} nodes</p>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
});

AddMenu.displayName = 'AddMenu';
export default AddMenu;