# src/alfred_service/main.py
"""Entry point for the Alfred Windows service.

- Registers named‑pipe IPC servers for UI, perception, and skill modules.
- Starts the watchdog and update manager background threads.
- Loads configuration from `config.yaml`.
- Handles graceful shutdown when signalled.
"""

import sys
import threading
import time
import yaml
from pathlib import Path

# Import local modules (will be created later)
try:
    from .watchdog import Watchdog
    from .update_manager import UpdateManager
except ImportError:
    Watchdog = None
    UpdateManager = None

SERVICE_NAME = "AlfredAssistant"
CONFIG_PATH = Path(__file__).resolve().parents[1] / "config.yaml"

def load_config():
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(f"Config file not found at {CONFIG_PATH}")
    with open(CONFIG_PATH, "r", encoding="utf8") as f:
        return yaml.safe_load(f)

def start_ipc_server(name: str, handler):
    """Placeholder for a named‑pipe server.
    In the full implementation this would spin up a thread listening on a Windows named pipe
    and dispatch incoming JSON messages to the supplied handler.
    """
    thread = threading.Thread(target=handler, name=name, daemon=True)
    thread.start()
    return thread

def dummy_handler():
    while True:
        time.sleep(1)

def main():
    config = load_config()
    print(f"[{SERVICE_NAME}] Loaded configuration.")

    # Start IPC placeholders
    start_ipc_server("ui_ipc", dummy_handler)
    start_ipc_server("perception_ipc", dummy_handler)
    start_ipc_server("skills_ipc", dummy_handler)

    # Start watchdog and update manager if modules are available
    if Watchdog:
        watchdog = Watchdog(config)
        threading.Thread(target=watchdog.run, name="watchdog", daemon=True).start()
    if UpdateManager:
        updater = UpdateManager(config)
        threading.Thread(target=updater.run, name="updater", daemon=True).start()

    print(f"[{SERVICE_NAME}] Service is running. Press Ctrl+C to stop.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print(f"[{SERVICE_NAME}] Shutdown requested.")
        sys.exit(0)

if __name__ == "__main__":
    main()
