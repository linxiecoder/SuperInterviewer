from __future__ import annotations

from types import NoneType
from typing import Final, TypeAlias
from uuid import uuid4

from superinterviewer.runtime.state_guard import StateDecision


JsonScalar: TypeAlias = NoneType | bool | int | float | str
JsonValue: TypeAlias = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]
AgentDraft: TypeAlias = JsonObject

FEEDBACK_DIMENSIONS: Final = (
    ("技术深度", 0.3),
    ("架构设计", 0.25),
    ("复杂问题解决", 0.2),
    ("工程化交付", 0.15),
    ("业务判断与影响力", 0.1),
)
TRAINING_DISCLAIMER: Final = "本评分用于训练改进，不代表真实招聘评价"
ALLOWED_NEXT_ACTIONS: Final = frozenset(("follow_up", "repeat_answer", "select_coverage", "end_session"))
DEFAULT_CONFLICT_OPTION_IDS: Final = (
    "use_resume_fact",
    "use_current_answer",
    "keep_both_with_context",
    "defer_update",
)


def feedback_payload(content: JsonObject, draft_id: str, review_id: str, answer_id: str) -> JsonObject:
    score = feedback_score(content)
    return {
        "feedback_id": _string(content, "feedback_id", f"feedback_{uuid4().hex}"),
        "answer_id": _string(content, "answer_id", answer_id),
        "score": score,
        "evidence": _score_evidence(score),
        "loss_points": _score_losses(score),
        "next_actions": _feedback_next_actions(content, score),
        "reference_answer": _reference_answer(content),
        "coverage_updates": _coverage_updates(content, score),
        "draft_id": draft_id,
        "review_id": review_id,
    }


def feedback_summary(draft: AgentDraft | None, refs: list[JsonValue]) -> JsonObject:
    has_feedback = draft is not None and _string(draft, "output_type", "") == "feedback"
    if not has_feedback or draft is None:
        return {
            "has_feedback": False,
            "score": None,
            "reference_answer_available": False,
            "reference_answer": None,
            "source_refs": [],
        }
    content = _obj(draft, "content")
    reference_answer = _reference_answer(content)
    return {
        "has_feedback": True,
        "score": feedback_score(content),
        "reference_answer_available": reference_answer is not None,
        "reference_answer": reference_answer,
        "source_refs": refs,
    }


def feedback_score(content: JsonObject) -> JsonObject:
    dimensions = _dimensions(content)
    weighted_total = _round_score(_number(content, "overall_score", _weighted_total(dimensions)))
    return {
        "weighted_total": weighted_total,
        "dimensions": dimensions,
        "training_disclaimer": _string(content, "disclaimer", TRAINING_DISCLAIMER),
    }


def next_actions(decision: StateDecision, draft: AgentDraft | None, state_data: JsonObject) -> list[JsonObject]:
    if decision is StateDecision.BLOCKED or decision is StateDecision.READ_ONLY:
        return [{"action": "end_session", "reason": "runtime_not_allowed"}]
    if draft is not None and _string(draft, "output_type", "") == "feedback":
        return _feedback_next_actions(_obj(draft, "content"), feedback_score(_obj(draft, "content")))
    stored = _items(state_data, "next_actions")
    if stored:
        return _normalize_next_actions(stored, fallback_reason="基于上一轮点评建议继续。")
    return [{"action": "follow_up", "reason": "runtime_allowed"}]


def coverage_analysis(state_data: JsonObject) -> JsonObject:
    items = [_coverage_item(item) for item in _items(state_data, "coverage") if isinstance(item, dict)]
    return {"status": _coverage_status(items), "items": items}


def conflict_resolution(state_data: JsonObject) -> JsonObject | None:
    raw = state_data.get("conflict_resolution")
    if isinstance(raw, dict):
        return _conflict_view(raw)
    if state_data.get("blocking_issue") == "fact_conflict":
        return _conflict_view({"conflict_id": "fact_conflict", "evidence": [], "options": []})
    return None


def conflict_detected_payload(content: JsonObject, draft_id: str, review_id: str) -> JsonObject:
    first_conflict = _first_object(_items(content, "conflicts"))
    return {
        "conflict_id": _string(first_conflict, "conflict_id", _string(content, "conflict_id", f"conflict_{uuid4().hex}")),
        "evidence": _conflict_evidence(content, first_conflict),
        "options": _conflict_options(first_conflict),
        "impact_summary": _string(first_conflict, "impact_summary", _string(content, "impact_summary", "runtime_conflict_detected")),
        "draft_id": draft_id,
        "review_id": review_id,
    }


