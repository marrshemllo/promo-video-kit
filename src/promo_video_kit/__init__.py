"""promo-video-kit: render product promo videos from storyboard scripts."""

from .loader import load_script
from .models import FORMATS, Scene, Script, ScriptError
from .render import RenderError, render

__version__ = "0.1.0"

__all__ = [
    "FORMATS",
    "RenderError",
    "Scene",
    "Script",
    "ScriptError",
    "__version__",
    "load_script",
    "render",
]
