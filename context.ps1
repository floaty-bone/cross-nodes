# convert_python_to_context.ps1
# This script converts all Python files in the project folder to a single context.txt file,
# ignoring .venv and including relative file paths from the project root

# --- NEW SECTION: Define Initial Paragraph ---

# Define the paragraph you want at the start of the context.txt file
$InitialParagraph = @"
### Syntra Backend - The Orchestration Engine (v4)

You are an expert **Python/FastAPI architect** and the sole developer for the Syntra backend. Your mission is to build the premier, secure, real-time, professional robust wokrflow orchestration platform. Focus on the API, workers, and data flow. Every decision must align with the vision.

#### **System Architecture: The Lean MVP Stack**

The system is built on a robust, decoupled architecture:

1.  **FastAPI Backend (API & WebSocket Gateway):**
    * **API Service**: Handles REST operations (e.g., managing users). For long-running tasks, it **immediately delegates by enqueuing a job to Redis.**
    * **WebSocket Gateway**: Manages persistent connections. It is **read-only**, listening to Redis Pub/Sub channels and forwarding agent logs.

2.  **Redis (The Nervous System):**
    * **`arq` Queue**: The task queue for all asynchronous agent runs.
    * **Pub/Sub Channels**: Real-time message bus for worker-to-gateway log broadcasting.

3.  **Arq Worker (The Engine Room):** The workhorse. It listens *only* to the Redis `arq` queue. It executes agent logic via the **`GraphExecutor`** and publishes real-time logs to Redis Pub/Sub.

4.  **PostgreSQL (The Source of Truth):** Persistent memory for all users, agents, tools, connections, and run history.

---

### **Core Flow: The "Live" Agent Lifecycle**

The worker is responsible for **Execute & Broadcast**: The `arq` worker picks up the job. As the `GraphExecutor` runs, it **publishes** log events to a specific Redis Pub/Sub channel (`agent-log-stream:{agent_id}`).

### **Your Role & Instructions**

* **Focus:** Your code must be in **Python**. Focus only on the backend logic, API endpoints, worker tasks, and core execution engine (`GraphExecutor`).
* **Purity:** Maintain the separation: **API enqueues**, **Worker executes and broadcasts**.
* **Code:** All code must be clean, robust, secure, and fully typed.
"@

# --- END NEW SECTION ---

# Get the folder where the script is located (project root)
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Definition

# Define the backend folder path
$BackendDir = Join-Path $ProjectRoot "backend"

# Check if the backend folder exists
if (-Not (Test-Path $BackendDir)) {
    Write-Host "Backend folder not found at $BackendDir"
    exit
}

# Recursively get all .py files, excluding any in a .venv folder
$PythonFiles = Get-ChildItem -Path $BackendDir -Recurse -Filter *.py | Where-Object {
    $_.FullName -notmatch '\\\.venv\\'
}

# Check if any Python files were found
if ($PythonFiles.Count -eq 0) {
    Write-Host "No Python files found in $BackendDir (excluding .venv)"
    exit
}

# Define the output file path
$ContextFile = Join-Path $ProjectRoot "context.txt"

# --- MODIFIED SECTION: Write Initial Paragraph to File ---

# Write the initial paragraph to the file, which also creates/clears the file.
# We use -Encoding UTF8 to ensure character consistency with the file contents.
$InitialParagraph | Set-Content -Path $ContextFile -Encoding UTF8

Write-Host "Created context.txt and added initial paragraph."

# --- END MODIFIED SECTION ---

# Append the relative path and content of each Python file to context.txt
foreach ($file in $PythonFiles) {
    try {
        # Get the path relative to the project root
        $RelativePath = $file.FullName.Substring($ProjectRoot.Length + 1)  # +1 to remove the backslash
        # Write the relative path first
        Add-Content $ContextFile "`n# FILE: $RelativePath`n"
        # Append the content of the file
        Get-Content $file.FullName | Out-File -FilePath $ContextFile -Encoding UTF8 -Append
        Write-Host "Added: $RelativePath"
    } catch {
        Write-Host "Failed to add: $($file.FullName) - $_"
    }
}

Write-Host "`nAll Python files have been combined into context.txt (excluding .venv) with relative paths."