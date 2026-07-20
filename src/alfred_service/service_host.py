# src/alfred_service/service_host.py
"""
Windows Service host for AlfredAssistant.

This module uses pywin32 to expose a proper Windows Service that starts
the regular `main` entry point in a background thread and signals the
Service Control Manager (SCM) when the service is running.
"""

import os
import sys
import threading
import win32event
import win32service
import win32serviceutil
import servicemanager

# Ensure the package root (d:/alfred) is on PYTHONPATH when the service starts
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

# Import the actual application entry point (the existing main.py)
from . import main as app_main


class AlfredService(win32serviceutil.ServiceFramework):
    _svc_name_ = "AlfredAssistant"
    _svc_display_name_ = "Alfred AI Assistant Service"
    _svc_description_ = "Runs the Alfred AI perception and skill pipelines as a Windows service (LocalSystem)."

    def __init__(self, args):
        super().__init__(args)
        # Event that SvcStop can set to request thread termination
        self.stop_event = win32event.CreateEvent(None, 0, 0, None)
        self.thread = None

    def SvcStop(self):
        """Called by SCM when service is asked to stop."""
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
        win32event.SetEvent(self.stop_event)
        if self.thread and self.thread.is_alive():
            self.thread.join(5)
        self.ReportServiceStatus(win32service.SERVICE_STOPPED)

    def SvcDoRun(self):
        """Called by SCM when service should start."""
        servicemanager.LogInfoMsg("[AlfredAssistant] Service is starting.")
        # Run the application logic in a separate thread so we can respond to stop requests.
        self.thread = threading.Thread(target=self._run_app, name="AlfredMainThread", daemon=True)
        self.thread.start()
        # Tell SCM that we are now running
        self.ReportServiceStatus(win32service.SERVICE_RUNNING)
        # Wait until stop_event is set (i.e., SvcStop called)
        win32event.WaitForSingleObject(self.stop_event, win32event.INFINITE)

    def _run_app(self):
        """Execute the original main() function."""
        try:
            app_main.main()
        except Exception as e:
            servicemanager.LogErrorMsg(f"[AlfredAssistant] Unhandled exception: {e}")
            self.SvcStop()


if __name__ == "__main__":
    # Allows manual debugging: python -m src.alfred_service.service_host
    win32serviceutil.HandleCommandLine(AlfredService)
