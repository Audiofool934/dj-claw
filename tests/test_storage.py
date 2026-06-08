from djclaw.storage import append_jsonl, read_jsonl, write_json, read_json


def test_json_and_jsonl_roundtrip(tmp_path):
    json_path = tmp_path / "memory.json"
    jsonl_path = tmp_path / "events.jsonl"

    write_json(json_path, {"profile_id": "test"})
    append_jsonl(jsonl_path, {"id": "evt_1"})
    append_jsonl(jsonl_path, {"id": "evt_2"})

    assert read_json(json_path)["profile_id"] == "test"
    assert [item["id"] for item in read_jsonl(jsonl_path)] == ["evt_1", "evt_2"]
