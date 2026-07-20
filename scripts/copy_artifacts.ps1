# scripts/copy_artifacts.ps1
# PowerShell script that copies generated artifact files from the Antigravity IDE brain folder
# into the actual Alfred project directory (D:/alfred).
# This is useful after the AI has generated code under the brain artifacts.

# Define source root (artifact folder) – this path is stable for the current conversation.
$brainRoot = "C:/Users/Atiyab Rehman/.gemini/antigravity-ide/brain/bddc20b3-7114-43b3-9dac-17a8a2dd2300"

# Destination project root
$destRoot = "D:/alfred"

# List of relative paths to copy (add more as new artifacts are generated)
$files = @(
    "src/perception/voice/wake_word.py",
    "src/perception/voice/stt_vosk.py",
    "src/perception/voice/emotion_classifier.py",
    "src/perception/gesture/camera.py"
)

foreach ($rel in $files) {
    $src = Join-Path $brainRoot $rel
    $dst = Join-Path $destRoot $rel
    $dstDir = Split-Path $dst -Parent
    if (-Not (Test-Path $dstDir)) {
        New-Item -ItemType Directory -Force -Path $dstDir | Out-Null
    }
    Write-Host "Copying $src -> $dst"
    Copy-Item -Path $src -Destination $dst -Force
}

Write-Host "All artifact files copied to project directory."
