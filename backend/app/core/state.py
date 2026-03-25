from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from threading import Lock
from typing import Any, Dict, Optional


@dataclass
class DemoState:
    latest_tasks: Optional[Dict[str, Any]] = None
    latest_report: Optional[Dict[str, Any]] = None
    latest_scoreboard: Optional[Dict[str, Any]] = None
    lock: Lock = field(default_factory=Lock)

    def set_tasks(self, payload: Dict[str, Any]) -> None:
        with self.lock:
            self.latest_tasks = deepcopy(payload)

    def get_tasks(self) -> Optional[Dict[str, Any]]:
        with self.lock:
            return deepcopy(self.latest_tasks)

    def set_report(self, payload: Dict[str, Any]) -> None:
        with self.lock:
            self.latest_report = deepcopy(payload)

    def get_report(self) -> Optional[Dict[str, Any]]:
        with self.lock:
            return deepcopy(self.latest_report)

    def set_scoreboard(self, payload: Dict[str, Any]) -> None:
        with self.lock:
            self.latest_scoreboard = deepcopy(payload)

    def get_scoreboard(self) -> Optional[Dict[str, Any]]:
        with self.lock:
            return deepcopy(self.latest_scoreboard)


demo_state = DemoState()

