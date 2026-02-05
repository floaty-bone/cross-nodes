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
# System architecture and role description
"@

# Write the header at the top of the file
Add-Content -Path $outputFile -Value $headerText
Add-Content -Path $outputFile -Value "`n"

# -------------------------------
# 2. Specify directories to exclude
# -------------------------------
$excludeDirs = @(
    "src\app\auth"
    "src\app\dashboard"
    "node_modules",
    "tests",
    "dist",
    "ignoredFolder"  # Add any folder you want to exclude here
)

# -------------------------------
# 3. Append all frontend .tsx and .ts files, excluding specified directories
# -------------------------------
$allFiles = Get-ChildItem -Path $srcPath -Recurse -File -Include *.ts, *.tsx

foreach ($file in $allFiles) {
    # Check if the file's full path contains any of the excluded directories
    $skip = $false
    foreach ($dir in $excludeDirs) {
        if ($file.FullName -like "*\$dir\*") {
            $skip = $true
            break
        }
    }

    if ($skip) {
        Write-Host "🚫 Skipping excluded directory file: $($file.FullName)"
        continue
    }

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
