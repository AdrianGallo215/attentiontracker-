import threading
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Session:
    session_id: str
    started_at: datetime = field(default_factory=datetime.now)
    distraction_events: list = field(default_factory=list)


class SessionManager:
    def __init__(self):
        self._session: Optional[Session] = None
        self._lock = threading.Lock()

    def start(self, session_id: str) -> None:
        with self._lock:
            if self._session is not None:
                raise RuntimeError("Session already active")
            self._session = Session(session_id=session_id) 

    def end(self) -> Session:
        with self._lock:
            if self._session is None:
                raise RuntimeError("No active session")
            session = self._session
            self._session = None
            return session

    def is_active(self) -> bool:
        with self._lock:
            return self._session is not None

    def get_current_session_id(self) -> Optional[str]:
        with self._lock:
            return self._session.session_id if self._session else None
