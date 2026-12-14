"""Data models and validation for promo-video-kit storyboard scripts."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

_HEX_COLOR = re.compile(r"^#?[0-9a-fA-F]{6}$")

#: Supported output formats mapped to (width, height).
FORMATS: dict[str, tuple[int, int]] = {
    "landscape": (1920, 1080),
    "portrait": (1080, 1920),
    "square": (1080, 1080),
}


class ScriptError(ValueError):
    """Raised when a storyboard script is invalid."""


def normalize_color(value: str, *, field_name: str = "color") -> str:
    """Normalize a hex color to ``#rrggbb`` form.

    Args:
        value: A 6-digit hex color, with or without a leading ``#``.
        field_name: Name used in error messages.

    Returns:
        The color in lowercase ``#rrggbb`` form.

    Raises:
        ScriptError: If ``value`` is not a valid 6-digit hex color.
    """
    if not isinstance(value, str) or not _HEX_COLOR.match(value.strip()):
        raise ScriptError(
            f"{field_name} must be a 6-digit hex color like '#1a2b3c', got {value!r}"
        )
    return "#" + value.strip().lstrip("#").lower()


@dataclass(frozen=True)
class Scene:
    """A single scene in a promo video.

    Attributes:
        title: Main headline shown centered on screen.
        subtitle: Optional supporting line shown under the title.
        duration: Scene length in seconds (0.5 to 30).
        background: Background hex color.
        foreground: Text hex color.
    """

    title: str
    subtitle: str = ""
    duration: float = 4.0
    background: str = "#0f172a"
    foreground: str = "#f8fafc"

    def __post_init__(self) -> None:
        if not isinstance(self.title, str) or not self.title.strip():
            raise ScriptError("scene title must be a non-empty string")
        if not isinstance(self.subtitle, str):
            raise ScriptError("scene subtitle must be a string")
        if not isinstance(self.duration, (int, float)) or isinstance(
            self.duration, bool
        ):
            raise ScriptError(f"scene duration must be a number, got {self.duration!r}")
        if not 0.5 <= float(self.duration) <= 30.0:
            raise ScriptError(
                f"scene duration must be between 0.5 and 30 seconds, "
                f"got {self.duration}"
            )
        object.__setattr__(self, "duration", float(self.duration))
        object.__setattr__(
            self, "background", normalize_color(self.background, field_name="background")
        )
        object.__setattr__(
            self, "foreground", normalize_color(self.foreground, field_name="foreground")
        )

    @classmethod
    def from_dict(cls, data: dict, *, index: int = 0) -> "Scene":
        """Build a scene from a mapping, with indexed error messages."""
        if not isinstance(data, dict):
            raise ScriptError(f"scene #{index + 1} must be a mapping, got {data!r}")
        known = {"title", "subtitle", "duration", "background", "foreground"}
        unknown = set(data) - known
        if unknown:
            raise ScriptError(
                f"scene #{index + 1} has unknown keys: {sorted(unknown)} "
                f"(allowed: {sorted(known)})"
            )
        if "title" not in data:
            raise ScriptError(f"scene #{index + 1} is missing required key 'title'")
        try:
            return cls(**data)
        except ScriptError as exc:
            raise ScriptError(f"scene #{index + 1}: {exc}") from exc


@dataclass(frozen=True)
class Script:
    """A complete storyboard: an ordered list of scenes plus output options."""

    scenes: tuple[Scene, ...]
    format: str = "landscape"
    fps: int = 30
    title: str = field(default="")

    def __post_init__(self) -> None:
        if not self.scenes:
            raise ScriptError("script must contain at least one scene")
        if self.format not in FORMATS:
            raise ScriptError(
                f"format must be one of {sorted(FORMATS)}, got {self.format!r}"
            )
        if not isinstance(self.fps, int) or isinstance(self.fps, bool):
            raise ScriptError(f"fps must be an integer, got {self.fps!r}")
        if not 12 <= self.fps <= 60:
            raise ScriptError(f"fps must be between 12 and 60, got {self.fps}")

    @property
    def width(self) -> int:
        """Output width in pixels."""
        return FORMATS[self.format][0]

    @property
    def height(self) -> int:
        """Output height in pixels."""
        return FORMATS[self.format][1]

    @property
    def total_duration(self) -> float:
        """Total runtime in seconds across all scenes."""
        return sum(scene.duration for scene in self.scenes)

    @classmethod
    def from_dict(cls, data: dict) -> "Script":
        """Build a script from a parsed JSON/YAML mapping."""
        if not isinstance(data, dict):
            raise ScriptError(f"script root must be a mapping, got {data!r}")
        known = {"scenes", "format", "fps", "title"}
        unknown = set(data) - known
        if unknown:
            raise ScriptError(
                f"script has unknown keys: {sorted(unknown)} (allowed: {sorted(known)})"
            )
        raw_scenes = data.get("scenes")
        if not isinstance(raw_scenes, list) or not raw_scenes:
            raise ScriptError("script 'scenes' must be a non-empty list")
        scenes = tuple(
            Scene.from_dict(item, index=i) for i, item in enumerate(raw_scenes)
        )
        return cls(
            scenes=scenes,
            format=data.get("format", "landscape"),
            fps=data.get("fps", 30),
            title=data.get("title", ""),
        )
