from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from superinterviewer.local_documents import build_material_fragment_cache, scan_local_document_library


def write_markdown(path: Path, *, source_id: str | None, title: str | None, body: str = "## 项目\n负责后端服务。") -> None:
    lines = ["---"]
    if source_id is not None:
        lines.append(f"id: {source_id}")
    if title is not None:
        lines.append(f"title: {title}")
    lines.extend(("---", "", body))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


class LocalDocumentTests(unittest.TestCase):
    def test_scan_validates_markdown_frontmatter_and_duplicate_ids(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            write_markdown(workspace / "resumes" / "valid.md", source_id="resume_001", title="后端简历")
            write_markdown(workspace / "jobs" / "valid.md", source_id="job_001", title="后端岗位")
            write_markdown(workspace / "resumes" / "missing_id.md", source_id=None, title="缺 ID")
            write_markdown(workspace / "jobs" / "dup_a.md", source_id="job_dup", title="重复岗位 A")
            write_markdown(workspace / "jobs" / "dup_b.md", source_id="job_dup", title="重复岗位 B")

            # When
            library = scan_local_document_library(workspace)

            # Then
            self.assertEqual(("resume_001",), tuple(document.source_id for document in library.resumes))
            self.assertEqual(("job_001",), tuple(document.source_id for document in library.jobs))
            reasons = "\n".join(item.reason for item in library.invalid_documents)
            self.assertIn("frontmatter.id 缺失或为空", reasons)
            self.assertIn("id 重复: job_dup", reasons)

    def test_build_fragment_cache_uses_markdown_line_spans_and_source_refs(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            write_markdown(workspace / "resumes" / "resume.md", source_id="resume_001", title="后端简历", body="## 项目\n负责订单服务。\n\n## 技术\nPython")
            write_markdown(workspace / "jobs" / "job.md", source_id="job_001", title="后端岗位", body="## 要求\n熟悉系统设计。")
            library = scan_local_document_library(workspace)

            # When
            cache = build_material_fragment_cache(workspace, "session_001", library.resumes[0], library.jobs[0])

            # Then
            self.assertTrue(cache.path.exists())
            payload = json.loads(cache.path.read_text(encoding="utf-8"))
            self.assertEqual("material_fragment_cache.v1", payload["schema_version"])
            source_refs = cache.source_refs()
            self.assertGreaterEqual(len(source_refs), 2)
            self.assertEqual({"resume", "job"}, {source_ref["source_type"] for source_ref in source_refs})
            for source_ref in source_refs:
                self.assertIn("span", source_ref)
                self.assertIn("summary", source_ref)

    def test_build_fragment_cache_adds_fallback_for_each_empty_document(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            write_markdown(workspace / "resumes" / "resume.md", source_id="resume_001", title="后端简历", body="")
            write_markdown(workspace / "jobs" / "job.md", source_id="job_001", title="后端岗位", body="## 要求\n熟悉系统设计。")
            library = scan_local_document_library(workspace)

            # When
            cache = build_material_fragment_cache(workspace, "session_001", library.resumes[0], library.jobs[0])

            # Then
            source_refs = cache.source_refs()
            self.assertEqual({"resume", "job"}, {source_ref["source_type"] for source_ref in source_refs})
            self.assertIn("未发现正文段落", "\n".join(str(source_ref["summary"]) for source_ref in source_refs))


if __name__ == "__main__":
    unittest.main()
