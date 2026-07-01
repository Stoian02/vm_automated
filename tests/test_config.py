"""Tests for robust JSON loading (corrupt-file handling)."""

import glob
import json

from vmmanager.modules.config_manager import _load_json


def test_loads_valid_json(tmp_path):
    p = tmp_path / "data.json"
    p.write_text(json.dumps({"a": 1}))
    assert _load_json(str(p), {}) == {"a": 1}


def test_missing_file_returns_default(tmp_path):
    p = tmp_path / "missing.json"
    assert _load_json(str(p), []) == []


def test_corrupt_file_is_backed_up_not_discarded(tmp_path):
    p = tmp_path / "data.json"
    p.write_text("{ this is not valid json")

    result = _load_json(str(p), {})

    # Falls back to the default...
    assert result == {}
    # ...but the original content is preserved in a backup, not lost.
    backups = glob.glob(str(p) + ".corrupt-*")
    assert len(backups) == 1
    assert "not valid json" in open(backups[0]).read()
