"""Tests for script loading."""

import json

import pytest

from promo_video_kit.loader import load_script
from promo_video_kit.models import ScriptError

VALID = {"scenes": [{"title": "Hello", "duration": 3}]}


def test_load_json(tmp_path):
    path = tmp_path / "script.json"
    path.write_text(json.dumps(VALID), encoding="utf-8")
    script = load_script(path)
    assert script.scenes[0].title == "Hello"


def test_load_yaml(tmp_path):
    path = tmp_path / "script.yaml"
    path.write_text("scenes:\n  - title: Hello\n    duration: 3\n", encoding="utf-8")
    script = load_script(path)
    assert script.total_duration == 3.0


def test_load_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_script(tmp_path / "nope.json")


def test_load_invalid_json(tmp_path):
    path = tmp_path / "script.json"
    path.write_text("{not json", encoding="utf-8")
    with pytest.raises(ScriptError, match="invalid JSON"):
        load_script(path)


def test_load_unsupported_extension(tmp_path):
    path = tmp_path / "script.txt"
    path.write_text("{}", encoding="utf-8")
    with pytest.raises(ScriptError, match="unsupported"):
        load_script(path)
