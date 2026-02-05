// src/app/Sessions/[SessionId]/Networks/[NetworkId]/page.tsx
"use client";

import React from 'react';
import { useParams } from 'next/navigation';
import WorkflowEditor from '@/components/Session-ide/WorkflowEditor';

// Mock data - replace with actual API call
const mockWorkflows = {
  'wf-1': { name: 'Onboard New User' },
  'wf-2': { name: 'Process Payments' },
  'wf-3': { name: 'Generate Weekly Report' },
  'wf-4': { name: 'Customer Support Ticket Routing' },
  'swf-1': { name: 'Send Welcome Email' },
  'swf-2': { name: 'Validate Address' },
  'swf-3': { name: 'Stripe Charge' },
};

// Mock nodes and templates data
const mockNodes = [
  {
    id: 'thread-1',
    name: 'Thread',
    description: 'AI agent with tools and scheduling',
    category: 'Agents',
    icon: <div className="w-4 h-4 bg-blue-500 rounded flex items-center justify-center text-white">T</div>
  },
  {
    id: 'http-1',
    name: 'HTTP Request',
    description: 'Make HTTP requests to APIs',
    category: 'Integration',
    icon: <div className="w-4 h-4 bg-green-500 rounded flex items-center justify-center text-white">H</div>
  },
  {
    id: 'transform-1',
    name: 'Data Transform',
    description: 'Transform and manipulate data',
    category: 'Data Processing',
    icon: <div className="w-4 h-4 bg-blue-500 rounded flex items-center justify-center text-white">D</div>
  },
  {
    id: 'db-1',
    name: 'Database Query',
    description: 'Execute database operations',
    category: 'Data Storage',
    icon: <div className="w-4 h-4 bg-orange-500 rounded flex items-center justify-center text-white">DB</div>
  },
  {
    id: 'file-1',
    name: 'File Operation',
    description: 'Read, write, and manage files',
    category: 'Storage',
    icon: <div className="w-4 h-4 bg-purple-500 rounded flex items-center justify-center text-white">F</div>
  }
];

const mockTemplates = [
  {
    id: '1',
    name: 'E-commerce Flow',
    description: 'Complete e-commerce workflow',
    nodeCount: 5,
    icon: <div>🛒</div>
  }
];

export default function WorkflowPage() {
  const params = useParams();
  const SessionId = params.SessionId as string;
  const NetworkId = params.NetworkId as string;

  const workflow = mockWorkflows[NetworkId as keyof typeof mockWorkflows] || {
    name: 'Untitled Workflow'
  };

  return (
    <WorkflowEditor
      workflowName={workflow.name}
      workflowId={NetworkId}
      SessionId={SessionId}
      nodes={mockNodes}
      templates={mockTemplates}
    />
  );
}