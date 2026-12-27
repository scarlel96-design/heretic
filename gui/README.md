# Heretic Studio GUI (`feat/heretic-studio-gui`)

Cross-platform desktop/web control center wrapper for [Heretic](https://github.com/p-e-w/heretic) v2.x.

> **License Notice**: Inherits **AGPL-3.0-or-later** from upstream `p-e-w/heretic`. All original copyright notices and license terms remain intact.

## Project Structure
- `gui/heretic_studio.html` — Single-file frontend UI (strict Heretic v2.x config builder, Windows-style right-aligned window controls on all OSes, simulation preview, SSE log viewer, update checker).
- `gui/desktop.py` — Cross-platform desktop launcher (`pywebview` frameless window with `WindowAPI` for Minimize / Maximize / Close; falls back gracefully to default browser).
- `gui/backend/` — Local FastAPI bridge bound strictly to `127.0.0.1`:
  - `GET /api/health` — Python, PyTorch/CUDA/MPS/CPU, `heretic` CLI, and optional `blood` CLI tools check.
  - `POST /api/config/validate` — Strict Heretic v2.x validation, v1.x incompatible key detection, TOML generation, safe `argv` list preview.
  - `POST /api/jobs/start`, `GET /api/jobs/{id}`, `POST /api/jobs/{id}/cancel`, `GET /api/jobs/{id}/logs` — Safe subprocess runner (no `shell=True`) with dry-run mode and SSE log streaming.
  - `GET /api/updates` — GitHub release/tag update checker with TTL cache, rate-limit handling, and offline fallback (never executes remote code).
  - `GET/POST /api/manifest` — `reproduce.json` manifest loader/exporter.
  - `requirements.txt` — Verified compatible dependency ranges and license notes.
  - `test_backend.py` — Automated `unittest` + `TestClient` suite.

## Cross-Platform Setup & Launch

### Prerequisites
- Python **3.10+** (Heretic upstream requires Python 3.10+ and PyTorch 2.6+ for actual model runs).
- Install backend dependencies:
  ```bash
  pip install -r gui/backend/requirements.txt
  # Optional native desktop window wrapper:
  pip install "pywebview>=5.3.0,<7.0.0"
  # Upstream Heretic CLI (required for live model modification):
  pip install -U heretic-llm
  ```

### Windows (PowerShell)
```powershell
cd gui
python desktop.py
```

### macOS (Terminal)
```bash
cd gui
python3 desktop.py
```
> Note: On macOS, `gui/heretic_studio.html` uses the unified Windows-style right-aligned window controls (`—`, `□`, `×`) inside a frameless `pywebview` window.

### Linux (Bash)
```bash
cd gui
python3 desktop.py
```
> Note: `pywebview` on Linux uses GTK/WebKitGTK or Qt depending on installed system bindings. If `pywebview` is not installed, `desktop.py` automatically serves `http://127.0.0.1:8765` and opens your default browser.

## Verification
Run backend syntax & automated tests:
```bash
cd gui
python3 -m py_compile desktop.py backend/*.py
python3 -m unittest backend/test_backend.py -v
```

## Optional `anomalyco/blood` CLI Companion
`anomalyco/blood` is early pre-alpha (not suitable for production crypto/TLS or replacing Python/PyTorch). Its standalone CLI tools can be used optionally for fast manifest and log inspection:
```bash
brew install anomalyco/tap/blood-tools
bjq '.trials | sort_by(.kl_divergence)' reproduce.json
bgrep "KL divergence" heretic_run.log
```

## Design & Engineering References
- **UI UX Pro Max** (`nextlevelbuilder/ui-ux-pro-max-skill`)
- **Transitions.dev** (`Jakubantalik/transitions.dev`)
- **Open UI** (`open-ui.org`)
- **Desktop Shell**: Consistent cross-platform right-aligned window controls and privacy blur / reduced-motion accessibility support.
