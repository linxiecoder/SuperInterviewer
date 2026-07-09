from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from superinterviewer.local_documents import scan_local_document_library
from superinterviewer.story_library import (
    ProjectProfile,
    StoryLibrary,
    StoryLibraryConflictError,
    StoryMaterial,
    create_project_profile_from_resume,
    story_library_menu_entries,
)


def write_markdown(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "\n".join(("---", "id: resume_001", "title: 后端简历", "---", "", body)) + "\n",
        encoding="utf-8",
    )


class StoryLibraryTests(unittest.TestCase):
    def test_project_profile_can_be_extracted_or_manual_and_blocks_card_fact_conflict(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            write_markdown(workspace / "resumes" / "resume.md", "## 项目\nrole=owner\n负责订单服务拆分。")
            resume = scan_local_document_library(workspace).resumes[0]
            library = StoryLibrary(workspace)

            # When
            extracted = create_project_profile_from_resume(resume)
            manual = ProjectProfile(profile_id="manual_profile", title="", facts=())
            library.save_project_profile(extracted)
            library.save_project_profile(manual)
            card = library.upsert_story_card(
                project_id="resume_001",
                theme="订单服务拆分",
                content="候选人参与了订单服务拆分。",
                material_ids=(),
                facts=("role=contributor",),
            )

            # Then
            snapshot = library.snapshot()
            self.assertIn("role=owner", extracted.facts)
            self.assertEqual(2, len(snapshot["project_profiles"]))
            self.assertTrue(card.unreviewed)
            with self.assertRaises(StoryLibraryConflictError):
                library.save_project_profile(ProjectProfile("resume_001", "后端简历", ("role=owner",)))

    def test_material_pool_keeps_high_score_project_answers_and_blocks_conflicting_card_generation(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            library = StoryLibrary(Path(tmpdir))
            low_score = StoryMaterial("low", "project_001", "session_001", "question_001", 3.4, "低分回答", "role", "owner")
            first = StoryMaterial("mat_001", "project_001", "session_001", "question_001", 4.0, "高分项目回答", "role", "owner")
            conflict = StoryMaterial("mat_002", "project_001", "session_002", "question_003", 4.2, "另一段项目回答", "role", "support")

            # When
            skipped = library.collect_material(low_score)
            collected = library.collect_material(first)
            library.collect_material(conflict)

            # Then
            self.assertIsNone(skipped)
            self.assertEqual(first, collected)
            self.assertFalse(library.can_generate_story_card("project_001"))
            with self.assertRaises(StoryLibraryConflictError):
                library.upsert_story_card("project_001", "订单服务拆分", "故事草稿", ("mat_001",), ("role=owner",))
            library.resolve_conflicts("project_001")
            self.assertTrue(library.can_generate_story_card("project_001"))

    def test_story_card_deduplicates_by_project_and_theme_merges_more_complete_content_with_changelog(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            library = StoryLibrary(Path(tmpdir))

            # When
            first = library.upsert_story_card("project_001", "系统拆分", "短故事", ("mat_001",), ("role=owner",))
            merged = library.upsert_story_card(
                "project_001",
                "系统拆分",
                "更完整的系统拆分故事，包含背景、行动和结果。",
                ("mat_001", "mat_002"),
                ("role=owner",),
            )

            # Then
            self.assertEqual(first.card_id, merged.card_id)
            self.assertTrue(merged.unreviewed)
            self.assertEqual(("mat_001", "mat_002"), merged.source_material_ids)
            self.assertGreater(len(merged.change_log), len(first.change_log))
            self.assertEqual(1, len(library.snapshot()["story_cards"]))

    def test_story_library_menu_and_card_edit_preserve_history_sources_and_changelog(self) -> None:
        # Given
        with tempfile.TemporaryDirectory() as tmpdir:
            library = StoryLibrary(Path(tmpdir))
            card = library.upsert_story_card("project_001", "系统拆分", "初版故事", ("mat_001",), ("role=owner",))

            # When / Then
            self.assertEqual(
                (
                    "查看项目档案",
                    "查看故事卡片列表",
                    "编辑项目档案",
                    "编辑故事卡片",
                    "查看变更日志",
                ),
                story_library_menu_entries(),
            )
            with self.assertRaises(StoryLibraryConflictError):
                library.edit_story_card(card.card_id, "冲突版本", unresolved_conflict=True)
            edited = library.edit_story_card(card.card_id, "用户确认后的故事版本", unresolved_conflict=False)

            self.assertEqual(("mat_001",), edited.source_material_ids)
            self.assertEqual("用户确认后的故事版本", edited.content)
            self.assertGreater(len(library.snapshot()["change_log"]), 1)


if __name__ == "__main__":
    unittest.main()
