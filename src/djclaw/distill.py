"""Deterministic taste-event distillation."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from .models import clamp, slug_facet, utc_now

POSITIVE_EVENT_TYPES = {"play", "repeat", "save", "rating", "playlist_add", "queue_add"}
NEGATIVE_EVENT_TYPES = {"skip", "remove", "playlist_remove", "queue_remove"}


def distill_taste_memory(
    events: list[dict[str, Any]],
    *,
    profile_id: str = "local",
    version: str = "0.1",
    updated_at: str | None = None,
) -> dict[str, Any]:
    """Build a portable taste memory object from normalized taste events.

    This first public distiller is intentionally simple and deterministic. It
    turns explicit facets into preference claims, keeps event ids as evidence,
    and avoids model inference so tests and privacy scans stay predictable.
    """

    updated_at = updated_at or utc_now()
    ordered_events = sorted(events, key=lambda event: str(event.get("timestamp", "")))
    facet_scores: dict[str, float] = defaultdict(float)
    facet_last_seen: dict[str, str] = {}
    facet_evidence: dict[str, list[str]] = defaultdict(list)
    scene_facets: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    anchors: list[dict[str, Any]] = []
    graph_nodes: dict[str, dict[str, Any]] = {}
    graph_edges: dict[tuple[str, str, str], dict[str, Any]] = {}

    for event in ordered_events:
        event_id = str(event.get("id", "unknown"))
        timestamp = str(event.get("timestamp", updated_at))
        subject = event.get("subject") or {}
        signal = event.get("signal") or {}
        context = event.get("context") or {}
        facets = [slug_facet(facet) for facet in signal.get("facets", []) if str(facet).strip()]
        weight = _event_weight(event)

        if not facets:
            facets = _facets_from_subject(subject)

        for facet in facets:
            facet_scores[facet] += weight
            facet_last_seen[facet] = timestamp
            if event_id not in facet_evidence[facet]:
                facet_evidence[facet].append(event_id)

            scene = _scene_key(context)
            if scene:
                scene_facets[scene][facet] += weight

            _add_graph_signal(graph_nodes, graph_edges, subject, facet, weight)

        if _is_anchor_event(event):
            note = str(signal.get("note") or subject.get("title") or event.get("event_type") or "").strip()
            if note:
                anchors.append(
                    {
                        "label": note[:80],
                        "description": note,
                        "related_subjects": _related_subjects(subject),
                        "confidence": clamp(float(signal.get("confidence", 0.7))),
                    }
                )

    stable_preferences = _preference_list(facet_scores, facet_last_seen, facet_evidence, positive=True)
    negative_preferences = _preference_list(facet_scores, facet_last_seen, facet_evidence, positive=False)
    current_trends = _current_trends(ordered_events, facet_scores, facet_last_seen, facet_evidence)
    scene_associations = _scene_associations(scene_facets)

    return {
        "profile_id": profile_id,
        "version": version,
        "updated_at": updated_at,
        "summary": (
            f"Distilled {len(events)} events into {len(stable_preferences)} positive "
            f"preferences and {len(negative_preferences)} negative preferences."
        ),
        "stable_preferences": stable_preferences,
        "negative_preferences": negative_preferences,
        "scene_associations": scene_associations,
        "memory_anchors": anchors[:8],
        "current_trends": current_trends,
        "taste_graph": {
            "nodes": list(graph_nodes.values())[:80],
            "edges": list(graph_edges.values())[:120],
        },
        "provenance": _provenance(stable_preferences + negative_preferences),
    }


def _event_weight(event: dict[str, Any]) -> float:
    event_type = str(event.get("event_type", ""))
    signal = event.get("signal") or {}
    confidence = clamp(float(signal.get("confidence", 0.5)))
    valence = str(signal.get("valence", "unknown"))
    strength = signal.get("strength")

    if isinstance(strength, int | float):
        base = float(strength)
    elif valence == "positive" or event_type in POSITIVE_EVENT_TYPES:
        base = 0.65
    elif valence == "negative" or event_type in NEGATIVE_EVENT_TYPES:
        base = -0.65
    elif valence == "mixed":
        base = 0.2
    else:
        base = 0.0

    if event_type == "repeat":
        base += 0.2
    if event_type == "skip":
        base -= 0.2
    return base * confidence


def _facets_from_subject(subject: dict[str, Any]) -> list[str]:
    facets = []
    for key in ("title", "album"):
        value = subject.get(key)
        if isinstance(value, str) and value.strip():
            facets.append(slug_facet(value))
    for artist in subject.get("artists") or []:
        if str(artist).strip():
            facets.append(slug_facet(str(artist)))
    return facets[:4]


def _scene_key(context: dict[str, Any]) -> str | None:
    for key in ("scene", "activity", "mood"):
        value = context.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def _preference_list(
    scores: dict[str, float],
    last_seen: dict[str, str],
    evidence: dict[str, list[str]],
    *,
    positive: bool,
) -> list[dict[str, Any]]:
    items = []
    for label, score in scores.items():
        if positive and score <= 0.2:
            continue
        if not positive and score >= -0.2:
            continue
        confidence = clamp(abs(score))
        items.append(
            {
                "label": label,
                "description": _description(label, score),
                "facets": [label],
                "confidence": round(confidence, 3),
                "last_seen": last_seen.get(label),
                "evidence_event_ids": evidence.get(label, [])[:12],
            }
        )
    return sorted(items, key=lambda item: (-item["confidence"], item["label"]))[:20]


def _current_trends(
    ordered_events: list[dict[str, Any]],
    scores: dict[str, float],
    last_seen: dict[str, str],
    evidence: dict[str, list[str]],
) -> list[dict[str, Any]]:
    recent_ids = {str(event.get("id")) for event in ordered_events[-12:]}
    recent_labels = [
        label
        for label, ids in evidence.items()
        if any(event_id in recent_ids for event_id in ids) and scores.get(label, 0) > 0
    ]
    return [
        {
            "label": label,
            "description": f"Recent positive signal around {label}.",
            "facets": [label],
            "confidence": round(clamp(abs(scores[label])), 3),
            "last_seen": last_seen.get(label),
            "evidence_event_ids": evidence[label][:8],
        }
        for label in sorted(recent_labels, key=lambda item: (-scores[item], item))[:8]
    ]


def _scene_associations(scene_facets: dict[str, dict[str, float]]) -> list[dict[str, Any]]:
    scenes = []
    for scene, scores in scene_facets.items():
        positive = [label for label, score in sorted(scores.items(), key=lambda item: -item[1]) if score > 0.1]
        avoid = [label for label, score in sorted(scores.items(), key=lambda item: item[1]) if score < -0.1]
        if not positive and not avoid:
            continue
        confidence = clamp(sum(abs(score) for score in scores.values()) / max(len(scores), 1))
        scenes.append(
            {
                "scene": scene,
                "preferences": positive[:8],
                "avoid": avoid[:8],
                "confidence": round(confidence, 3),
            }
        )
    return sorted(scenes, key=lambda item: item["scene"])


def _is_anchor_event(event: dict[str, Any]) -> bool:
    return str(event.get("event_type")) in {"conversation_feedback", "scene_note", "generation_feedback"}


def _related_subjects(subject: dict[str, Any]) -> list[str]:
    related = []
    for value in [subject.get("title"), subject.get("album"), *(subject.get("artists") or [])]:
        if isinstance(value, str) and value.strip():
            related.append(value.strip())
    return related[:6]


def _description(label: str, score: float) -> str:
    if score >= 0:
        return f"Positive taste signal for {label}."
    return f"Negative taste signal for {label}."


def _add_graph_signal(
    nodes: dict[str, dict[str, Any]],
    edges: dict[tuple[str, str, str], dict[str, Any]],
    subject: dict[str, Any],
    facet: str,
    weight: float,
) -> None:
    facet_id = f"facet:{facet}"
    nodes[facet_id] = {"id": facet_id, "kind": "facet", "label": facet, "weight": round(abs(weight), 3)}
    subject_label = subject.get("title") or ", ".join(subject.get("artists") or []) or None
    if not subject_label:
        return
    subject_id = f"subject:{slug_facet(str(subject_label))}"
    nodes[subject_id] = {
        "id": subject_id,
        "kind": str(subject.get("kind", "unknown")),
        "label": str(subject_label),
        "weight": round(abs(weight), 3),
    }
    edge_key = (subject_id, facet_id, "signals")
    existing = edges.get(edge_key)
    if existing:
        existing["weight"] = round(float(existing.get("weight", 0)) + abs(weight), 3)
    else:
        edges[edge_key] = {"from": subject_id, "to": facet_id, "relation": "signals", "weight": round(abs(weight), 3)}


def _provenance(preferences: list[dict[str, Any]]) -> list[dict[str, Any]]:
    records = []
    for preference in preferences:
        for event_id in preference.get("evidence_event_ids", [])[:3]:
            records.append(
                {
                    "event_id": event_id,
                    "claim": preference["label"],
                    "confidence": preference["confidence"],
                }
            )
    return records[:40]
