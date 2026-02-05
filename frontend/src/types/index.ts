// src/types/index.ts
export interface NodeItem {
    id: string;
    name: string;
    description: string;
    category: string;
    icon: React.ReactNode;
}

export interface TemplateItem {
    id: string;
    name: string;
// src/types/index.ts
export interface NodeItem {
    id: string;
    name: string;
    description: string;
    category: string;
    icon: React.ReactNode;
}

export interface TemplateItem {
    id: string;
    name: string;
    description: string;
    nodeCount: number;
    icon: React.ReactNode;
}

// Node data interfaces
export interface ScheduledAction {
    // Define properties for scheduled actions here
    // Example:
    // id: string;
    // type: 'message' | 'tool_call';
    // content: string;
    // scheduled_time: string;
}

export interface ThreadNodeData {
    label: string;
    name: string;
    description: string;
    category: string;
    icon: string;
    systemPrompt: string;
    scheduledActions: ScheduledAction[];
    threadId?: string; // Backend thread ID
}

export interface ToolNodeData {
    label: string;
    name: string;
    description: string;
    category: string;
    icon: string;
    toolId?: string; // Backend tool ID
    code?: string; // Python implementation
    envVars?: Record<string, string>; // Environment variables
}