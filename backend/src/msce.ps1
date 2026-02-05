# convert_all_python_to_context.ps1
# This script scans all subfolders (recursively) from the folder where it is located,
# finds all Python (.py) files (excluding .venv), and combines them into context.txt
# with relative paths and an initial context paragraph at the top.

# --- INITIAL CONTEXT PARAGRAPH ---

$InitialParagraph = @"
### Syntra Backend - The Orchestration Engine (v4)

You are an expert **Python/FastAPI architect** and the sole developer for the Syntra backend. Your mission is to build the premier, secure, real-time, professional robust workflow orchestration platform. Focus on the API, workers, and data flow. Every decision must align with the vision.

#### **System Architecture: The Lean MVP Stack**

The system is built on a robust, decoupled architecture:

1.  **FastAPI Backend (API & WebSocket Gateway):**
    * **API Service**: Handles REST operations (e.g., managing users). For long-running tasks, it **immediately delegates by enqueuing a job to Redis.**
    * **WebSocket Gateway**: Manages persistent connections. It is **read-only**, listening to Redis Pub/Sub channels and forwarding agent logs.

2.  **Redis (The Nervous System):**
    * **\`arq\` Queue**: The task queue for all asynchronous agent runs.
    * **Pub/Sub Channels**: Real-time message bus for worker-to-gateway log broadcasting.

3.  **Arq Worker (The Engine Room):** The workhorse. It listens *only* to the Redis \`arq\` queue. It executes agent logic via the **\`GraphExecutor\`** and publishes real-time logs to Redis Pub/Sub.

4.  **PostgreSQL (The Source of Truth):** Persistent memory for all users, agents, tools, connections, and run history.

---

### **Core Flow: The "Live" Agent Lifecycle**

The worker is responsible for **Execute & Broadcast**: The \`arq\` worker picks up the job. As the \`GraphExecutor\` runs, it **publishes** log events to a specific Redis Pub/Sub channel (\`agent-log-stream:{agent_id}\`).

### **Your Role & Instructions**

* **Focus:** Your code must be in **Python**. Focus only on the backend logic, API endpoints, worker tasks, and core execution engine (\`GraphExecutor\`).
* **Purity:** Maintain the separation: **API enqueues**, **Worker executes and broadcasts**.
* **Code:** All code must be clean, robust, secure, and fully typed.
"@

# --- END INITIAL CONTEXT PARAGRAPH ---

# Get the directory where this script is located
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Definition

# Find all .py files recursively, excluding .venv folders
$PythonFiles = Get-ChildItem -Path $ProjectRoot -Recurse -Filter *.py | Where-Object {
    $_.FullName -notmatch '\\\.venv\\'
}

# Exit if no Python files found
if ($PythonFiles.Count -eq 0) {
    Write-Host "No Python files found (excluding .venv)."
    exit
}

# Output file path
$ContextFile = Join-Path $ProjectRoot "context.txt"

# Write the initial paragraph (creates or overwrites context.txt)
$InitialParagraph | Set-Content -Path $ContextFile -Encoding UTF8
Write-Host "Created context.txt and added initial paragraph."

# Append each file’s relative path and content
foreach ($file in $PythonFiles) {
    try {
        $RelativePath = $file.FullName.Substring($ProjectRoot.Length + 1)
        Add-Content $ContextFile "`n# FILE: $RelativePath`n"
        Get-Content $file.FullName | Out-File -FilePath $ContextFile -Encoding UTF8 -Append
        Write-Host "Added: $RelativePath"
    } catch {
        Write-Host "Failed to add: $($file.FullName) - $_"
    }
}

Write-Host "`nAll Python files have been combined into context.txt (excluding .venv) with relative paths."
