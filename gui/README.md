# Heretic Studio GUI (Prototype)

An intuitive, desktop-inspired GUI control center wrapper for [Heretic](https://github.com/p-e-w/heretic) v2.x.

> **License Notice**: This project inherits the **AGPL-3.0-or-later** license from upstream `p-e-w/heretic`. All original copyright notices and license terms remain intact.

## Design System & Open-Source References
- **UI UX Pro Max** (`nextlevelbuilder/ui-ux-pro-max-skill`): Accessible contrast, non-color-only badge semantics, clean reflow, reduced-motion safety.
- **Transitions.dev** (`Jakubantalik/transitions.dev`): Semantic CSS motion tokens (`--t-spring`, `--t-snappy`), smooth view enter/exit, error shake feedback, SVG check path draw, and `@media (prefers-reduced-motion: reduce)` guards.
- **Open UI** (`open-ui.org`): Standardized ARIA component anatomies (`radiogroup`, `switch`, keyboard focus rings).
- **Platform Inspiration**:
  - **macOS**: Translucent sidebar, unified toolbar, crisp inspector aesthetics.
  - **iOS**: Fluid pill switches, responsive bottom tab bar, spring-like easing.
  - **One UI 9.5 Beta (Nov 2026)**: Scroll-free one-screen quick controls, App Lock-inspired privacy blur toggle, floating accessibility shortcut button.

## Optional `anomalyco/blood` CLI Companion
`anomalyco/blood` is currently in early pre-alpha (not suitable for production crypto/TLS or replacing the Python/PyTorch core). Today, its pure-Blood CLI utilities can speed up log & manifest inspection:

```bash
brew install anomalyco/tap/blood-tools

# Inspect reproduce.json manifests
bjq '.trials | sort_by(.kl_divergence)' reproduce.json

# Search Heretic run logs quickly
bgrep "KL divergence" heretic_run.log
```

## Running Heretic Backend Locally
```bash
# Requires Python 3.10+ and PyTorch 2.6+
pip install -U heretic-llm

# Use config.toml exported from Heretic Studio
HERETIC_CONFIG_FILE=config.toml heretic "Qwen/Qwen3-4B-Instruct-2507"
```

## Preview & Development
Open `heretic_studio.html` directly in any modern browser (or run inside a desktop wrapper such as Tauri / Electron).
Note: The current HTML build operates as a **local-first config builder and simulation preview**; connect a local FastAPI/subprocess bridge to invoke `heretic` directly from the UI.
