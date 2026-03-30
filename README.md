# Claude Code × 9Router Control Center

Run Claude Code through `9router` with two practical modes:
- `9Router Auto` for automatic fallback via the `free-forever` combo
- `9Router Advanced` for explicit lanes:
  - `Opus` → Codex
  - `Sonnet` → Gemini
  - `Haiku` → Qwen

Tagline:

> Use Claude Code with `0 Rs / 0 $*` on the free-fallback lane, and switch to stronger routed models only when needed.

\*Subject to your provider accounts, quotas, and `9router` configuration.

## What This Repo Does

- Starts and controls local `9router`
- Switches Claude Code between router-backed presets
- Syncs local Codex and Gemini accounts into `9router`
- Provides both a desktop UI and a local web UI
- Keeps Claude hook configuration stable while switching presets

## Architecture

- `control_center_core.py` — shared backend logic
- `desktop/claude-config-switcher.py` — Tk desktop app
- `web/claude-config-switcher-web.py` — Flask web app
- `scripts/run-desktop.sh` / `scripts/run-web.sh` — local launchers

`9router` remains the routing brain. This control center is a local ops wrapper, not a replacement dashboard.

## Modes

### `9Router Auto`
- Uses `free-forever`
- Best for automatic fallback and resilience
- No fixed Opus/Sonnet/Haiku lane mapping

### `9Router Advanced`
- `Opus` → `cx/gpt-5.4`
- `Sonnet` → `gc/gemini-3-pro-preview`
- `Haiku` → `qw/qwen3-coder-plus`
- Best when you want to use Claude Code’s built-in `/model` menu as routed profiles

### Pinned Presets
- `Codex`
- `Gemini Bifrost`
- `Qwen (Free)`
- `OpenRouter`

## Setup

1. Install Python 3
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and set your keys
4. Make sure `9router` is installed and reachable on `http://127.0.0.1:20128`
5. Run either:
   - `bash scripts/run-desktop.sh`
   - `bash scripts/run-web.sh`

## Security Notes

- Do not commit real API keys
- Keep `9router` bound to localhost unless you know what you are doing
- Treat `~/.codex`, `~/.gemini`, and `~/.9router/db.json` as sensitive

## Practical Workflow

- Use `9Router Auto` when you want the router to keep you moving
- Use `9Router Advanced` when you want explicit quality/speed lanes
- Use pinned presets when you need deterministic provider behavior
- Restart Claude Code after switching presets if model state looks stale

## Why This Exists

Claude Code works best with stable model semantics. `9router` works best as a routing and fallback layer. This repo bridges those two realities with a thin local control surface.
