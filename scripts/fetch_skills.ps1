# scripts/fetch_skills.ps1
<#
.SYNOPSIS
    Downloads a remote skill repository (GitHub zip archive) and copies its src/skills folder
    into the local project at D:/alfred/src/skills

.DESCRIPTION
    This script is used by the Alfred installation process to pull external skill
    modules (Python .py files) from a public GitHub repository. The repository
    must expose a `src/skills/` directory containing the skill modules.

.PARAMETER RepoUrl
    The HTTPS URL to the GitHub repository (e.g. https://github.com/owner/repo).
    The script will download the default branch (or the branch specified in
    -Branch).

.PARAMETER Branch
    Optional branch name to download. Defaults to "main".

.PARAMETER Overwrite
    Switch that, when present, will overwrite existing skill files with the
    downloaded versions. Without this switch, existing files are left untouched.

.EXAMPLE
    .\fetch_skills.ps1 -RepoUrl "https://github.com/AlfredAI/alfred-skills" -Branch main -Overwrite
#>
param(
    [Parameter(Mandatory=$true)]
    [string]$RepoUrl,
    [string]$Branch = "main",
    [switch]$Overwrite
)

# Resolve repo owner and name
if ($RepoUrl -match "https://github.com/([^/]+)/([^/]+)(\.git)?$") {
    $owner = $matches[1]
    $repo = $matches[2]
} else {
    Write-Error "RepoUrl must be a valid GitHub HTTPS URL."
    exit 1
}

$zipUrl = "https://github.com/$owner/$repo/archive/refs/heads/$Branch.zip"
$tempDir = Join-Path -Path $env:TEMP -ChildPath "alfred_skills_$(Get-Random)"
New-Item -ItemType Directory -Path $tempDir | Out-Null

Write-Host "Downloading $zipUrl..."
$zipPath = Join-Path $tempDir "repo.zip"
try {
    Invoke-WebRequest -Uri $zipUrl -OutFile $zipPath -UseBasicParsing -ErrorAction Stop
} catch {
    Write-Error "Failed to download zip archive: $_"
    Remove-Item -Recurse -Force $tempDir
    exit 1
}

Write-Host "Extracting archive..."
Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::ExtractToDirectory($zipPath, $tempDir)

# The zip extracts to a folder named repo-branch
$extractedFolder = Get-ChildItem -Path $tempDir -Directory | Select-Object -First 1
$skillsSource = Join-Path $extractedFolder.FullName "src/skills"
if (-Not (Test-Path $skillsSource)) {
    Write-Error "The repository does not contain src/skills directory."
    Remove-Item -Recurse -Force $tempDir
    exit 1
}

$dest = "D:/alfred/src/skills"
Write-Host "Copying skill modules to $dest"
Get-ChildItem -Path $skillsSource -Filter "*.py" | ForEach-Object {
    $targetPath = Join-Path $dest $_.Name
    if (Test-Path $targetPath -and -not $Overwrite) {
        Write-Host "Skipping existing $_.Name (use -Overwrite to replace)"
    } else {
        Copy-Item -Path $_.FullName -Destination $targetPath -Force
        Write-Host "Copied $_.Name"
    }
}

# Cleanup
Remove-Item -Recurse -Force $tempDir
Write-Host "Skill fetch completed."
