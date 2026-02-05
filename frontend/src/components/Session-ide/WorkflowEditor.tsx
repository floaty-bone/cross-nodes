// src/components/Session-ide/WorkflowEditor.tsx
"use client";

import React, { useState, useRef, useCallback, useEffect } from 'react';
import ReactFlow, {
    ReactFlowProvider,
    Controls,
    Background,
    useNodesState,
    useEdgesState,
    MiniMap,
    type Node as ReactFlowNode,
    type Edge,
    type ReactFlowInstance,
    type Viewport,
    addEdge,
    Connection,
} from 'reactflow';
import type { NodeItem, TemplateItem, ThreadNodeData, ToolNodeData, Thread, Tool, Network } from '@/types';
import AddMenu from './Palette';
import ThreadNode from '@/components/Session-ide/nodes/ThreadNode';
import ToolNode from './nodes/ToolNode';
import { PlusIcon, XIcon } from '@/components/ui/icons';
import { apiClient } from '@/lib/api';
import 'reactflow/dist/style.css';

const nodeTypes = {
    threadNode: ThreadNode,
    toolNode: ToolNode,
};

interface WorkflowEditorProps {
    workflowName: string;
    workflowId: string;
    SessionId: string;
    nodes: NodeItem[];
    templates: TemplateItem[];
}

const initialEdges: Edge[] = [];

