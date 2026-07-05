from __future__ import annotations

import json
from pathlib import Path

from superinterviewer.storage.event_validation import EventInput
from superinterviewer.storage.session_store import SessionStore, read_events_for_session, state_path_for_session
from superinterviewer.storage.state_rebuilder import SessionStateSnapshot, rebuild_session_state


class WorkspaceStore:
    def __init__(self, workspace_root: str | Path) -> None:
        self._workspace_root = Path(workspace_root)
        self._session_store = SessionStore(self._workspace_root)

    def append_event(self, record: EventInput) -> None:
        self._session_store.append_event(record)

    def rebuild_state(self, session_id: str) -> SessionStateSnapshot:
        snapshot = rebuild_session_state(read_events_for_session(self._workspace_root, session_id))
        path = state_path_for_session(self._workspace_root, session_id)
        path.write_text(
            json.dumps(snapshot.to_dict(), ensure_ascii=False, sort_keys=True, indent=2) + "\n",
            encoding="utf-8",
        )
        return snapshot

__all__ = ("WorkspaceStore",)
