import threading
from datetime import datetime


class TwinControlState:
    def __init__(self, client_id: str = "default_client", audience_mode: str = "client"):
        self._lock = threading.Lock()
        self.is_paused = False          # True when user clicks "Take Over Live"
        self.camera_enabled = True      # False for graceful audio-only fallback
        self.client_id = client_id
        self.audience_mode = audience_mode  # "client" | "internal"
        self.status_text = "Initializing"
        self.last_escalation = None
        self.logs = []

    def toggle_pause(self, paused: bool = None) -> bool:
        with self._lock:
            self.is_paused = (not self.is_paused) if paused is None else paused
            self.status_text = "HUMAN TAKEOVER (MUTED)" if self.is_paused else "ACTIVE IN CALL"
            return self.is_paused

    def toggle_camera(self, enabled: bool = None) -> bool:
        with self._lock:
            self.camera_enabled = (not self.camera_enabled) if enabled is None else enabled
            return self.camera_enabled

    def set_context(self, client_id: str = None, audience_mode: str = None):
        with self._lock:
            if client_id:
                self.client_id = client_id.strip()
            if audience_mode in ("client", "internal"):
                self.audience_mode = audience_mode

    def add_log(self, speaker: str, text: str, risk: str = "GREEN"):
        with self._lock:
            entry = {
                "time": datetime.now().strftime("%H:%M:%S"),
                "speaker": speaker,
                "text": text,
                "risk": risk,
            }
            self.logs.append(entry)
            if risk in ("RED", "YELLOW"):
                self.last_escalation = entry

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "is_paused": self.is_paused,
                "camera_enabled": self.camera_enabled,
                "client_id": self.client_id,
                "audience_mode": self.audience_mode,
                "status_text": self.status_text,
                "last_escalation": self.last_escalation,
                "logs": self.logs[-30:],
            }
