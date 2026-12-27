# Heretic Studio (`gui/`) — v0.3.0

Cross-platform desktop/web GUI wrapper for [p-e-w/heretic](https://github.com/p-e-w/heretic) v2.x, licensed under **AGPL-3.0-or-later** (inheriting upstream Heretic license).

## What's New in v0.3.0
- **Desktop Layout Fix**: Replaced brittle `sticky`/`100vh`/nested `backdrop-filter` flex sizing with a deterministic CSS Grid desktop shell (`.app-frame` / `.app-body` / `.app-sidebar` / `.app-workspace`) verified at 1280×800, 1440×900, and 390×844 viewports. Added offline-safe `tailwind` guard so local/offline launches never raise `ReferenceError`.
- **Multi-language i18n (`gui/locales/`)**: Complete `ko-KR.json`, `en.json`, and `ja.json` dictionaries with browser/OS locale detection, live in-app switching without page reload, `word-break: keep-all` Korean typography, and automated key/placeholder parity unit tests.
- **Light / Dark / System Theme**: Semantic CSS variables with accessible contrast, `prefers-color-scheme` system sync, and `prefers-reduced-motion` support. Only benign UI preferences (theme/language) are stored in `localStorage`.
- **3-Version Release Updates Panel**: Shows **Studio GUI (`0.3.0`)**, **locally installed `heretic` CLI**, and **latest upstream `p-e-w/heretic` Release** (with release notes summary and tag fallback). Includes guided manual update commands and never silently executes remote code.
- **Upstream Sync Workflow**: `.github/workflows/upstream-heretic-check.yml` checks upstream releases on a schedule and opens a review Issue when a new release appears (no blind auto-merge of breaking changes).
- **Windows-Style Window Controls Everywhere**: Minimize (`—`), Maximize/Restore (`□`/`❐`), and Close (`×` with red hover) are anchored to the **right edge** across Windows, macOS, and Linux.

## Directory Structure
- `gui/heretic_studio.html` — Single-file frontend UI (offline-safe, safe DOM escaping, i18n, theme)
- `gui/desktop.py` — Cross-platform desktop launcher (`pywebview` + local `127.0.0.1` FastAPI backend, graceful browser fallback)
- `gui/run_desktop.bat` / `gui/run_desktop.sh` — Quick launchers for Windows, macOS, and Linux
- `gui/build_pyinstaller.spec` — Optional PyInstaller packaging spec for standalone desktop bundles
- `gui/locales/` — Translation dictionaries (`ko-KR.json`, `en.json`, `ja.json`)
- `gui/backend/` — Local FastAPI + Pydantic v2 bridge (`app.py`, `schemas.py`, `security.py`, `vault.py`, `config_builder.py`, `runner.py`, `updater.py`, `test_backend.py`, `requirements.txt`)
- `gui/SECURITY.md` — Security architecture, threat model, and reporting policy
- `.github/workflows/upstream-heretic-check.yml` — Scheduled upstream release monitor

## Quick Start
```bash
# Install backend dependencies (use a virtualenv)
pip install -r gui/backend/requirements.txt

# Launch on macOS / Linux
chmod +x gui/run_desktop.sh
./gui/run_desktop.sh
```

```bat
:: Launch on Windows
gui\run_desktop.bat
```

## Optional PyInstaller Packaging
```bash
pip install pyinstaller
pyinstaller gui/build_pyinstaller.spec
```

## Verification & Tests
```bash
python3 -m unittest gui/backend/test_backend.py -v
```
Tests cover session bearer auth rejection, constant-time token comparison, path traversal blocking, log secret redaction, Scrypt + AES-256-GCM vault round-trip, security headers/CSP, and i18n key/placeholder parity across `ko-KR`, `en`, and `ja`.

## Compatibility Note
- Targets **Heretic v2.x** (`heretic-llm`, Python `3.10+`, PyTorch `2.6+`). Heretic v1.x TOML configs are incompatible with v2.x.
- Security posture is documented in `gui/SECURITY.md` (`127.0.0.1` bind only, per-session bearer token, OS `keyring` + AES-256-GCM encrypted fallback vault, `shell=False` argv execution, log redaction, HTTPS-only update checks with `follow_redirects=False` and 1 MiB response cap).
