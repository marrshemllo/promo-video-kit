# promo-video-kit

Render a 30–60 second product promo video from a simple JSON/YAML storyboard
script. Built for indie developers and SaaS makers who need a launch video,
a Product Hunt clip, or a vertical short — without opening a video editor.

You describe the scenes (headline, subtitle, duration, colors); promo-video-kit
renders animated text cards with fade transitions via ffmpeg, and can burn in
SRT subtitles and mix in a narration track.

## Features

- **Storyboard in, MP4 out** — one JSON or YAML file describes the whole video
- **Landscape, portrait, square** — 1920×1080, 1080×1920 (Shorts/Reels/TikTok),
  1080×1080, switchable with `--format` from the same script
- **Animated text scenes** — title and subtitle fade in/out per scene,
  per-scene background/foreground colors
- **Burned-in subtitles** — pass an `.srt` file with `--subtitles`
- **Narration audio** — pass a voiceover with `--narration`; it is padded or
  trimmed to the video length automatically
- **No heavy dependencies** — Python ≥ 3.10, PyYAML, and ffmpeg on your PATH
- **Helpful errors** — script validation reports the exact scene and key that
  is wrong; a missing ffmpeg prints install instructions

## Install

Install directly from GitHub:

```bash
pip install git+https://github.com/marrshemllo/promo-video-kit
```

You also need [ffmpeg](https://ffmpeg.org/download.html):

```bash
brew install ffmpeg        # macOS
sudo apt install ffmpeg    # Ubuntu/Debian
winget install Gyan.FFmpeg # Windows
```

From source:

```bash
git clone https://github.com/marrshemllo/promo-video-kit
cd promo-video-kit
pip install -e ".[dev]"
```

## Quick start

Write a storyboard (`promo.json`):

```json
{
  "format": "landscape",
  "scenes": [
    {
      "title": "Still juggling tasks in spreadsheets?",
      "subtitle": "There is a calmer way to ship.",
      "duration": 4,
      "background": "#0f172a",
      "foreground": "#f8fafc"
    },
    {
      "title": "Meet TaskFlow",
      "subtitle": "Plan, assign and track work in one board.",
      "duration": 4,
      "background": "#1d4ed8",
      "foreground": "#eff6ff"
    },
    {
      "title": "Start free today",
      "subtitle": "taskflow.example — no credit card required",
      "duration": 4,
      "background": "#7c2d12",
      "foreground": "#fff7ed"
    }
  ]
}
```

Render it:

```bash
promo-video-kit render promo.json -o promo.mp4
```

Same script as a vertical short, with subtitles and narration:

```bash
promo-video-kit render promo.json -o short.mp4 --format portrait \
  --subtitles promo.srt --narration voiceover.mp3
```

Check a script without rendering:

```bash
promo-video-kit validate promo.json
# OK: 3 scenes, landscape 1920x1080, 12.0s total
```

Ready-made examples live in [`examples/`](examples/): a SaaS launch promo
(JSON + SRT) and a vertical short (YAML).

## Script reference

| Key | Type | Default | Notes |
| --- | --- | --- | --- |
| `title` | string | `""` | Project title (metadata only) |
| `format` | string | `landscape` | `landscape`, `portrait`, or `square` |
| `fps` | int | `30` | 12–60 |
| `scenes` | list | — | At least one scene |

Each scene:

| Key | Type | Default | Notes |
| --- | --- | --- | --- |
| `title` | string | — | Required headline |
| `subtitle` | string | `""` | Optional supporting line |
| `duration` | number | `4` | Seconds, 0.5–30 |
| `background` | hex color | `#0f172a` | e.g. `#1d4ed8` |
| `foreground` | hex color | `#f8fafc` | Text color |

## Python API

```python
from promo_video_kit import load_script, render

script = load_script("promo.json")
render(script, "promo.mp4", subtitles="promo.srt", narration="voiceover.mp3")
```

## Roadmap

- [ ] Background images and screen-recording clips per scene
- [ ] Gradient and image backgrounds, logo overlay
- [ ] Slide/zoom text animations in addition to fades
- [ ] Built-in background music mixing with ducking under narration
- [ ] Multi-language subtitle tracks rendered in one run
- [ ] Template gallery for common launch-video structures

## Contributing

Issues and pull requests are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT — see [LICENSE](LICENSE).
