"""Bridge taste memory into recommendation and generation briefs."""

from __future__ import annotations

from typing import Any

from .models import short_id, utc_now


def build_generation_brief(
    memory: dict[str, Any],
    *,
    goal: str,
    scene: str | None = None,
    title: str | None = None,
) -> dict[str, Any]:
    """Create a backend-neutral prompt package from taste memory."""

    positive = _labels(memory.get("current_trends")) + _labels(memory.get("stable_preferences"))
    negative = _labels(memory.get("negative_preferences"))
    scene_preferences = _scene_preferences(memory, scene)
    style_tags = _dedupe(scene_preferences + positive)[:10]
    negative_tags = _dedupe(negative + ["direct artist imitation", "copyrighted lyrics", "generic stock music"])[:10]
    references = _anchor_labels(memory)[:6]

    prompt_parts = [
        f"Create music for: {goal.strip()}." if goal.strip() else "Create a taste-aware music idea.",
    ]
    if scene:
        prompt_parts.append(f"Listening scene: {scene.strip()}.")
    if style_tags:
        prompt_parts.append("Taste direction: " + ", ".join(style_tags) + ".")
    if references:
        prompt_parts.append("Memory anchors: " + "; ".join(references) + ".")

    return {
        "id": short_id("prompt"),
        "title": title or _brief_title(goal, scene),
        "mode": "brief",
        "prompt": " ".join(prompt_parts),
        "style_tags": style_tags,
        "negative_tags": negative_tags,
        "concept": goal.strip(),
        "mood": scene or "",
        "references": references,
        "risk_notes": "Use taste memory as directional influence. Avoid direct artist imitation, copyrighted lyrics, and private user data.",
        "created_at": utc_now(),
    }


def _labels(items: object) -> list[str]:
    if not isinstance(items, list):
        return []
    labels = []
    for item in items:
        if isinstance(item, dict) and str(item.get("label", "")).strip():
            labels.append(str(item["label"]).strip())
    return labels


def _scene_preferences(memory: dict[str, Any], scene: str | None) -> list[str]:
    if not scene:
        return []
    target = scene.strip().lower()
    matches = []
    for item in memory.get("scene_associations") or []:
        if not isinstance(item, dict):
            continue
        item_scene = str(item.get("scene", "")).strip().lower()
        if item_scene and (item_scene == target or item_scene in target or target in item_scene):
            matches.extend(str(value).strip() for value in item.get("preferences", []) if str(value).strip())
    return matches


def _anchor_labels(memory: dict[str, Any]) -> list[str]:
    labels = []
    for anchor in memory.get("memory_anchors") or []:
        if isinstance(anchor, dict) and str(anchor.get("label", "")).strip():
            labels.append(str(anchor["label"]).strip())
    return labels


def _dedupe(values: list[str]) -> list[str]:
    seen = set()
    deduped = []
    for value in values:
        key = value.lower()
        if key in seen:
            continue
        seen.add(key)
        deduped.append(value)
    return deduped


def _brief_title(goal: str, scene: str | None) -> str:
    goal = goal.strip() or "Taste-aware music brief"
    if scene:
        return f"{goal[:48]} - {scene.strip()[:32]}"
    return goal[:80]
