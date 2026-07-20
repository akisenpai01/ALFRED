# scripts/register_service_fixed.ps1
# PowerShell script to register Alfred AI Assistant as a Windows service (LocalSystem).

$serviceName = "AlfredAssistant"
$displayName = "Alfred AI Assistant Service"
$description = "Runs the Alfred AI perception and skill pipelines as a Windows service (LocalSystem)."
$projectRoot = "D:/alfred"
$pythonExe = "$projectRoot/.venv/Scripts/python.exe"
$scriptPath = "$projectRoot/src/alfred_service/service_host.py"

# Verify required files exist
if (-Not (Test-Path $pythonExe)) {
    Write-Host "Python executable not found at $pythonExe"
    exit 1
}
if (-Not (Test-Path $scriptPath)) {
    Write-Host "Service entry point not found at $scriptPath"
    exit 1
}

# Construct command line for the service (quote paths)
$binPath = "`"$pythonExe`" `"$scriptPath`""

# Remove existing service if present
if (Get-Service -Name $serviceName -ErrorAction SilentlyContinue) {
    Write-Host "Removing existing service $serviceName..."
    sc.exe delete $serviceName | Out-Null
    Start-Sleep -Seconds 2
}

# Create the service
Write-Host "Creating Windows service $serviceName..."
sc.exe create $serviceName binPath= $binPath start= auto DisplayName= "$displayName"
sc.exe description $serviceName "$description"

# Start the service
Write-Host "Starting service $serviceName..."
sc.exe start $serviceName

Write-Host "Service $serviceName installed and started."
