from djclaw.distill import distill_taste_memory
from djclaw.storage import read_jsonl


def test_distill_extracts_positive_and_negative_preferences():
    events = read_jsonl("examples/synthetic-events.jsonl")
    memory = distill_taste_memory(events, profile_id="test", updated_at="2026-01-03T00:00:00Z")

    positive = {item["label"] for item in memory["stable_preferences"]}
    negative = {item["label"] for item in memory["negative_preferences"]}

    assert "spacious guitar" in positive
    assert "wide-screen drums" in positive
    assert "muddy mix" in negative
    assert memory["profile_id"] == "test"
    assert memory["provenance"]


def test_distill_keeps_scene_associations():
    events = read_jsonl("examples/synthetic-events.jsonl")
    memory = distill_taste_memory(events, profile_id="test", updated_at="2026-01-03T00:00:00Z")

    scenes = {item["scene"]: item for item in memory["scene_associations"]}
    assert "late-night walk" in scenes
    assert "spacious guitar" in scenes["late-night walk"]["preferences"]
    assert "muddy mix" in scenes["late-night walk"]["avoid"]
