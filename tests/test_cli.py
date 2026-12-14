"""Tests for the CLI surface."""

import json

import pytest

from promo_video_kit.cli import build_parser, main


def write_script(tmp_path):
    path = tmp_path / "script.json"
    path.write_text(
        json.dumps({"scenes": [{"title": "Hi", "duration": 3}]}), encoding="utf-8"
    )
    return path


def test_validate_command(tmp_path, capsys):
    assert main(["validate", str(write_script(tmp_path))]) == 0
    assert "1 scenes" in capsys.readouterr().out


def test_validate_missing_file_returns_1(tmp_path, capsys):
    assert main(["validate", str(tmp_path / "nope.json")]) == 1
    assert "error:" in capsys.readouterr().err


def test_parser_requires_subcommand():
    with pytest.raises(SystemExit):
        build_parser().parse_args([])


def test_render_command_uses_render(tmp_path, monkeypatch, capsys):
    import promo_video_kit.cli as cli

    seen = {}

    def fake_render(script, output, **kwargs):
        seen["format"] = script.format
        seen["output"] = str(output)
        return output

    monkeypatch.setattr(cli, "render", fake_render)
    code = main(
        [
            "render",
            str(write_script(tmp_path)),
            "-o",
            str(tmp_path / "out.mp4"),
            "--format",
            "portrait",
        ]
    )
    assert code == 0
    assert seen["format"] == "portrait"
    assert "Rendered" in capsys.readouterr().out
