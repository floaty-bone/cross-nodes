# -------------------------------
# Combined Script: Description + OpenAPI + Frontend TSX
# -------------------------------

# Path to the src folder
$srcPath = Join-Path -Path $PSScriptRoot -ChildPath "src"

# Path for the output file
$outputFile = Join-Path -Path $PSScriptRoot -ChildPath "context.txt"

# Remove context.txt if it exists
if (Test-Path $outputFile) {
    Remove-Item $outputFile
}

# -------------------------------
# 1. Add the system architecture and role description at the top
# -------------------------------
$headerText = @"
1. Core Vision & MissionSyntra is a visual-first, extensible platform for building, executing, and sharing complex AI and data automations. Our mission is to bridge the gap between no-code simplicity and pro-code power.We will achieve this by providing an intuitive, responsive, drag-and-drop canvas (the "Project IDE") where users build workflows from nodes. The platform's true power lies in its extensibility: users are not limited to default nodes. They can create Custom Nodes using Python or JavaScript and build reusable Sub-Workflows. These creations can then be shared across a global library, fostering a community and accelerating development.The architecture is built on Next.js (App Router) and React, prioritizing a clean separation of concerns, a highly responsive user experience, and a robust, scalable backend model.2. Core Architectural PrinciplesStrict Context Separation: The application is divided into two primary contexts:The Dashboard (/dashboard/*): The global management area. This is for managing resources across all projects (e.g., finding projects, managing global templates, registering new node types).The Project IDE (/projects/[projectId]/*): The focused creation area. This is a full-screen, self-contained "workbench" for building and testing workflows within a single project. It has its own layout and state.Three Tiers of Reusability: This model is central to Syntra's power:Tier 1: Sub-Workflows (Project-Internal): Reusable graphs within a single project. They are created in the project and dragged onto other workflows as a SubWorkflowNode.Tier 2: Templates (Cross-Project): A starter kit or copyable pattern. Users browse the global /dashboard/templates gallery and copy a template into their project. This is a copy-on-use model to prevent cross-project dependencies and breaking changes.Tier 3: Custom Nodes (Global-Extensible): New, code-based node functionality. Defined once in the /dashboard/nodes registry, they become available in the node palette for all projects, just like default nodes.State-Driven & URL-Bound: The UI is a direct reflection of the application state.Global State (URL): The Next.js App Router controls the primary context (Dashboard vs. IDE) and the active resource (which project, which workflow).IDE State (Zustand): A client-side useProjectStore (Zustand) manages the complex state of the workbench, such as the file tree, open tabs, and the in-memory JSON of the active workflow graph.Real-time Feedback Loop: Workflow execution is asynchronous. A WebSocket connection is fundamental, streaming structured logs from the execution engine directly to the IDE's RunMonitor panel, providing immediate feedback.3. Global Layout: The DashboardThis is the main application shell, controlled by a persistent global sidebar navigation.File: (dashboard)/layout.tsxComponent: GlobalSidebar.tsxSidebar Items (Global Context Switcher)Projects (/dashboard/projects): The main hub. View all projects, monitor executions, and audit system activity.Templates (/dashboard/templates): A global gallery of workflow/sub-workflow templates. Users browse and "copy to project."Custom Nodes (/dashboard/nodes): A registry where users define new, code-based node types that become globally available.Settings (/dashboard/settings): Global account settings, API keys, and the secure Credentials Vault.4. Dashboard Section DetailsProjects Hub (/dashboard/projects)This is the default landing page. It uses internal navigation (e.g., a segmented control) to switch between three views:Explorer View (Default)Route: /dashboard/projectsPurpose: Displays a grid or list of all user projects.Actions: Create new project, search/filter projects. Clicking a project navigates the user to the Project IDE (/projects/[projectId]).Monitor ViewRoute: /dashboard/projects?view=monitor (or /dashboard/projects/monitor)Purpose: A global dashboard of all workflow executions across all projects.UI: Shows a table of recent/running workflows with status (Running, Succeeded, Failed), timestamps, and a link to view the detailed logs (which links to /projects/[projectId]/workflow/[workflowId]?runId=[runId]).Activity ViewRoute: /dashboard/projects?view=activity (or /dashboard/projects/activity)Purpose: A global audit log for system-level and user actions (e.g., "User A created project X," "System update applied"). This is for auditing, not workflow debugging.Template Gallery (/dashboard/templates)Purpose: A searchable, filterable (by tags like "AI," "Data," "Utility") gallery of pre-built workflows.Core Logic: Clicking "Use Template" prompts the user to select a project. The template's JSON is then copied into that project as a new workflow, ensuring project independence.Custom Node Registry (/dashboard/nodes)Purpose: The interface for defining new, globally available node types.UI: A form with:Metadata: Node Name (e.g., "Summarize Text"), Description, Icon, Category (for the palette).Interface Definition (Inputs/Outputs): A schema builder (e.g., add text field, add file input, add dropdown) to define the node's configuration form and its data outputs.Code Editor: A built-in editor (e.g., Monaco) to write the node's logic (Python, JS).The Node Contract: The user's code must adhere to a specific function signature (e.g., def execute(inputs: dict, context: dict) -> dict:). The inputs are populated from the node's config form, and the context provides access to credentials (from the vault) and other run-time info. The returned dictionary maps to the node's defined outputs.Global Settings (/dashboard/settings)User Profile: Account details, password, etc.Credentials Vault: A secure key-value store for secrets (e.g., OPENAI_API_KEY). Users add secrets here. Nodes in the IDE can then reference these secrets (e.g., {{secrets.OPENAI_API_KEY}}) without exposing the value in the workflow JSON.Global Environment Variables: Non-secret values available to all projects.5. Core Experience: The Project IDE (Workbench)This is a separate, full-screen layout (/projects/[projectId]/layout.tsx) that does not include the global dashboard sidebar. It's a focused environment for creation.IDE Routes/projects/[projectId]: Loads the project context (layout) but may redirect to the last-opened workflow or a project overview./projects/[projectId]/workflow/[workflowId]: The primary route. This opens a specific workflow or sub-workflow in the central editor./projects/[projectId]/settings: Project-specific settings (e.g., project-level environment variables, access control).IDE Layout (Three-Panel Design)Left Sidebar: Project Explorer (ProjectExplorer.tsx)UI: A collapsible tree-view component (e.g., shadcn/ui/Tree).Structure: Displays all assets within the current project:Workflows (folder, main graphs)Sub-Workflows (folder, reusable graphs)Scripts (folder, code files for custom nodes)Function: Manages all file operations (create, rename, delete). Clicking a workflow/sub-workflow updates the URL to /.../workflow/[workflowId], which triggers the center panel to load it.Center Panel: Workflow Editor (WorkflowEditor.tsx)This is the main workspace, composed of several key components:WorkflowTabs.tsx: Renders a list of tabs for all open workflows (like VS Code). This component reads the list of open files from the Zustand store. Clicking a tab updates the active workflowId in the store and URL.NodePalette.tsx: A draggable/collapsible panel (likely on the left edge of the center panel) listing all available nodes. It's searchable and categorized:Default Nodes (Trigger, If, Loop, etc.)Custom Nodes (From /dashboard/nodes)This Project's Sub-WorkflowsWorkflowCanvas.tsx: The main event. This component (built with React Flow / xyflow) subscribes to the active workflowId. When it changes, it fetches the corresponding graph JSON from the Zustand store and renders the nodes and edges. It handles all drag, drop, and connection logic.ConfigPanel.tsx: A contextual panel (on the right side) that renders the configuration form for the currently selected node.Bottom Panel: Execution Monitor (RunMonitor.tsx)UI: A resizable, collapsible bottom panel (like a terminal).Function: When a workflow is run, this panel connects to the WebSocket server for that specific run. It streams and displays structured, nested logs.Nesting: When a SubWorkflowNode starts, its logs appear as an indented, collapsible group within the parent log stream.Historical Logs: If the URL contains ?runId=[runId], this panel fetches and displays the static logs for that past run.6. State, Data, & Execution ModelState Management (Zustand)We will use a primary useProjectStore for the IDE.State:projectFiles: The file tree structure for ProjectExplorer.tsx.openWorkflowIds: An array of workflowIds for WorkflowTabs.tsx.activeWorkflowId: The currently visible workflow.workflowGraphs: A Map<workflowId, GraphJson> holding the in-memory state of all open graphs.Flow:User clicks a file in ProjectExplorer.ProjectExplorer calls a store action openFile(workflowId).This action adds the workflowId to openWorkflowIds (if not present), sets activeWorkflowId, and asynchronously fetches the graph JSON, placing it in the workflowGraphs map.WorkflowCanvas (listening to activeWorkflowId) re-renders with the new graph from the workflowGraphs map.Data PersistenceThe workflow graph (the GraphJson from React Flow) is the source of truth.Saving: When the user saves (e.g., Ctrl+S, auto-save), the current GraphJson for the activeWorkflowId is taken from the Zustand store and sent to the backend via an API call (e.g., PATCH /api/workflows/[workflowId]).Execution ModelUser clicks "Run" in the WorkflowEditor.Client sends a request: POST /api/workflows/[workflowId]/run.The backend validates the workflow, generates a runId, and enqueues the job in a separate execution service/worker.The backend immediately returns the runId to the client.The RunMonitor.tsx component opens a WebSocket connection: ws://.../runs/[runId].The execution service runs the workflow step-by-step, streaming log events (e.g., NODE_START, NODE_FINISH, NODE_ERROR, LOG_OUTPUT) over the WebSocket.The RunMonitor receives these events and appends them to its log display.7. Final Routing Map (Summary)/dashboard
├── /projects
│   ├── (default)     -> Project Explorer (Grid/List)
│   ├── ?view=monitor -> Global Execution Monitor
│   └── ?view=activity-> Global Activity/Audit Log
├── /templates        -> Global Template Gallery
├── /nodes            -> Custom Node Registry
└── /settings         -> Global Settings & Credentials Vault