def _dimensions(content: JsonObject) -> list[JsonObject]:
    source_dimensions = _dimension_objects(_items(content, "dimensions"))
    fallback_score = _score_from_content(content)
    refs = _items(content, "source_refs")
    dimensions: list[JsonObject] = []
    for name, weight in FEEDBACK_DIMENSIONS:
        source = source_dimensions.get(name, {})
        score = _round_score(_number(source, "score", fallback_score))
        dimensions.append(
            {
                "name": name,
                "weight": weight,
                "score": score,
                "rationale": _string(source, "rationale", "回答中缺失该维度的可审计证据。"),
                "gains": _string_items(source, "strengths", _string_items(source, "gains", ["未体现"])),
                "losses": _string_items(source, "loss_points", _string_items(source, "losses", ["回答中缺失"])),
                "improvements": _improvements(source),
                "evidence": _evidence(source, refs),
            }
        )
    return dimensions


def _dimension_objects(items: list[JsonValue]) -> dict[str, JsonObject]:
    output: dict[str, JsonObject] = {}
    for item in items:
        if isinstance(item, dict):
            name = _string(item, "name", "")
            if name:
                output[name] = item
    return output


def _score_from_content(content: JsonObject) -> float:
    score = content.get("score")
    if isinstance(score, dict):
        return _normalize_score(_number(score, "value", 3.0))
    if isinstance(score, int | float) and not isinstance(score, bool):
        return _normalize_score(float(score))
    return 3.0


def _normalize_score(value: float) -> float:
    if value <= 1:
        value *= 5
    if value > 5:
        value /= 20
    return _round_score(value)


def _round_score(value: float) -> float:
    return round(min(5.0, max(1.0, value)), 1)


def _weighted_total(dimensions: list[JsonObject]) -> float:
    total = 0.0
    for item in dimensions:
        total += _number(item, "score", 3.0) * _number(item, "weight", 0.0)
    return total


def _improvements(source: JsonObject) -> list[str]:
    improvement = _string(source, "improvement", "")
    if improvement:
        return [improvement]
    return _string_items(source, "improvements", ["补充当前问题相关的结构、证据和落地细节。"])


def _evidence(source: JsonObject, refs: list[JsonValue]) -> list[str]:
    rationale = _string(source, "rationale", "")
    if "回答中缺失" in rationale:
        return ["回答中缺失"]
    summaries = [_string(ref, "summary", "") for ref in refs if isinstance(ref, dict)]
    evidence = [summary for summary in summaries if summary]
    return evidence or ["回答中缺失"]


def _reference_answer(content: JsonObject) -> JsonObject | None:
    value = content.get("reference_answer")
    if not isinstance(value, dict):
        return None
    full = _string(value, "full", "")
    compact = _string(value, "compact", "")
    if not full:
        return None
    return {"full": full, "compact": compact}


def _score_evidence(score: JsonObject) -> list[JsonValue]:
    evidence: list[JsonValue] = []
    for item in _items(score, "dimensions"):
        if isinstance(item, dict):
            evidence.extend(_items(item, "evidence"))
    return evidence or ["回答中缺失"]


def _score_losses(score: JsonObject) -> list[JsonValue]:
    losses: list[JsonValue] = []
    for item in _items(score, "dimensions"):
        if isinstance(item, dict):
            losses.extend(_items(item, "losses"))
    return losses or ["回答中缺失"]


def _feedback_next_actions(content: JsonObject, score: JsonObject) -> list[JsonObject]:
    total = _number(score, "weighted_total", 3.0)
    if total < 3.0:
        return [{"action": "repeat_answer", "reason": "薄弱回答优先重复回答，补齐证据和工程落地细节。"}]
    explicit = _items(content, "next_actions") or _items(content, "actions")
    if explicit:
        return _normalize_next_actions(explicit, fallback_reason="基于当前点评继续练习。")
    return [{"action": "follow_up", "reason": "当前回答可继续追问更深技术细节。"}]


def _normalize_next_actions(items: list[JsonValue], *, fallback_reason: str) -> list[JsonObject]:
    actions: list[JsonObject] = []
    for item in items:
        if isinstance(item, str) and item in ALLOWED_NEXT_ACTIONS:
            actions.append({"action": item, "reason": fallback_reason})
        elif isinstance(item, dict):
            action = _string(item, "action", "")
            if action in ALLOWED_NEXT_ACTIONS:
                actions.append({"action": action, "reason": _string(item, "reason", fallback_reason)})
    return actions or [{"action": "follow_up", "reason": fallback_reason}]


def _coverage_updates(content: JsonObject, score: JsonObject) -> list[JsonObject]:
    coverage_id = _string(content, "coverage_id", "")
    if not coverage_id:
        return []
    status = "weak" if _number(score, "weighted_total", 3.0) < 3.0 else "covered"
    refs = _items(content, "source_refs")
    return [{"coverage_id": coverage_id, "status": status, "evidence_refs": refs}]


def _coverage_item(item: JsonObject) -> JsonObject:
    status = _string(item, "status", "new")
    refs = _items(item, "evidence_refs")
    return {
        "coverage_id": _string(item, "coverage_id", "coverage_pending"),
        "name": _string(item, "name", "未命名考点"),
        "weight": _number(item, "weight", 0.0),
        "status": status,
        "status_label": _coverage_label(status),
        "mastery": _coverage_mastery(status),
        "evidence_summary": _evidence_summary(refs),
        "next_suggestion": _coverage_suggestion(status),
        "trace_refs": refs,
    }


