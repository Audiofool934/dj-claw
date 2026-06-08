from djclaw.planner import build_generation_brief
from djclaw.storage import read_json


def test_generation_brief_uses_memory_without_private_data():
    memory = read_json("examples/synthetic-memory.json")
    brief = build_generation_brief(memory, goal="late-night walk", scene="late-night walk")

    assert brief["mode"] == "brief"
    assert "spacious guitar" in brief["style_tags"]
    assert "muddy mix" in brief["negative_tags"]
    assert "direct artist imitation" in brief["negative_tags"]
    assert "private user data" in brief["risk_notes"]