/projects
├── /[projectId]
│   ├── (layout)        -> The 3-Panel Project IDE
│   ├── /workflow/[workflowId] -> Loads a graph into the IDE canvas
│   └── /settings       -> Project-specific settings
"@

# Write the header at the top of the file
Add-Content -Path $outputFile -Value $headerText
Add-Content -Path $outputFile -Value "`n"

# -------------------------------
# 3. Append all frontend .tsx files
# -------------------------------
$tsxFiles = Get-ChildItem -Path $srcPath -Recurse -File -Filter *.tsx

foreach ($file in $tsxFiles) {
    $relativePath = $file.FullName.Substring($PSScriptRoot.Length + 1)
    Add-Content -Path $outputFile -Value ("# " + $relativePath)
    
    # Read file content (compatible with all PowerShell versions)
    $content = [System.IO.File]::ReadAllText($file.FullName)
    
    Add-Content -Path $outputFile -Value $content
    Add-Content -Path $outputFile -Value ""
}

# -------------------------------
# 4. Append custom files from backend (optional)
# -------------------------------
$customFiles = @(
    #"backend/src/core/email.py"
    #"backend/.env"
    #"backend/src/schemas/auth.py"
    #"backend/src/schemas/user.py"
    #"backend/src/api/v1/endpoints/auth.py"
    #"backend/src/api/v1/endpoints/users.py"
    #"backend/src/api/v1/api.py"
    #"backend/src/main.py"
    #"backend/src/core/security.py"
    #"backend/src/core/rate_limiter.py"
)

# Get the parent folder of frontend (i.e., the root folder containing both frontend and backend)
$rootFolder = Split-Path -Parent $PSScriptRoot

foreach ($filePath in $customFiles) {
    $fullPath = Join-Path -Path $rootFolder -ChildPath $filePath
    if (Test-Path $fullPath) {
        Add-Content -Path $outputFile -Value ("# Custom File: " + $filePath)
        
        # Read file content safely without -Raw
        $content = [System.IO.File]::ReadAllText($fullPath)
        
        Add-Content -Path $outputFile -Value $content
        Add-Content -Path $outputFile -Value "`n"
        Write-Host "✅ Custom file appended: $filePath"
    } else {
        Write-Host "⚠️ Custom file not found: $filePath"
    }
}
