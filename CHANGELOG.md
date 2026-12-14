# Changelog

All notable changes to promo-video-kit are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-12-14

### Added

- `promo-video-kit render` CLI: render an MP4 from a JSON/YAML storyboard
  script with animated text scenes and fade transitions.
- Landscape (1920×1080), portrait (1080×1920), and square (1080×1080)
  formats, switchable per render with `--format`.
- Optional burned-in SRT subtitles (`--subtitles`) and narration audio
  mixing (`--narration`), padded/trimmed to the video length.
- `promo-video-kit validate` to check a script without rendering.
- Storyboard validation with scene-indexed error messages.
- Examples: SaaS launch promo (JSON + SRT) and vertical short (YAML).
- Python API: `load_script`, `render`, `Script`, `Scene`.
