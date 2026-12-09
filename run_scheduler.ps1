# ============================================================================
# Daily Sales Simulator Scheduler - PowerShell Script
# ============================================================================
# This PowerShell script runs the automated scheduler that generates and 
# inserts sales data into the database every day at midnight.

# Get project directory
$projectDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $projectDir

# Create output directories
$outputDir = Join-Path $projectDir "output"
$salesDir = Join-Path $outputDir "daily_sales"

if (-not (Test-Path $outputDir)) { New-Item -ItemType Directory -Path $outputDir | Out-Null }
if (-not (Test-Path $salesDir)) { New-Item -ItemType Directory -Path $salesDir | Out-Null }

# Log file
$logFile = Join-Path $outputDir "scheduler_runs.log"

# Log function
function Write-Log {
    param(
        [string]$Message,
        [ValidateSet('INFO', 'ERROR', 'WARNING')]
        [string]$Level = 'INFO'
    )
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $logMessage = "[$timestamp] [$Level] $Message"
    Write-Host $logMessage
    Add-Content -Path $logFile -Value $logMessage
}

# Main
Write-Log "Scheduler starting..." "INFO"

try {
    # Run scheduler
    python simulator\scheduler.py
    
    if ($LASTEXITCODE -eq 0) {
        Write-Log "Scheduler completed successfully" "INFO"
    } else {
        Write-Log "Scheduler exited with code: $LASTEXITCODE" "ERROR"
    }
}
catch {
    Write-Log "Error running scheduler: $_" "ERROR"
}

Write-Log "Scheduler stopped" "INFO"
