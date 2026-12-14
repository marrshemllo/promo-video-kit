"""Loading storyboard scripts from JSON or YAML files."""

from __future__ import annotations

import json
from pathlib import Path

from .models import Script, ScriptError


def load_script(path: str | Path) -> Script:
    """Load and validate a storyboard script from ``path``.

    Supports ``.json`` natively and ``.yaml``/``.yml`` when PyYAML is
    installed (it is a declared dependency of this package).

    Raises:
        FileNotFoundError: If ``path`` does not exist.
        ScriptError: If the file cannot be parsed or fails validation.
    """
    script_path = Path(path)
    if not script_path.is_file():
        raise FileNotFoundError(f"script file not found: {script_path}")

    suffix = script_path.suffix.lower()
    text = script_path.read_text(encoding="utf-8")

    if suffix == ".json":
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ScriptError(f"invalid JSON in {script_path}: {exc}") from exc
    elif suffix in {".yaml", ".yml"}:
        try:
            import yaml
        except ImportError as exc:  # pragma: no cover - dependency guard
            raise ScriptError(
                "YAML scripts require PyYAML; install it with "
                "'pip install promo-video-kit' or use a JSON script"
            ) from exc
        try:
            data = yaml.safe_load(text)
        except yaml.YAMLError as exc:
            raise ScriptError(f"invalid YAML in {script_path}: {exc}") from exc
    else:
        raise ScriptError(
            f"unsupported script extension {suffix!r}; use .json, .yaml or .yml"
        )

    return Script.from_dict(data)
