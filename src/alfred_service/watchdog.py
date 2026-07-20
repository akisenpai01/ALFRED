# src/alfred_service/watchdog.py
"""Watchdog service for Alfred.

Monitors the health of perception threads and other background components.
If any component stops responding, the watchdog logs a warning and can
optionally restart the component or request a graceful shutdown.
"""

import threading
import time
import logging
from typing import Dict, Callable

logger = logging.getLogger("Alfred.Watchdog")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
formatter = logging.Formatter("[%(asctime)s] %(levelname)s %(name)s: %(message)s")
handler.setFormatter(formatter)
logger.addHandler(handler)

class Watchdog:
    def __init__(self, config: Dict, check_interval: float = 5.0):
        """Create a watchdog.

        Args:
            config: Configuration dict loaded from ``config.yaml``.
            check_interval: Seconds between health checks.
        """
        self.config = config
        self.interval = check_interval
        self._components: Dict[str, Callable[[], bool]] = {}
        self._stop_event = threading.Event()

    def register(self, name: str, health_check: Callable[[], bool]):
        """Register a component with a health‑check callable.

        The callable must return ``True`` if the component is healthy.
        """
        self._components[name] = health_check
        logger.info(f"Registered component '{name}' with watchdog")

    def run(self):
        logger.info("Watchdog started")
        while not self._stop_event.is_set():
            for name, check in list(self._components.items()):
                try:
                    healthy = check()
                except Exception as exc:
                    logger.exception(f"Health check for '{name}' raised an exception")
                    healthy = False
                if not healthy:
                    logger.warning(f"Component '{name}' is unhealthy – taking action")
                    # In a full implementation we could restart the component.
            time.sleep(self.interval)
        logger.info("Watchdog stopped")

    def stop(self):
        self._stop_event.set()
