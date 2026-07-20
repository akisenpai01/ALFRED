# scripts/install_all.ps1
<#
.SYNOPSIS
    Runs the full installation pipeline for Alfred AI:
    1. Installs Python dependencies.
    2. Optionally fetches external skill modules from a GitHub repo.
    3. Registers the Windows service (requires admin).

.DESCRIPTION
    This script is intended to be executed from an elevated PowerShell prompt.
    It will call `install_dependencies.ps1` to set up the virtual environment
    and required packages, then invoke `fetch_skills.ps1` to pull skill modules
    into `D:/alfred/src/skills/`.

.NOTES
    - The service registration step is separate (`register_service_fixed.ps1`).
    - If you do not wish to import external skills now, simply press Enter when
      prompted for the repository URL.
#>

# Ensure we are in the project root
Set-Location -Path "D:/alfred"

Write-Host "=== Installing Python dependencies ==="
# Run the existing dependency installer (it will activate the venv internally)
& "D:/alfred/scripts/install_dependencies.ps1"
if ($LASTEXITCODE -ne 0) {
    Write-Error "Dependency installation failed. Exiting."
    exit 1
}

# Activate the virtual environment for the remainder of this script
$venvActivate = "./.venv/Scripts/Activate.ps1"
if (Test-Path $venvActivate) {
    & $venvActivate
    Write-Host "Virtual environment activated for skill fetch."
} else {
    Write-Warning "Virtual environment activation script not found; proceeding with system Python."
}

# Prompt for external skill repository URL
$repoUrl = Read-Host "Enter the HTTPS URL of a GitHub repository that contains a src/skills/ folder (or press Enter to skip)"
if ($repoUrl) {
    Write-Host "Fetching skills from $repoUrl ..."
    # Call the fetch script; -Overwrite will replace any existing skill files
    & "D:/alfred/scripts/fetch_skills.ps1" -RepoUrl $repoUrl -Overwrite
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Skill fetch failed. Review the error messages above."
        # Continue anyway – the core system may still run without the external skills
    } else {
        Write-Host "Skill modules successfully imported."
    }
} else {
    Write-Host "No external skill repository provided – skipping skill fetch."
}

Write-Host "=== Installation complete ==="
Write-Host "You can now register the service (run as Administrator):"
Write-Host "    powershell -ExecutionPolicy Bypass -File \"D:/alfred/scripts/register_service_fixed.ps1\""
