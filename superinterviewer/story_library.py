from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Final, TypeAlias
from uuid import uuid4

from superinterviewer.local_documents import LocalDocument

JsonValue: TypeAlias = None | bool | int | float | str | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]

LIBRARY_PATH: Final = Path("story_library") / "library.json"
MENU_ENTRIES: Final = (
    "查看项目档案",
    "查看故事卡片列表",
    "编辑项目档案",
    "编辑故事卡片",
    "查看变更日志",
)


@dataclass(frozen=True, slots=True)
class ProjectProfile:
    profile_id: str
    title: str = ""
    facts: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class StoryMaterial:
    candidate_id: str
    project_id: str
    source_session_id: str
    question_id: str
    score: float
    text: str
    fact_key: str = ""
    fact_value: str = ""


@dataclass(frozen=True, slots=True)
class ChangeLogEntry:
    change_id: str
    action: str
    summary: str
    created_at: str


@dataclass(frozen=True, slots=True)
class StoryCard:
    card_id: str
    project_id: str
    theme: str
    content: str
    unreviewed: bool
    source_material_ids: tuple[str, ...]
    facts: tuple[str, ...]
    change_log: tuple[ChangeLogEntry, ...]


@dataclass(frozen=True, slots=True)
class StoryLibraryConflictError(Exception):
    reason: str


def story_library_menu_entries() -> tuple[str, ...]:
    return MENU_ENTRIES


def create_project_profile_from_resume(document: LocalDocument) -> ProjectProfile:
    lines = document.path.read_text(encoding="utf-8").splitlines()
    facts = tuple(line.strip() for line in lines[document.frontmatter_end_line :] if _profile_fact_line(line))
    return ProjectProfile(document.source_id, document.title, facts)


class StoryLibrary:
    def __init__(self, workspace_root: str | Path) -> None:
        self._path = Path(workspace_root) / LIBRARY_PATH

    def save_project_profile(self, profile: ProjectProfile) -> ProjectProfile:
        data = self._read()
        if _profile_conflicts(profile, _objects(data, "story_cards")):
            raise StoryLibraryConflictError("项目档案与故事卡片事实冲突，已进入冲突处理模式")
        _upsert(_objects(data, "project_profiles"), "profile_id", _profile_to_json(profile), data, "project_profiles")
        self._append_change(data, "project_profile_saved", profile.profile_id)
        self._write(data)
        return profile

    def collect_material(self, material: StoryMaterial) -> StoryMaterial | None:
        if material.score < 3.5 or material.project_id.strip() == "" or material.text.strip() == "":
            return None
        data = self._read()
        materials = _objects(data, "material_pool")
        conflict = _material_conflict(material, materials)
        if conflict is not None:
            conflicts = _objects(data, "conflicts")
            conflicts.append(conflict)
            data["conflicts"] = conflicts
        _upsert(materials, "candidate_id", _material_to_json(material), data, "material_pool")
        self._append_change(data, "story_material_collected", material.candidate_id)
        self._write(data)
        return material

    def can_generate_story_card(self, project_id: str) -> bool:
        return not any(_string(item, "project_id") == project_id for item in _objects(self._read(), "conflicts"))

    def resolve_conflicts(self, project_id: str) -> None:
        data = self._read()
        data["conflicts"] = [item for item in _objects(data, "conflicts") if _string(item, "project_id") != project_id]
        self._append_change(data, "conflict_resolved", project_id)
        self._write(data)

    def upsert_story_card(
        self,
        project_id: str,
        theme: str,
        content: str,
        material_ids: tuple[str, ...],
        facts: tuple[str, ...],
    ) -> StoryCard:
        if not self.can_generate_story_card(project_id):
            raise StoryLibraryConflictError("事实冲突未解决，不能生成故事卡片")
        data = self._read()
        cards = _objects(data, "story_cards")
        existing = _find_card(cards, project_id, theme)
        if existing is None:
            card = _new_card(project_id, theme, content, material_ids, facts)
        elif len(content) > len(_string(existing, "content")):
            card = _merged_card(existing, content, material_ids, facts)
        else:
            return _card_from_json(existing)
        _upsert(cards, "card_id", _card_to_json(card), data, "story_cards")
        self._append_change(data, "story_card_upserted", card.card_id)
        self._write(data)
        return card

    def edit_story_card(self, card_id: str, content: str, *, unresolved_conflict: bool) -> StoryCard:
        if unresolved_conflict:
            raise StoryLibraryConflictError("故事卡片编辑存在未解决事实冲突，不能保存")
        data = self._read()
        cards = _objects(data, "story_cards")
        card_data = next((item for item in cards if _string(item, "card_id") == card_id), None)
        if card_data is None:
            raise StoryLibraryConflictError("故事卡片不存在")
        card = _card_from_json({**card_data, "content": content})
        entry = _change("story_card_edited", card.card_id)
        updated = _card_to_json(card)
        card_log = _objects(updated, "change_log")
        card_log.append(entry)
        updated["change_log"] = card_log
        _upsert(cards, "card_id", updated, data, "story_cards")
        change_log = _objects(data, "change_log")
        change_log.append(entry)
        data["change_log"] = change_log
        self._write(data)
        return _card_from_json(updated)

    def snapshot(self) -> JsonObject:
        return self._read()

    def _append_change(self, data: JsonObject, action: str, summary: str) -> None:
        change_log = _objects(data, "change_log")
        change_log.append(_change(action, summary))
        data["change_log"] = change_log

    def _read(self) -> JsonObject:
        if not self._path.exists():
            return _empty()
        loaded = json.loads(self._path.read_text(encoding="utf-8"))
        return loaded if isinstance(loaded, dict) else _empty()

    def _write(self, data: JsonObject) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _empty() -> JsonObject:
    return {"project_profiles": [], "material_pool": [], "story_cards": [], "conflicts": [], "change_log": []}


