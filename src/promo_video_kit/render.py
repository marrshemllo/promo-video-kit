"""Rendering storyboard scripts to MP4 with ffmpeg.

Each scene is rendered as an animated text card (solid background, centered
title/subtitle with fade in/out), then the cards are concatenated. Optional
narration audio and burned-in SRT subtitles are applied in a final pass.
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from .models import Scene, Script

#: Font candidates searched in order when no explicit font is given.
_FONT_CANDIDATES = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/System/Library/Fonts/Helvetica.ttc",
    "C:/Windows/Fonts/arialbd.ttf",
)


class RenderError(RuntimeError):
    """Raised when ffmpeg is missing or a render step fails."""


def find_ffmpeg(explicit: str | None = None) -> str:
    """Return the ffmpeg executable path.

    Raises:
        RenderError: With install instructions if ffmpeg cannot be found.
    """
    candidate = explicit or shutil.which("ffmpeg")
    if not candidate:
        raise RenderError(
            "ffmpeg not found on PATH. promo-video-kit needs ffmpeg to render.\n"
            "Install it with one of:\n"
            "  macOS:   brew install ffmpeg\n"
            "  Ubuntu:  sudo apt install ffmpeg\n"
            "  Windows: winget install Gyan.FFmpeg\n"
            "Or pass --ffmpeg /path/to/ffmpeg."
        )
    return candidate


def find_font(explicit: str | None = None) -> str | None:
    """Return a usable font file path, or ``None`` to let ffmpeg decide."""
    if explicit:
        if not Path(explicit).is_file():
            raise RenderError(f"font file not found: {explicit}")
        return explicit
    for candidate in _FONT_CANDIDATES:
        if Path(candidate).is_file():
            return candidate
    return None


def _escape_drawtext(text: str) -> str:
    """Escape text for use inside an ffmpeg drawtext filter value."""
    return (
        text.replace("\\", "\\\\")
        .replace(":", "\\:")
        .replace("'", "\\'")
        .replace("%", "\\%")
        .replace("\n", " ")
    )


def _escape_filter_path(path: Path) -> str:
    """Escape a filesystem path for use inside an ffmpeg filter argument."""
    return str(path).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def scene_filter(scene: Scene, script: Script, font: str | None) -> str:
    """Build the ffmpeg filter graph for one scene's text card.

    The title fades in over the first 0.5s and out over the last 0.5s;
    the subtitle follows with a slight delay. Text size scales with the
    output width so portrait and landscape look consistent.
    """
    width = script.width
    title_size = max(36, width // 18)
    subtitle_size = max(24, width // 32)
    duration = scene.duration
    fade_out_start = max(0.0, duration - 0.5)

    def alpha(delay: float) -> str:
        return (
            f"if(lt(t,{delay}),0,"
            f"if(lt(t,{delay + 0.5}),(t-{delay})/0.5,"
            f"if(lt(t,{fade_out_start}),1,"
            f"max(0,({duration}-t)/0.5))))"
        )

    font_part = f"fontfile='{_escape_filter_path(Path(font))}':" if font else ""
    filters = [
        "drawtext="
        f"{font_part}text='{_escape_drawtext(scene.title)}':"
        f"fontsize={title_size}:fontcolor={scene.foreground}:"
        f"x=(w-text_w)/2:y=(h-text_h)/2-{subtitle_size}:"
        f"alpha='{alpha(0.0)}'"
    ]
    if scene.subtitle:
        filters.append(
            "drawtext="
            f"{font_part}text='{_escape_drawtext(scene.subtitle)}':"
            f"fontsize={subtitle_size}:fontcolor={scene.foreground}@0.85:"
            f"x=(w-text_w)/2:y=(h-text_h)/2+{title_size // 2}:"
            f"alpha='{alpha(0.3)}'"
        )
    return ",".join(filters)


def _run(command: list[str]) -> None:
    """Run an ffmpeg command, raising RenderError with its stderr tail."""
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        tail = "\n".join(result.stderr.strip().splitlines()[-15:])
        raise RenderError(f"ffmpeg failed (exit {result.returncode}):\n{tail}")


def render(
    script: Script,
    output: str | Path,
    *,
    narration: str | Path | None = None,
    subtitles: str | Path | None = None,
    ffmpeg: str | None = None,
    font: str | None = None,
) -> Path:
    """Render ``script`` to an MP4 file at ``output``.

    Args:
        script: Validated storyboard.
        output: Destination ``.mp4`` path; parent directories are created.
        narration: Optional audio file mixed in as the soundtrack. It is
            padded with silence or trimmed to the video length.
        subtitles: Optional SRT file burned into the video.
        ffmpeg: Explicit ffmpeg executable path.
        font: Explicit font file for scene text.

    Returns:
        The output path.

    Raises:
        RenderError: If ffmpeg is missing or any render step fails.
        FileNotFoundError: If narration/subtitle inputs do not exist.
    """
    ffmpeg_bin = find_ffmpeg(ffmpeg)
    font_path = find_font(font)
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    narration_path = Path(narration) if narration else None
    if narration_path and not narration_path.is_file():
        raise FileNotFoundError(f"narration file not found: {narration_path}")
    subtitles_path = Path(subtitles) if subtitles else None
    if subtitles_path and not subtitles_path.is_file():
        raise FileNotFoundError(f"subtitle file not found: {subtitles_path}")

    with tempfile.TemporaryDirectory(prefix="promo-video-kit-") as tmp:
        tmp_dir = Path(tmp)
        segments: list[Path] = []
        for index, scene in enumerate(script.scenes):
            segment = tmp_dir / f"scene-{index:03d}.mp4"
            _run(
                [
                    ffmpeg_bin,
                    "-y",
                    "-f",
                    "lavfi",
                    "-i",
                    f"color=c={scene.background}:s={script.width}x{script.height}"
                    f":r={script.fps}:d={scene.duration}",
                    "-vf",
                    scene_filter(scene, script, font_path),
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    "-t",
                    str(scene.duration),
                    str(segment),
                ]
            )
            segments.append(segment)

        concat_list = tmp_dir / "concat.txt"
        concat_list.write_text(
            "".join(f"file '{segment}'\n" for segment in segments),
            encoding="utf-8",
        )
        joined = tmp_dir / "joined.mp4"
        _run(
            [
                ffmpeg_bin,
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(concat_list),
                "-c",
                "copy",
                str(joined),
            ]
        )

        if narration_path is None and subtitles_path is None:
            shutil.copyfile(joined, output_path)
            return output_path

        command = [ffmpeg_bin, "-y", "-i", str(joined)]
        if narration_path is not None:
            command += ["-i", str(narration_path)]
        if subtitles_path is not None:
            command += [
                "-vf",
                f"subtitles='{_escape_filter_path(subtitles_path.resolve())}'",
            ]
        if narration_path is not None:
            command += [
                "-map",
                "0:v",
                "-map",
                "1:a",
                "-af",
                "apad",
                "-shortest",
                "-c:a",
                "aac",
            ]
        command += ["-c:v", "libx264", "-pix_fmt", "yuv420p", str(output_path)]
        _run(command)
        return output_path