const WorkflowEditor: React.FC<WorkflowEditorProps> = ({
    workflowName,
    workflowId,
    SessionId,
    nodes: paletteNodes,
    templates
}) => {
    const reactFlowWrapper = useRef<HTMLDivElement>(null);
    const [nodes, setNodes, onNodesChange] = useNodesState([]);
    const [edges, setEdges, onEdgesChange] = useEdgesState(initialEdges);
    const [reactFlowInstance, setReactFlowInstance] = useState<ReactFlowInstance | null>(null);
    const [isDeployed, setIsDeployed] = useState(false);
    const [isMenuOpen, setIsMenuOpen] = useState(false);
    const [isLoading, setIsLoading] = useState(true);
    const [networkData, setNetworkData] = useState<Network | null>(null);
    const menuRef = useRef<HTMLDivElement>(null);
    const viewportUpdateTimeoutRef = useRef<NodeJS.Timeout | null>(null);
    const hasRestoredViewport = useRef(false);

    // Load network, threads, and tools when component mounts (only once)
    useEffect(() => {
        const loadNetworkData = async () => {
            try {
                setIsLoading(true);

                // Fetch network details to get viewport state
                const network: Network = await apiClient.getNetwork(workflowId);
                setNetworkData(network);

                // Fetch threads and tools in parallel
                const [threadsResponse, toolsResponse] = await Promise.all([
                    apiClient.listThreads(workflowId),
                    apiClient.listTools(workflowId)
                ]);

                // Convert backend threads to ReactFlow nodes
                const threadNodes: ReactFlowNode[] = threadsResponse.items.map((thread: Thread, index: number) => {
                    const position = (thread.position_x !== undefined && thread.position_x !== null &&
                        thread.position_y !== undefined && thread.position_y !== null)
                        ? { x: thread.position_x, y: thread.position_y }
                        : { x: 100 + (index * 200), y: 100 + (index * 100) };

                    return {
                        id: thread.id,
                        type: 'threadNode',
                        position,
                        data: {
                            label: thread.name,
                            name: thread.name,
                            description: thread.description || '',
                            category: 'Agents',
                            icon: 'thread',
                            systemPrompt: thread.instructions || '',
                            scheduledActions: [],
                            threadId: thread.id,
                        } as ThreadNodeData,
                    };
                });

                // Convert backend tools to ReactFlow nodes
                const toolNodes: ReactFlowNode[] = toolsResponse.items.map((tool: Tool, index: number) => {
                    const position = (tool.position_x !== undefined && tool.position_x !== null &&
                        tool.position_y !== undefined && tool.position_y !== null)
                        ? { x: tool.position_x, y: tool.position_y }
                        : { x: 400 + (index * 200), y: 300 + (index * 100) };

                    return {
                        id: tool.id,
                        type: 'toolNode',
                        position,
                        data: {
                            label: tool.name,
                            name: tool.name,
                            description: tool.description || '',
                            category: 'Tools',
                            icon: 'tool',
                            toolId: tool.id,
                        } as ToolNodeData,
                    };
                });

                // Create edges for tools that are connected to threads
                const toolEdges: Edge[] = toolsResponse.items
                    .filter((tool: Tool) => tool.thread_id)
                    .map((tool: Tool) => ({
                        id: `edge-${tool.thread_id}-${tool.id}`,
                        source: tool.thread_id!,
                        target: tool.id,
                        sourceHandle: 'bottom',
                        targetHandle: 'top',
                    }));

                setNodes([...threadNodes, ...toolNodes]);
                setEdges(toolEdges);
            } catch (error) {
                console.error('Failed to load network data:', error);
            } finally {
                setIsLoading(false);
            }
        };

        loadNetworkData();
    }, [workflowId, setNodes, setEdges]);

    // Restore viewport when ReactFlow instance is ready and we have network data
    useEffect(() => {
        if (reactFlowInstance && networkData && !hasRestoredViewport.current && !isLoading) {
            if (networkData.viewport_zoom !== undefined && networkData.viewport_zoom !== null) {
                const viewport: Viewport = {
                    x: networkData.viewport_x || 0,
                    y: networkData.viewport_y || 0,
                    zoom: networkData.viewport_zoom || 1,
                };

                setTimeout(() => {
                    reactFlowInstance.setViewport(viewport);
                    hasRestoredViewport.current = true;
                }, 100);
            }
        }
    }, [reactFlowInstance, networkData, isLoading]);

    // Handle viewport changes (pan/zoom) with debouncing
    const handleMoveEnd = useCallback((_event: any, viewport: Viewport) => {
        if (viewportUpdateTimeoutRef.current) {
            clearTimeout(viewportUpdateTimeoutRef.current);
        }

        viewportUpdateTimeoutRef.current = setTimeout(async () => {
            try {
                await apiClient.updateNetwork(workflowId, {
                    viewport_zoom: viewport.zoom,
                    viewport_x: viewport.x,
                    viewport_y: viewport.y,
                });
            } catch (error) {
                console.error('Failed to save viewport state:', error);
            }
        }, 500);
    }, [workflowId]);

    // Handle node drag end - save position to backend
    const handleNodeDragStop = useCallback(async (_event: any, node: ReactFlowNode) => {
        if (node.type === 'threadNode' && node.data.threadId) {
            try {
                await apiClient.updateThread(node.data.threadId, {
                    position_x: node.position.x,
                    position_y: node.position.y,
                });
            } catch (error) {
                console.error(`Failed to save position for thread ${node.data.threadId}:`, error);
            }
        } else if (node.type === 'toolNode' && node.data.toolId) {
            try {
                await apiClient.updateTool(node.data.toolId, {
                    position_x: node.position.x,
                    position_y: node.position.y,
                });
            } catch (error) {
                console.error(`Failed to save position for tool ${node.data.toolId}:`, error);
            }
        }
    }, []);

    // Handle node deletion - delete from backend
    const handleNodesDelete = useCallback(async (nodesToDelete: ReactFlowNode[]) => {
        for (const node of nodesToDelete) {
            if (node.type === 'threadNode' && node.data.threadId) {
                try {
                    await apiClient.deleteThread(node.data.threadId);
                } catch (error) {
                    console.error(`Failed to delete thread ${node.data.threadId}:`, error);
                }
            } else if (node.type === 'toolNode' && node.data.toolId) {
                try {
                    await apiClient.deleteTool(node.data.toolId);
                } catch (error) {
                    console.error(`Failed to delete tool ${node.data.toolId}:`, error);
                }
            }
        }
    }, []);

    // Handle edge connection - update tool's thread_id in backend
    const onConnect = useCallback(
        async (params: Connection) => {
            // Add edge to UI immediately
            setEdges((eds) => addEdge(params, eds));

            // Update backend if connecting a tool to a thread
            const sourceNode = nodes.find(n => n.id === params.source);
            const targetNode = nodes.find(n => n.id === params.target);

            if (sourceNode?.type === 'threadNode' && targetNode?.type === 'toolNode' && targetNode.data.toolId) {
                try {
                    await apiClient.updateTool(targetNode.data.toolId, {
                        thread_id: params.source,
                    });
                } catch (error) {
                    console.error('Failed to connect tool to thread:', error);
                    // Optionally remove the edge if backend update fails
                    setEdges((eds) => eds.filter(e => e.id !== `reactflow__edge-${params.source}${params.sourceHandle || ''}-${params.target}${params.targetHandle || ''}`));
                }
            }
        },
        [setEdges, nodes]
    );

    // Handle edge deletion - set tool's thread_id to null in backend
    const handleEdgesDelete = useCallback(async (edgesToDelete: Edge[]) => {
        for (const edge of edgesToDelete) {
            const targetNode = nodes.find(n => n.id === edge.target);

            if (targetNode?.type === 'toolNode' && targetNode.data.toolId) {
                try {
                    await apiClient.updateTool(targetNode.data.toolId, {
                        thread_id: null,
                    });
                } catch (error) {
                    console.error('Failed to disconnect tool from thread:', error);
                }
            }
        }
    }, [nodes]);

    const onDragOver = useCallback((event: React.DragEvent) => {
        event.preventDefault();
        event.dataTransfer.dropEffect = 'move';
    }, []);

    // Create thread in backend when dropped
    const createThread = useCallback(async (item: NodeItem, position: { x: number; y: number }) => {
        try {
            const thread = await apiClient.createThread({
                name: item.name || 'New Thread',
                description: item.description,
                instructions: '',
                network_id: workflowId,
                position_x: position.x,
                position_y: position.y,
            });

            const newNode: ReactFlowNode = {
                id: thread.id,
                type: 'threadNode',
                position,
                data: {
                    ...item,
                    label: thread.name,
                    systemPrompt: thread.instructions || '',
                    scheduledActions: [],
                    threadId: thread.id,
                } as ThreadNodeData,
            };

            setNodes((nds) => nds.concat(newNode));
        } catch (error) {
            console.error('Failed to create thread:', error);
            alert('Failed to create thread. Please try again.');
        }
    }, [workflowId, setNodes]);

    // Create tool in backend when dropped
    const createTool = useCallback(async (item: NodeItem, position: { x: number; y: number }) => {
        try {
            const tool = await apiClient.createTool({
                name: item.name || 'New Tool',
                description: item.description,
                tool_type: 'generic',
                network_id: workflowId,
                position_x: position.x,
                position_y: position.y,
            });

            const newNode: ReactFlowNode = {
                id: tool.id,
                type: 'toolNode',
                position,
                data: {
                    ...item,
                    label: tool.name,
                    toolId: tool.id,
                } as ToolNodeData,
            };

            setNodes((nds) => nds.concat(newNode));
        } catch (error) {
            console.error('Failed to create tool:', error);
            alert('Failed to create tool. Please try again.');
        }
    }, [workflowId, setNodes]);

    const onDrop = useCallback(
        async (event: React.DragEvent) => {
            event.preventDefault();

            if (!reactFlowInstance || !reactFlowWrapper.current) {
                return;
            }

            const reactFlowBounds = reactFlowWrapper.current.getBoundingClientRect();
            const itemString = event.dataTransfer.getData('application/reactflow-item');

            if (!itemString) {
                return;
            }

            const item = JSON.parse(itemString);
            const position = reactFlowInstance.project({
                x: event.clientX - reactFlowBounds.left,
                y: event.clientY - reactFlowBounds.top,
            });

            if (item.type === 'node') {
                if (item.name === 'Thread') {
                    await createThread(item, position);
                } else {
                    // Other node types are tools
                    await createTool(item, position);
                }
            } else {
                // Template node - treat as tool
                await createTool(item, position);
            }
        },
        [reactFlowInstance, createThread, createTool]
    );

    const handleItemDoubleClick = useCallback(async (item: NodeItem | TemplateItem, type: 'node' | 'template') => {
        if (!reactFlowInstance || !reactFlowWrapper.current) {
            return;
        }

        const { width, height } = reactFlowWrapper.current.getBoundingClientRect();
        const position = reactFlowInstance.project({
            x: width / 2,
            y: height / 2,
        });

        if (type === 'node') {
            if (item.name === 'Thread') {
                await createThread(item as NodeItem, position);
            } else {
                await createTool(item as NodeItem, position);
            }
        } else {
            // Template - treat as tool
            await createTool(item as NodeItem, position);
        }
    }, [reactFlowInstance, createThread, createTool]);

    useEffect(() => {
        const handleClickOutside = (event: MouseEvent) => {
            if (menuRef.current && !menuRef.current.contains(event.target as Node)) {
                const target = event.target as HTMLElement;
                if (!target.closest('[data-menu-button]')) {
                    setIsMenuOpen(false);
                }
            }
        };

        if (isMenuOpen) {
            document.addEventListener('mousedown', handleClickOutside);
        } else {
            document.removeEventListener('mousedown', handleClickOutside);
        }

        return () => {
            document.removeEventListener('mousedown', handleClickOutside);
        };
    }, [isMenuOpen]);

    // Cleanup timeout on unmount
    useEffect(() => {
        return () => {
            if (viewportUpdateTimeoutRef.current) {
                clearTimeout(viewportUpdateTimeoutRef.current);
            }
        };
    }, []);

    return (
        <div className="flex h-screen bg-[#0C0D10] text-gray-200 overflow-hidden">
            <div className="flex-1 flex flex-col relative" ref={reactFlowWrapper}>
                <div className="absolute top-6 left-0 right-0 z-40 flex justify-center">
                    <div className="flex items-center space-x-4 backdrop-blur-md bg-zinc-900/40 px-4 py-2 rounded-xl border border-zinc-700/40 shadow-lg">
                        <button
                            data-menu-button
                            onClick={() => setIsMenuOpen(!isMenuOpen)}
                            className="flex items-center gap-2 px-3 py-1.5 text-sm font-medium text-zinc-200 border border-zinc-700/40 rounded-lg bg-zinc-800/30 backdrop-blur-sm hover:bg-zinc-700/40 transition-all shadow-sm"
                        >
                            {isMenuOpen ? <XIcon className="w-4 h-4" /> : <PlusIcon className="w-4 h-4" />}
                            {isMenuOpen ? 'Close' : 'Add'}
                        </button>

                        <div className={`flex items-center overflow-hidden transition-all duration-300 ease-in-out ${isMenuOpen ? 'max-w-0 opacity-0' : 'max-w-xs opacity-100'}`}>
                            <div className="flex items-center space-x-4 pl-4">
                                <div className="w-px h-6 bg-zinc-700/40"></div>

                                <div className="flex items-center space-x-2">
                                    <span className="text-sm text-zinc-400 whitespace-nowrap">Deploy</span>
                                    <button
                                        onClick={() => setIsDeployed(!isDeployed)}
                                        className={`relative w-10 h-5 rounded-full backdrop-blur-sm transition-all duration-300 border border-zinc-600/30 ${isDeployed ? 'bg-green-400/30' : 'bg-zinc-700/30'
                                            }`}
                                    >
                                        <span
                                            className={`absolute inset-y-0 my-auto left-0.5 w-4 h-4 bg-white/80 backdrop-blur-md rounded-full transform transition-transform duration-300 shadow-sm ${isDeployed ? 'translate-x-5' : ''
                                                }`}
                                        ></span>
                                    </button>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>

                {isMenuOpen && (
                    <AddMenu
                        ref={menuRef}
                        nodes={paletteNodes}
                        templates={templates}
                        onItemDoubleClick={handleItemDoubleClick}
                    />
                )}

                {isLoading ? (
                    <div className="flex items-center justify-center h-full">
                        <div className="text-zinc-400">Loading network...</div>
                    </div>
                ) : (
                    <ReactFlowProvider>
                        <ReactFlow
                            nodes={nodes}
                            edges={edges}
                            onNodesChange={onNodesChange}
                            onEdgesChange={onEdgesChange}
                            onNodesDelete={handleNodesDelete}
                            onEdgesDelete={handleEdgesDelete}
                            onNodeDragStop={handleNodeDragStop}
                            onMoveEnd={handleMoveEnd}
                            onConnect={onConnect}
                            onInit={setReactFlowInstance}
                            onDrop={onDrop}
                            onDragOver={onDragOver}
                            nodeTypes={nodeTypes}
                            fitView={!networkData?.viewport_zoom}
                            className="dark-flow"
                        >
                            <Controls />
                            <MiniMap
                                nodeStrokeWidth={3}
                                zoomable
                                pannable
                                className="bg-zinc-900 border border-zinc-700 rounded-lg"
                            />
                            <Background color="#3a4f4b" gap={16} />
                        </ReactFlow>
                    </ReactFlowProvider>
                )}
            </div>
        </div>
    );
};

export default WorkflowEditor;