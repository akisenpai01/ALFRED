# scripts/register_service.ps1
# PowerShell script that registers the Alfred AI assistant as a Windows service.
# Adjust paths if you move the project.

# Variables – change these if your layout differs
$serviceName = "AlfredAssistant"
$displayName = "Alfred AI Assistant Service"
$description = "Runs the Alfred AI perception and skill pipelines as a Windows service (LocalSystem)."
$projectRoot = "D:/alfred"
$pythonExe = "$projectRoot/.venv/Scripts/python.exe"
$scriptPath = "$projectRoot/src/alfred_service/main.py"

# Ensure the virtual environment and script exist
if (-Not (Test-Path $pythonExe)) {
    Write-Host "Python executable not found at $pythonExe – please run the install script first."
    exit 1
}
if (-Not (Test-Path $scriptPath)) {
    Write-Host "Service entry point not found at $scriptPath"
    exit 1
}

# Build the command line that the service will execute
$binPath = "`"$pythonExe`" `"$scriptPath`""

# Delete existing service if it already exists
if (Get-Service -Name $serviceName -ErrorAction SilentlyContinue) {
    sc.exe delete $serviceName | Out-Null
    Start-Sleep -Seconds 2
}

# Create the service
Write-Host "Creating Windows service '$serviceName'..."
sc.exe create $serviceName binPath= $binPath start= auto DisplayName= "$displayName"
sc.exe description $serviceName "$description"

# Start the service
Write-Host "Starting service '$serviceName'..."
sc.exe start $serviceName

Write-Host "Service '$serviceName' installed and started."
