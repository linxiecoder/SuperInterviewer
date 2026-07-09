from __future__ import annotations

import json
from dataclasses import dataclass
from json import JSONDecodeError
from pathlib import Path
from typing import Final


DEFAULT_PERSONA_ID: Final = "default"
_PREFERENCE_FILE: Final = "cli-preferences.json"


@dataclass(frozen=True, slots=True)
class Persona:
    persona_id: str
    label: str
    description: str


PERSONAS: Final = (
    Persona("default", "默认综合型", "综合考察技术深度、结构表达和业务判断。"),
    Persona("pressure", "强压迫式深挖", "连续追问关键细节和边界条件。"),
    Persona("gentle-high-standard", "温和但高标准", "语气温和，但保持严格追问和评分。"),
    Persona("listen-first", "先听完整回答再追问漏洞", "先收完整回答，再集中追问漏洞。"),
    Persona("structured-review", "结构化复盘型", "按背景、行动、结果和复盘拆解回答。"),
    Persona("business-impact", "业务影响力型", "聚焦指标、取舍和业务影响。"),
)


def render_persona_choices(default_id: str) -> str:
    lines = ["选择面试官人设", "输入编号选择；创建模拟时直接回车使用默认人设。"]
    for index, persona in enumerate(PERSONAS, start=1):
        suffix = "（默认）" if persona.persona_id == default_id else ""
        lines.append(f"{index}. {persona.label}{suffix} - {persona.description}")
    return "\n".join(lines)


def pick_persona(raw_text: str, default_id: str | None = None) -> str | None:
    stripped = raw_text.strip()
    if stripped == "" and default_id is not None:
        return default_id
    try:
        index = int(stripped)
    except ValueError:
        normalized = stripped.lower()
        return normalized if _persona_by_id(normalized) is not None else None
    if index < 1 or index > len(PERSONAS):
        return None
    return PERSONAS[index - 1].persona_id


def load_default_persona(workspace: Path) -> str:
    path = workspace / _PREFERENCE_FILE
    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return DEFAULT_PERSONA_ID
    except JSONDecodeError:
        return DEFAULT_PERSONA_ID
    if not isinstance(loaded, dict):
        return DEFAULT_PERSONA_ID
    persona_id = loaded.get("default_persona_id")
    return persona_id if isinstance(persona_id, str) and _persona_by_id(persona_id) is not None else DEFAULT_PERSONA_ID


def save_default_persona(workspace: Path, persona_id: str) -> None:
    persona = _persona_by_id(persona_id)
    if persona is None:
        return
    path = workspace / _PREFERENCE_FILE
    path.write_text(json.dumps({"default_persona_id": persona.persona_id}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def persona_description(persona_id: str | None) -> str:
    persona = _persona_by_id(persona_id or DEFAULT_PERSONA_ID)
    return "当前人设不可识别。" if persona is None else f"{persona.label}：{persona.description}"


def _persona_by_id(persona_id: str) -> Persona | None:
    for persona in PERSONAS:
        if persona.persona_id == persona_id:
            return persona
    return None
