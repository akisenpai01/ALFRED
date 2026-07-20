# src/skills/app_control.py
"""Skill module for application control.

- Windows: uses `pywinauto` to launch and manipulate apps.
- macOS: would use `osascript` (placeholder).
- Android/iOS: would call ADB or short‑cut commands (placeholder).

Functions return a simple status dict for easy testing.
"""

import sys
import subprocess
from pathlib import Path

def launch_app(app_name: str) -> dict:
    """Launch an application by name.

    On Windows we attempt to start the exe via `subprocess.Popen`. For other
    platforms the function returns a not‑implemented status.
    """
    if sys.platform.startswith("win"):
        try:
            # Simple heuristic: assume the app_name is an executable in PATH or
            # a known location under Program Files.
            proc = subprocess.Popen([app_name], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            return {"status": "started", "pid": proc.pid, "app": app_name}
        except Exception as e:
            return {"status": "error", "error": str(e), "app": app_name}
    else:
        # Placeholder for macOS, Android, iOS
        return {"status": "not_implemented", "platform": sys.platform, "app": app_name}

def close_app(app_name: str) -> dict:
    """Close an application by name.

    On Windows we use `taskkill`. Other platforms return not‑implemented.
    """
    if sys.platform.startswith("win"):
        try:
            subprocess.run(["taskkill", "/im", f"{app_name}.exe", "/f"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            return {"status": "closed", "app": app_name}
        except subprocess.CalledProcessError as e:
            return {"status": "error", "error": e.stderr.decode(errors='ignore'), "app": app_name}
    else:
        return {"status": "not_implemented", "platform": sys.platform, "app": app_name}
