# Contributing to promo-video-kit

Thanks for your interest! Bug reports, feature ideas, and pull requests are
all welcome.

## Development setup

```bash
git clone https://github.com/marrshemllo/promo-video-kit
cd promo-video-kit
pip install -e ".[dev]"
```

ffmpeg is required to render videos, but the test suite mocks it, so tests
run without ffmpeg installed.

## Running tests

```bash
pytest
```

Please add tests for new behavior. Rendering logic should stay testable
without a real ffmpeg binary (mock `subprocess.run`, as in
`tests/test_render.py`).

## Pull requests

- Keep changes focused; one feature or fix per PR.
- Match the existing style: type annotations, docstrings on public
  functions, clear error messages for invalid input.
- Update `CHANGELOG.md` under "Unreleased".
- If you change the storyboard format, update the README script reference
  and add an example if it helps users.

## Reporting bugs

Include your OS, Python version, `ffmpeg -version` output, the storyboard
script (or a minimal version of it), and the full error message.
