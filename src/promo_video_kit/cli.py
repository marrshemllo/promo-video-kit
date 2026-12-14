"""Command line interface for promo-video-kit."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .loader import load_script
from .models import FORMATS, ScriptError
from .render import RenderError, render


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser (kept separate for testing)."""
    parser = argparse.ArgumentParser(
        prog="promo-video-kit",
        description=(
            "Render a 30-60s product promo video from a JSON/YAML storyboard "
            "script: animated text scenes, fade transitions, optional burned-in "
            "subtitles and narration audio. Requires ffmpeg."
        ),
    )
    parser.add_argument(
        "--version", action="version", version=f"promo-video-kit {__version__}"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    render_parser = subparsers.add_parser(
        "render", help="render a storyboard script to MP4"
    )
    render_parser.add_argument(
        "script", help="storyboard script (.json, .yaml or .yml)"
    )
    render_parser.add_argument(
        "-o",
        "--output",
        default="promo.mp4",
        help="output MP4 path (default: promo.mp4)",
    )
    render_parser.add_argument(
        "--format",
        choices=sorted(FORMATS),
        default=None,
        help="override the script format (landscape 1920x1080, "
        "portrait 1080x1920, square 1080x1080)",
    )
    render_parser.add_argument(
        "--narration",
        default=None,
        help="narration audio file to mix in as the soundtrack",
    )
    render_parser.add_argument(
        "--subtitles",
        default=None,
        help="SRT subtitle file to burn into the video",
    )
    render_parser.add_argument(
        "--ffmpeg", default=None, help="path to the ffmpeg executable"
    )
    render_parser.add_argument(
        "--font", default=None, help="font file used for scene text"
    )

    validate_parser = subparsers.add_parser(
        "validate", help="validate a storyboard script without rendering"
    )
    validate_parser.add_argument(
        "script", help="storyboard script (.json, .yaml or .yml)"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point. Returns a process exit code."""
    args = build_parser().parse_args(argv)
    try:
        script = load_script(args.script)
        if args.command == "validate":
            print(
                f"OK: {len(script.scenes)} scenes, {script.format} "
                f"{script.width}x{script.height}, "
                f"{script.total_duration:.1f}s total"
            )
            return 0

        if args.format and args.format != script.format:
            from dataclasses import replace

            script = replace(script, format=args.format)

        output = render(
            script,
            Path(args.output),
            narration=args.narration,
            subtitles=args.subtitles,
            ffmpeg=args.ffmpeg,
            font=args.font,
        )
        print(
            f"Rendered {len(script.scenes)} scenes "
            f"({script.total_duration:.1f}s, {script.width}x{script.height}) "
            f"-> {output}"
        )
        return 0
    except (ScriptError, RenderError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
