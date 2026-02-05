# Thread and Tool Implementation Summary

## Backend Implementation

### 1. Database Models Created

#### Tool Model (`backend/src/models/tool.py`)
- **Fields**:
  - `id`: UUID primary key
  - `name`: Tool name (string, max 255)
  - `description`: Optional description (string, max 500)
  - `tool_type`: Type of tool (string, max 100) - e.g., 'api', 'function', 'database'
  - `configuration`: Optional JSON configuration (text)
  - `is_active`: Boolean flag for active status
  - `thread_id`: Foreign key to threads table
  - `created_at`, `updated_at`: Timestamps

- **Relationship**: Many-to-one with Thread (one thread can have multiple tools)

#### Thread Model Updates (`backend/src/models/thread.py`)
- Added `tools` relationship: One-to-many with Tool
- Existing relationships: `network`, `scheduled_tasks`

### 2. Schemas (Pydantic Models)

#### Thread Schemas (`backend/src/schemas/thread.py`)
- `ThreadBase`: name, description, instructions
- `ThreadCreate`: extends ThreadBase + network_id
- `ThreadUpdate`: all fields optional
- `ThreadResponse`: includes id, timestamps, and scheduled_tasks list
- `ThreadListResponse`: paginated list response

#### ScheduledTask Schemas
- `ScheduledTaskBase`: scheduled_at, description, recurrence
- `ScheduledTaskCreate`, `ScheduledTaskUpdate`, `ScheduledTaskResponse`

#### Tool Schemas (`backend/src/schemas/tool.py`)
- `ToolBase`: name, description, tool_type, configuration, is_active
- `ToolCreate`: extends ToolBase + thread_id
- `ToolUpdate`: all fields optional
- `ToolResponse`: includes id, thread_id, timestamps
- `ToolListResponse`: paginated list response

### 3. CRUD Operations

#### Thread CRUD (`backend/src/crud/thread.py`)
- `get_thread(thread_id)` - with scheduled_tasks loaded
- `get_network_threads(network_id, skip, limit)` - paginated
- `count_network_threads(network_id)`
- `create_thread(thread_in)`
- `update_thread(thread_id, thread_in)`
- `delete_thread(thread_id)`

#### ScheduledTask CRUD
- `get_scheduled_task(task_id)`
- `get_thread_tasks(thread_id)`
- `create_scheduled_task(thread_id, task_in)`
- `update_scheduled_task(task_id, task_in)`
- `delete_scheduled_task(task_id)`

#### Tool CRUD (`backend/src/crud/tool.py`)
- `get_tool(tool_id)`
- `get_thread_tools(thread_id, skip, limit)` - paginated
- `count_thread_tools(thread_id)`
- `create_tool(tool_in)`
- `update_tool(tool_id, tool_in)`
- `delete_tool(tool_id)`

### 4. API Endpoints

#### Thread Endpoints (`/api/v1/threads`)
- `GET /threads?network_id={id}` - List threads for a network (paginated)
- `POST /threads` - Create a new thread
- `GET /threads/{thread_id}` - Get specific thread
- `PATCH /threads/{thread_id}` - Update thread
- `DELETE /threads/{thread_id}` - Delete thread

#### ScheduledTask Endpoints
- `POST /threads/{thread_id}/tasks` - Create task for thread
- `GET /threads/{thread_id}/tasks` - List tasks for thread
- `PATCH /threads/tasks/{task_id}` - Update task
- `DELETE /threads/tasks/{task_id}` - Delete task

#### Tool Endpoints (`/api/v1/tools`)
- `GET /tools?thread_id={id}` - List tools for a thread (paginated)
- `POST /tools` - Create a new tool
- `GET /tools/{tool_id}` - Get specific tool
- `PATCH /tools/{tool_id}` - Update tool
- `DELETE /tools/{tool_id}` - Delete tool

**Authorization**: All endpoints verify user ownership through the session → network → thread hierarchy.

## Frontend Implementation

### API Client Methods (`frontend/src/lib/api.ts`)

#### Thread Methods
- `listThreads(networkId, page, pageSize)`
- `createThread(data)` - data includes name, description, instructions, network_id
- `getThread(threadId)`
- `updateThread(threadId, data)`
- `deleteThread(threadId)`

#### ScheduledTask Methods
- `createScheduledTask(threadId, data)`
- `listScheduledTasks(threadId)`
- `updateScheduledTask(taskId, data)`
- `deleteScheduledTask(taskId)`

#### Tool Methods
- `listTools(threadId, page, pageSize)`
- `createTool(data)` - data includes name, description, tool_type, configuration, is_active, thread_id
- `getTool(toolId)`
- `updateTool(toolId, data)`
- `deleteTool(toolId)`

## Next Steps for Frontend Integration

### 1. Database Migration
Run Alembic migration to create the `tools` table and update the `threads` table:
```bash
cd backend
alembic revision --autogenerate -m "Add tools table and thread-tool relationship"
alembic upgrade head
```

### 2. Frontend Canvas Integration
You need to implement:

1. **Drag & Drop Thread Nodes**:
   - Update the Palette component to include Thread nodes
   - Handle drag events to drop Thread nodes onto the canvas
   - Call `apiClient.createThread()` when a thread is dropped

2. **Connect Tools to Threads**:
   - Implement visual connections between Tool nodes and Thread nodes
   - Use ReactFlow edges to represent the relationship
   - Call `apiClient.createTool()` when a tool is connected to a thread

3. **Node Data Management**:
   - Store thread data in ReactFlow nodes
   - Update node data when threads are modified
   - Sync with backend using the API methods

### Example Usage

```typescript
// Create a thread when dropped on canvas
const handleThreadDrop = async (position: { x: number; y: number }) => {
  const thread = await apiClient.createThread({
    name: "New Agent",
    description: "AI Agent",
    network_id: currentNetworkId
  });
  
  // Add to ReactFlow nodes
  addNode({
    id: thread.id,
    type: 'thread',
    position,
    data: thread
  });
};

// Create a tool and connect to thread
const handleToolConnect = async (toolType: string, threadId: string) => {
  const tool = await apiClient.createTool({
    name: `${toolType} Tool`,
    tool_type: toolType,
    thread_id: threadId,
    is_active: true
  });
  
  return tool;
};
```

## Database Relationships

```
Session (1) ──→ (N) Network (1) ──→ (N) Thread (1) ──→ (N) Tool
                                      │
                                      └──→ (N) ScheduledTask
```

All models are properly set up with CASCADE delete, so deleting a session will cascade delete all networks, threads, tools, and scheduled tasks.
