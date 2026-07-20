# scripts/install_dependencies.ps1
# PowerShell script to install all Python dependencies required by Alfred AI.
# Run this script from an elevated PowerShell prompt.

# Ensure we are in the project root
Set-Location -Path "D:/alfred"

# Create a virtual environment (optional but recommended)
if (-Not (Test-Path -Path ".venv")) {
    python -m venv .venv
    Write-Host "Virtual environment created at .venv"
}

# Activate the virtual environment
$venvActivate = "./.venv/Scripts/Activate.ps1"
if (Test-Path $venvActivate) {
    & $venvActivate
    Write-Host "Virtual environment activated."
} else {
    Write-Host "Virtual environment activation script not found; using system Python."
}

# Upgrade pip
python -m pip install --upgrade pip

# Install required packages. The versions can be tuned as needed.
$requirements = @(
    "tensorflow-lite",
    "vosk",
    "sounddevice",
    "numpy",
    "opencv-python",
    "mediapipe",
    "torch",   # Needed for emotion classifier (if using a torch model)
    "transformers"  # For huggingface pipelines (optional)
)

foreach ($pkg in $requirements) {
    Write-Host "Installing $pkg..."
    python -m pip install $pkg
}

Write-Host "All dependencies installed."
