<p align="center">
  <img src="assets/hero.svg" alt="Claude Code × 9Router Control Center hero banner" width="100%" />
</p>

<h1 align="center">Claude Code × 9Router Control Center</h1>

<p align="center">
  <strong>One-click routing, account sync, and model lanes for Claude Code — local-first.</strong>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/python-3.x-0F766E?style=for-the-badge&logo=python&logoColor=white">
  <img alt="Flask" src="https://img.shields.io/badge/flask-local_web_ui-111827?style=for-the-badge&logo=flask&logoColor=white">
  <img alt="Tk" src="https://img.shields.io/badge/tk-desktop_ui-1F2937?style=for-the-badge">
  <img alt="9router" src="https://img.shields.io/badge/9router-local_gateway-16A34A?style=for-the-badge">
</p>

<p align="center">
  <strong>Zero-friction Claude Code routing:</strong> Auto fallback when you're broke, Advanced lanes when you're serious.
</p>

> Use Claude Code with `0 Rs / 0 $*` on the free-fallback lane, and switch to stronger routed models only when needed.  
> \*Subject to your provider accounts, quotas, and `9router` configuration.

## Why this repo exists

Raw third-party gateway setups usually break in one of three ways:

- the model picker becomes confusing
- account rotation drifts away from the real router state
- local workflow degrades into manual file edits and repeated restarts

This repo fixes that with a thin local control surface over `9router`:

- **`9Router Auto`** for automatic fallback via `free-forever`
- **`9Router Advanced`** for clean model lanes inside Claude Code
- **Pinned presets** when you want deterministic provider behavior
- **Desktop + web frontends** sharing one backend so state stays aligned

## What it does

- Starts, stops, and restarts local `9router`
- Switches Claude Code between router-backed presets
- Syncs local Codex and Gemini accounts into `9router`
- Preserves Claude hook stability while switching configs
- Gives you a realistic daily-driver workflow instead of a demo-only dashboard

## Architecture

<p align="center">
  <img src="assets/flow.svg" alt="Architecture flow diagram" width="100%" />
</p>

- `control_center_core.py` — shared backend logic
- `desktop/claude-config-switcher.py` — Tk desktop app
- `web/claude-config-switcher-web.py` — Flask web app
- `scripts/run-desktop.sh` / `scripts/run-web.sh` — local launchers

`9router` remains the routing brain. This repo is a **local ops wrapper**, not a replacement router dashboard.

## Modes

### `9Router Auto`

Best when you want the router to keep you moving.

- Sets Claude Code to `free-forever`
- Uses `9router` combo fallback for resilience
- No fixed Opus/Sonnet/Haiku lane mapping

### `9Router Advanced`

Best when you want Claude Code’s built-in `/model` flow to act like routed profiles.

- `Opus` → `cx/gpt-5.4`
- `Sonnet` → `gc/gemini-3-pro-preview`
- `Haiku` → `qw/qwen3-coder-plus`

### Pinned presets

- `Codex`
- `Gemini Bifrost`
- `Qwen (Free)`
- `OpenRouter`

## Fast path

```bash
git clone https://github.com/hshant966/claude-code-9router-control-center.git
cd claude-code-9router-control-center
cp .env.example .env
pip install -r requirements.txt
bash scripts/run-web.sh
```

Or:

```bash
bash scripts/run-desktop.sh
```

Then:

1. make sure `9router` is running on `http://127.0.0.1:20128`
2. pick `9Router Auto` or `9Router Advanced`
3. restart Claude Code once
4. work normally

## Account sync

Local source-of-truth folders:

- `~/.codex/accounts/*`
- `~/.gemini/accounts/*`

Use **Sync Accounts** to push them into `~/.9router/db.json`, then let `9router` handle round-robin and fallback.

## Security

- never commit real API keys
- keep `9router` bound to localhost unless you know exactly what you are doing
- treat `~/.codex`, `~/.gemini`, and `~/.9router/db.json` as sensitive
- this repo is local-first by design

## Repo layout

```text
control_center_core.py
desktop/
web/
scripts/
test_*.py
```

## Practical daily workflow

- use **`9Router Auto`** when you want automatic resilience
- use **`9Router Advanced`** when you want intentional model choice
- use pinned presets for strict provider behavior
- restart Claude Code after switching presets if model state looks stale

## What makes it different

This is not a fake dashboard layered on top of another dashboard.

It accepts the real boundary:

- `9router` owns routing, fallback, round-robin, and provider policy
- the control center owns local UX, switching, sync, and daily reliability
