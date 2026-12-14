"""Tests for storyboard models and validation."""

import pytest

from promo_video_kit.models import Scene, Script, ScriptError, normalize_color


def test_normalize_color_accepts_with_and_without_hash():
    assert normalize_color("#1A2B3C") == "#1a2b3c"
    assert normalize_color("ffffff") == "#ffffff"


@pytest.mark.parametrize("bad", ["red", "#12345", "#1234567", "", 123, None])
def test_normalize_color_rejects_invalid(bad):
    with pytest.raises(ScriptError):
        normalize_color(bad)


def test_scene_defaults_and_normalization():
    scene = Scene(title="Hello", background="000000")
    assert scene.duration == 4.0
    assert scene.background == "#000000"
    assert scene.subtitle == ""


@pytest.mark.parametrize("duration", [0, 0.1, 31, "4", True])
def test_scene_rejects_bad_duration(duration):
    with pytest.raises(ScriptError):
        Scene(title="Hello", duration=duration)


def test_scene_rejects_empty_title():
    with pytest.raises(ScriptError):
        Scene(title="  ")


def test_script_dimensions_and_total_duration():
    script = Script(
        scenes=(Scene(title="A", duration=3), Scene(title="B", duration=4.5)),
        format="portrait",
    )
    assert (script.width, script.height) == (1080, 1920)
    assert script.total_duration == 7.5


def test_script_rejects_unknown_format_and_bad_fps():
    with pytest.raises(ScriptError):
        Script(scenes=(Scene(title="A"),), format="wide")
    with pytest.raises(ScriptError):
        Script(scenes=(Scene(title="A"),), fps=8)


def test_script_from_dict_round_trip():
    script = Script.from_dict(
        {
            "format": "square",
            "scenes": [{"title": "One", "duration": 2}, {"title": "Two"}],
        }
    )
    assert script.format == "square"
    assert len(script.scenes) == 2


def test_script_from_dict_reports_scene_index():
    with pytest.raises(ScriptError, match="scene #2"):
        Script.from_dict({"scenes": [{"title": "Ok"}, {"subtitle": "no title"}]})


def test_script_from_dict_rejects_unknown_keys():
    with pytest.raises(ScriptError, match="unknown keys"):
        Script.from_dict({"scenes": [{"title": "A", "bogus": 1}]})
    with pytest.raises(ScriptError, match="unknown keys"):
        Script.from_dict({"scenes": [{"title": "A"}], "bogus": 1})


def test_script_requires_scenes():
    with pytest.raises(ScriptError):
        Script.from_dict({"scenes": []})
    with pytest.raises(ScriptError):
        Script(scenes=())
