from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from typing import Final

from superinterviewer.runtime import commit as commit_module


ROOT: Final = Path(__file__).resolve().parents[1]
APPEND_EVENT_SCAN_DIRS: Final = ("agents", "tools", "cli", "context", "runtime", "storage")


def append_event_boundary_offenders(root: Path, checked_dirs: tuple[str, ...] = APPEND_EVENT_SCAN_DIRS) -> list[str]:
    offenders: list[str] = []
    for dirname in checked_dirs:
        base = root / "superinterviewer" / dirname
        if not base.exists():
            continue
        for path in base.rglob("*.py"):
            text = path.read_text(encoding="utf-8")
            if has_forbidden_append_event_reference(path.relative_to(root), text):
                offenders.append(path.relative_to(root).as_posix())
    return offenders


def has_forbidden_append_event_reference(relative_path: Path, text: str) -> bool:
    if "append_event(" not in text and ".append_event" not in text:
        return False
    parts = relative_path.parts
    if len(parts) < 3 or parts[0] != "superinterviewer":
        return True
    if parts[1] == "runtime":
        return runtime_file_has_forbidden_append_event_reference(parts[2], text)
    if parts[1] == "storage":
        return storage_file_has_forbidden_append_event_reference(parts[2], text)
    return True


def runtime_file_has_forbidden_append_event_reference(filename: str, text: str) -> bool:
    if filename == "commit.py":
        return False
    if filename == "dependencies.py":
        return any(append_event_line_is_forbidden(line, {"def append_event("}) for line in text.splitlines())
    return True


def storage_file_has_forbidden_append_event_reference(filename: str, text: str) -> bool:
    if filename == "workspace_store.py":
        allowed_fragments = {"def append_event(", "self._session_store.append_event"}
    elif filename == "session_store.py":
        allowed_fragments = {"def append_event("}
    else:
        return True
    return any(append_event_line_is_forbidden(line, allowed_fragments) for line in text.splitlines())


def append_event_line_is_forbidden(line: str, allowed_fragments: set[str]) -> bool:
    if "append_event(" not in line and ".append_event" not in line:
        return False
    for fragment in allowed_fragments:
        if fragment in line:
            return False
    return True


class AppendEventBoundaryTests(unittest.TestCase):
    def test_commit_module_is_only_append_event_import_boundary(self) -> None:
        # When
        offenders = append_event_boundary_offenders(ROOT)

        # Then
        self.assertEqual([], offenders)
        self.assertNotIn("StateCommitAdapter", commit_module.__all__)

    def test_append_event_boundary_scan_flags_non_commit_runtime_call(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            runtime_dir = root / "superinterviewer" / "runtime"
            runtime_dir.mkdir(parents=True)
            planted = runtime_dir / "runtime.py"
            planted.write_text("def bypass(store):\n    store.append_event({})\n", encoding="utf-8")

            # When
            offenders = append_event_boundary_offenders(root, ("runtime",))

        # Then
        self.assertEqual(["superinterviewer/runtime/runtime.py"], offenders)


if __name__ == "__main__":
    unittest.main()
