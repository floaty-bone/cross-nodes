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

# Define base directories
$srcDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$backendDir = Split-Path $srcDir
$outputFile = Join-Path $srcDir "all_code.txt"

# Clear old output if exists
if (Test-Path $outputFile) {
    Remove-Item $outputFile
}

# --- NEW: Write the InitialParagraph at the top of the file ---
Add-Content -Path $outputFile -Value $InitialParagraph
Add-Content -Path $outputFile -Value "`n`n---`n`n"

# Define folders to scan
$folders = @("models", "crud", "api", "schemas")

# Iterate through each folder
foreach ($folder in $folders) {
    $folderPath = Join-Path $srcDir $folder

    if (Test-Path $folderPath) {
        # Get all .py files recursively
        $files = Get-ChildItem -Path $folderPath -Recurse -Filter *.py

        foreach ($file in $files) {
            # Get relative path from backend
            $relativePath = $file.FullName.Replace($backendDir, "").TrimStart("\","/")

            # Add header
            Add-Content -Path $outputFile -Value "#backend\$relativePath"
            Add-Content -Path $outputFile -Value ""  # Empty line

            # Add file content
            Get-Content -Path $file.FullName | Add-Content -Path $outputFile

            # Add separator line
            Add-Content -Path $outputFile -Value "`n"
        }
    }
}

Write-Host "✅ All Python files have been merged into $outputFile with the initial paragraph added."