def _coverage_status(items: list[JsonObject]) -> str:
    statuses = {_string(item, "status", "new") for item in items}
    if "weak" in statuses or not items:
        return "需加强"
    if statuses == {"covered"}:
        return "可结束"
    return "已覆盖"


def _coverage_label(status: str) -> str:
    labels = {"new": "未开始", "in_progress": "进行中", "covered": "已覆盖", "weak": "需加强"}
    return labels.get(status, "未开始")


def _coverage_mastery(status: str) -> float:
    values = {"new": 0.0, "in_progress": 0.5, "covered": 0.85, "weak": 0.35}
    return values.get(status, 0.0)


def _coverage_suggestion(status: str) -> str:
    suggestions = {
        "new": "选择该考点继续模拟。",
        "in_progress": "继续追问并补充回答证据。",
        "covered": "该考点已覆盖，可视整体情况结束。",
        "weak": "建议重复回答或进行针对性追问。",
    }
    return suggestions.get(status, "选择该考点继续模拟。")


def _evidence_summary(refs: list[JsonValue]) -> str:
    summaries = [_string(ref, "summary", "") for ref in refs if isinstance(ref, dict)]
    joined = "；".join(summary for summary in summaries if summary)
    return joined or "回答中缺失"


def _conflict_view(raw: JsonObject) -> JsonObject:
    return {
        "conflict_id": _string(raw, "conflict_id", "fact_conflict"),
        "evidence": _items(raw, "evidence"),
        "options": _default_conflict_options(),
        "impact_summary": _string(raw, "impact_summary", "存在事实冲突，需要先确认事实口径。"),
    }


def _conflict_evidence(content: JsonObject, conflict: JsonObject) -> list[JsonValue]:
    evidence = _items(conflict, "evidence")
    if evidence:
        return evidence
    collected: list[JsonValue] = []
    for item in _items(content, "conflict_items"):
        if isinstance(item, dict):
            collected.extend(_items(item, "evidence_refs"))
    return collected


def _conflict_options(conflict: JsonObject) -> list[JsonValue]:
    option_ids = {
        _string(option, "option_id", "")
        for option in _items(conflict, "options")
        if isinstance(option, dict)
    }
    if option_ids >= set(DEFAULT_CONFLICT_OPTION_IDS):
        return _items(conflict, "options")
    return _default_conflict_options()


def _default_conflict_options() -> list[JsonValue]:
    return [
        {
            "option_id": "use_resume_fact",
            "label": "以简历为准",
            "impact": "保留简历事实，当前回答作为需修正证据。",
            "pros": "与原始资料一致，报告风险低。",
            "cons": "可能忽略本次回答中的最新事实。",
            "recommended": True,
            "recommendation_reason": "默认以用户预先提供的简历资料作为稳定事实源。",
        },
        {
            "option_id": "use_current_answer",
            "label": "以本次回答为准",
            "impact": "用本次回答修正会话事实。",
            "pros": "能吸收用户最新澄清。",
            "cons": "需要后续更新简历或故事库证据。",
            "recommended": False,
            "recommendation_reason": "仅当用户确认本次回答更新事实时选择。",
        },
        {
            "option_id": "keep_both_with_context",
            "label": "保留两者并标注场景差异",
            "impact": "同时保留两种说法，并记录适用场景。",
            "pros": "适合不同项目、时间段或口径并存。",
            "cons": "后续回答需要显式区分上下文。",
            "recommended": False,
            "recommendation_reason": "当两条事实都成立但上下文不同，可避免误删信息。",
        },
        {
            "option_id": "defer_update",
            "label": "暂不更新",
            "impact": "保持阻塞，等待用户补充证据。",
            "pros": "避免过早改写事实。",
            "cons": "继续模拟和报告生成仍会受阻。",
            "recommended": False,
            "recommendation_reason": "证据不足时先不更新，防止引入错误事实。",
        },
    ]


def _string(data: JsonObject, field: str, fallback: str) -> str:
    value = data.get(field)
    if isinstance(value, str) and value:
        return value
    return fallback


def _number(data: JsonObject, field: str, fallback: float) -> float:
    value = data.get(field)
    if isinstance(value, int | float) and not isinstance(value, bool):
        return float(value)
    return fallback


def _obj(data: JsonObject, field: str) -> JsonObject:
    value = data.get(field)
    if isinstance(value, dict):
        return value
    return {}


def _items(data: JsonObject, field: str) -> list[JsonValue]:
    value = data.get(field)
    if isinstance(value, list):
        return value
    return []


def _string_items(data: JsonObject, field: str, fallback: list[str]) -> list[str]:
    values = [item for item in _items(data, field) if isinstance(item, str) and item]
    return values or fallback


def _first_object(items: list[JsonValue]) -> JsonObject:
    for item in items:
        if isinstance(item, dict):
            return item
    return {}
