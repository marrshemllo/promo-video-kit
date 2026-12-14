"""Tests for ffmpeg command construction (ffmpeg itself is mocked)."""

import shutil
import subprocess

import pytest

from promo_video_kit.models import Scene, Script
from promo_video_kit.render import (
    RenderError,
    _escape_drawtext,
    find_ffmpeg,
    render,
    scene_filter,
)


def make_script() -> Script:
    return Script(
        scenes=(
            Scene(title="Hello: it's 100% ready", subtitle="Sub", duration=2),
            Scene(title="Bye", duration=2),
        )
    )


def test_escape_drawtext_escapes_special_chars():
    escaped = _escape_drawtext("a:b'c%d\\e")
    assert "\\:" in escaped
    assert "\\'" in escaped
    assert "\\%" in escaped
    assert "\\\\" in escaped


def test_scene_filter_contains_title_and_fade():
    graph = scene_filter(make_script().scenes[0], make_script(), None)
    assert "drawtext" in graph
    assert "alpha=" in graph
    assert graph.count("drawtext") == 2  # title + subtitle


def test_scene_filter_without_subtitle_has_one_drawtext():
    script = make_script()
    graph = scene_filter(script.scenes[1], script, None)
    assert graph.count("drawtext") == 1


def test_find_ffmpeg_missing_gives_install_hint(monkeypatch):
    monkeypatch.setattr(shutil, "which", lambda _: None)
    with pytest.raises(RenderError, match="ffmpeg not found"):
        find_ffmpeg()


def test_render_invokes_ffmpeg_per_scene_plus_concat(tmp_path, monkeypatch):
    calls: list[list[str]] = []

    def fake_run(command, capture_output, text):
        calls.append(command)
        # Simulate ffmpeg creating its output file (last argument).
        from pathlib import Path

        Path(command[-1]).write_bytes(b"fake mp4")
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(subprocess, "run", fake_run)
    monkeypatch.setattr(shutil, "which", lambda _: "/usr/bin/ffmpeg")

    output = tmp_path / "out" / "promo.mp4"
    result = render(make_script(), output)
    assert result == output
    assert output.read_bytes() == b"fake mp4"
    # 2 scene renders + 1 concat, no final pass without audio/subtitles.
    assert len(calls) == 3
    assert "1920x1080" in " ".join(calls[0])


def test_render_with_narration_and_subtitles_adds_final_pass(tmp_path, monkeypatch):
    calls: list[list[str]] = []

    def fake_run(command, capture_output, text):
        calls.append(command)
        from pathlib import Path

        Path(command[-1]).write_bytes(b"fake mp4")
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(subprocess, "run", fake_run)
    monkeypatch.setattr(shutil, "which", lambda _: "/usr/bin/ffmpeg")

    narration = tmp_path / "voice.mp3"
    narration.write_bytes(b"audio")
    subtitles = tmp_path / "subs.srt"
    subtitles.write_text("1\n00:00:00,000 --> 00:00:01,000\nHi\n", encoding="utf-8")

    render(
        make_script(),
        tmp_path / "promo.mp4",
        narration=narration,
        subtitles=subtitles,
    )
    assert len(calls) == 4
    final = " ".join(calls[-1])
    assert "subtitles=" in final
    assert "apad" in final


def test_render_rejects_missing_narration(tmp_path, monkeypatch):
    monkeypatch.setattr(shutil, "which", lambda _: "/usr/bin/ffmpeg")
    with pytest.raises(FileNotFoundError):
        render(make_script(), tmp_path / "x.mp4", narration=tmp_path / "no.mp3")


def test_render_failure_raises_with_stderr(tmp_path, monkeypatch):
    def fake_run(command, capture_output, text):
        return subprocess.CompletedProcess(command, 1, "", "boom: bad filter")

    monkeypatch.setattr(subprocess, "run", fake_run)
    monkeypatch.setattr(shutil, "which", lambda _: "/usr/bin/ffmpeg")
    with pytest.raises(RenderError, match="boom"):
        render(make_script(), tmp_path / "x.mp4")
