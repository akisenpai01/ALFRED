# src/alfred_service/update_manager.py
"""Simple update manager for Alfred.

Checks a remote JSON endpoint for a newer version, downloads the package,
and triggers a graceful service restart. This is a minimal working
implementation – you can extend it with robust error handling, digital
signatures, and rollback logic.
"""

import os
import sys
import json
import urllib.request
import subprocess
import threading
import time
import logging
from typing import Dict

logger = logging.getLogger("Alfred.UpdateManager")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
formatter = logging.Formatter("[%(asctime)s] %(levelname)s %(name)s: %(message)s")
handler.setFormatter(formatter)
logger.addHandler(handler)

class UpdateManager:
    def __init__(self, config: Dict, check_interval: float = 3600.0):
        """Create an UpdateManager.

        Args:
            config: Configuration dict containing ``update_url`` (JSON endpoint).
            check_interval: Seconds between update checks (default: 1 hour).
        """
        self.config = config
        self.interval = check_interval
        self._stop_event = threading.Event()
        self.current_version = self._read_current_version()

    def _read_current_version(self) -> str:
        # Expect a VERSION file next to this module.
        version_file = os.path.join(os.path.dirname(__file__), "..", "VERSION")
        try:
            with open(version_file, "r", encoding="utf8") as f:
                return f.read().strip()
        except FileNotFoundError:
            return "0.0.0"

    def _fetch_remote_info(self) -> Dict:
        url = self.config.get("update_url")
        if not url:
            raise ValueError("'update_url' not configured")
        with urllib.request.urlopen(url) as resp:
            return json.load(resp)

    def _download_and_replace(self, download_url: str):
        # Simplified: download zip to temp, extract over the current folder.
        import shutil, tempfile, zipfile
        tmp_dir = tempfile.mkdtemp()
        zip_path = os.path.join(tmp_dir, "update.zip")
        logger.info(f"Downloading update from {download_url}")
        urllib.request.urlretrieve(download_url, zip_path)
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(tmp_dir)
        # Overwrite current project directory (be careful!).
        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        for item in os.listdir(tmp_dir):
            src = os.path.join(tmp_dir, item)
            dst = os.path.join(project_root, item)
            if os.path.isdir(src):
                if os.path.exists(dst):
                    shutil.rmtree(dst)
                shutil.move(src, dst)
            else:
                shutil.move(src, dst)
        shutil.rmtree(tmp_dir)
        logger.info("Update applied; restarting service")
        # Trigger service restart by exiting; Windows service manager will
        # restart according to its recovery settings.
        sys.exit(0)

    def run(self):
        logger.info("Update manager started")
        while not self._stop_event.is_set():
            try:
                info = self._fetch_remote_info()
                remote_version = info.get("version")
                if remote_version and remote_version != self.current_version:
                    logger.info(f"New version {remote_version} available (current {self.current_version})")
                    download_url = info.get("download_url")
                    if download_url:
                        self._download_and_replace(download_url)
                else:
                    logger.debug("No new version found")
            except Exception as exc:
                logger.exception("Failed to check for updates")
            time.sleep(self.interval)
        logger.info("Update manager stopped")

    def stop(self):
        self._stop_event.set()