def _profile_fact_line(line: str) -> bool:
    stripped = line.strip()
    return stripped != "" and not stripped.startswith("#") and stripped != "---"


def _profile_to_json(profile: ProjectProfile) -> JsonObject:
    return {"profile_id": profile.profile_id, "title": profile.title, "facts": list(profile.facts)}


def _material_to_json(material: StoryMaterial) -> JsonObject:
    return {
        "candidate_id": material.candidate_id,
        "project_id": material.project_id,
        "source_session_id": material.source_session_id,
        "question_id": material.question_id,
        "score": material.score,
        "text": material.text,
        "fact_key": material.fact_key,
        "fact_value": material.fact_value,
    }


def _new_card(project_id: str, theme: str, content: str, material_ids: tuple[str, ...], facts: tuple[str, ...]) -> StoryCard:
    entry = _entry_from_json(_change("story_card_created", theme))
    return StoryCard(f"story_card_{uuid4().hex}", project_id, theme, content, True, material_ids, facts, (entry,))


def _merged_card(existing: JsonObject, content: str, material_ids: tuple[str, ...], facts: tuple[str, ...]) -> StoryCard:
    current = _card_from_json(existing)
    entry = _entry_from_json(_change("story_card_merged", current.card_id))
    return StoryCard(
        current.card_id,
        current.project_id,
        current.theme,
        content,
        True,
        tuple(dict.fromkeys(current.source_material_ids + material_ids)),
        tuple(dict.fromkeys(current.facts + facts)),
        current.change_log + (entry,),
    )


def _card_to_json(card: StoryCard) -> JsonObject:
    return {
        "card_id": card.card_id,
        "project_id": card.project_id,
        "theme": card.theme,
        "content": card.content,
        "unreviewed": card.unreviewed,
        "source_material_ids": list(card.source_material_ids),
        "facts": list(card.facts),
        "change_log": [_entry_to_json(entry) for entry in card.change_log],
    }


def _card_from_json(data: JsonObject) -> StoryCard:
    return StoryCard(
        _string(data, "card_id"),
        _string(data, "project_id"),
        _string(data, "theme"),
        _string(data, "content"),
        _bool(data, "unreviewed"),
        tuple(_strings(data, "source_material_ids")),
        tuple(_strings(data, "facts")),
        tuple(_entry_from_json(item) for item in _objects(data, "change_log")),
    )


def _profile_conflicts(profile: ProjectProfile, cards: list[JsonObject]) -> bool:
    profile_facts = _fact_pairs(profile.facts)
    for card in cards:
        if _string(card, "project_id") == profile.profile_id and _has_conflict(profile_facts, _fact_pairs(_strings(card, "facts"))):
            return True
    return False


def _material_conflict(material: StoryMaterial, materials: list[JsonObject]) -> JsonObject | None:
    for item in materials:
        same_project = _string(item, "project_id") == material.project_id
        same_key = _string(item, "fact_key") == material.fact_key and material.fact_key != ""
        if same_project and same_key and _string(item, "fact_value") != material.fact_value:
            return {"project_id": material.project_id, "fact_key": material.fact_key, "candidate_ids": [_string(item, "candidate_id"), material.candidate_id]}
    return None


def _has_conflict(left: dict[str, str], right: dict[str, str]) -> bool:
    return any(key in right and right[key] != value for key, value in left.items())


def _fact_pairs(facts: tuple[str, ...]) -> dict[str, str]:
    pairs: dict[str, str] = {}
    for fact in facts:
        if "=" in fact:
            key, value = fact.split("=", 1)
            if key.strip():
                pairs[key.strip()] = value.strip()
    return pairs


def _find_card(cards: list[JsonObject], project_id: str, theme: str) -> JsonObject | None:
    return next((item for item in cards if _string(item, "project_id") == project_id and _string(item, "theme") == theme), None)


def _upsert(items: list[JsonObject], key: str, item: JsonObject, data: JsonObject, field: str) -> None:
    item_key = _string(item, key)
    data[field] = [existing for existing in items if _string(existing, key) != item_key] + [item]


def _objects(data: JsonObject, field: str) -> list[JsonObject]:
    value = data.get(field)
    return [item for item in value if isinstance(item, dict)] if isinstance(value, list) else []


def _strings(data: JsonObject, field: str) -> tuple[str, ...]:
    value = data.get(field)
    return tuple(item for item in value if isinstance(item, str)) if isinstance(value, list) else ()


def _string(data: JsonObject, field: str) -> str:
    value = data.get(field)
    return value if isinstance(value, str) else ""


def _bool(data: JsonObject, field: str) -> bool:
    return data.get(field) is True


def _change(action: str, summary: str) -> JsonObject:
    return {"change_id": f"change_{uuid4().hex}", "action": action, "summary": summary, "created_at": datetime.now(UTC).isoformat()}


def _entry_to_json(entry: ChangeLogEntry) -> JsonObject:
    return {"change_id": entry.change_id, "action": entry.action, "summary": entry.summary, "created_at": entry.created_at}


def _entry_from_json(data: JsonObject) -> ChangeLogEntry:
    return ChangeLogEntry(_string(data, "change_id"), _string(data, "action"), _string(data, "summary"), _string(data, "created_at"))
