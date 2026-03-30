#!/usr/bin/env python3

import json
import os
import shutil
import socket
import subprocess
from copy import deepcopy
from datetime import datetime
from pathlib import Path
from typing import Any


SETTINGS_PATH = Path.home() / ".claude" / "settings.json"
BACKUPS_DIR = Path.home() / ".claude" / "backups"
CODEX_ACCOUNTS_DIR = Path.home() / ".codex" / "accounts"
GEMINI_ACCOUNTS_DIR = Path.home() / ".gemini" / "accounts"
CODEX_AUTH_PATH = Path.home() / ".codex" / "auth.json"
GEMINI_CREDS_PATH = Path.home() / ".gemini" / "oauth_creds.json"
GEMINI_ACCOUNTS_FILE = Path.home() / ".gemini" / "google_accounts.json"
NINE_ROUTER_DIR = Path.home() / "9router"
NINE_ROUTER_ENV_PATH = NINE_ROUTER_DIR / ".env"
NINE_ROUTER_DB_PATH = Path.home() / ".9router" / "db.json"
NINE_ROUTER_PORT = 20128
NINE_ROUTER_BASE_URL = f"http://127.0.0.1:{NINE_ROUTER_PORT}"
NINE_ROUTER_PM2_NAME = "9router"
NINE_ROUTER_API_KEY = os.environ.get("NINE_ROUTER_API_KEY", "YOUR_9ROUTER_API_KEY")
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "YOUR_OPENROUTER_API_KEY")

PRESET_ORDER = ["OpenRouter", "9Router Auto", "9Router Advanced", "Gemini Bifrost", "Codex", "Qwen (Free)"]
PRESETS = {
    "OpenRouter": {
        "env": {
            "ANTHROPIC_AUTH_TOKEN": OPENROUTER_API_KEY,
            "ANTHROPIC_BASE_URL": "https://openrouter.ai/api",
            "ANTHROPIC_MODEL": "openrouter/free",
            "ANTHROPIC_DEFAULT_OPUS_MODEL": "openrouter/free:online",
            "ANTHROPIC_DEFAULT_SONNET_MODEL": "openrouter/free",
            "ANTHROPIC_DEFAULT_HAIKU_MODEL": "openrouter/free",
            "CLAUDE_CODE_SUBAGENT_MODEL": "openrouter/free",
            "ENABLE_EXPERIMENTAL_MCP_CLI": "true",
        }
    },
    "9Router Auto": {
        "env": {
            "ANTHROPIC_AUTH_TOKEN": NINE_ROUTER_API_KEY,
            "ANTHROPIC_BASE_URL": "http://localhost:20128/v1",
            "ANTHROPIC_MODEL": "free-forever",
            "ANTHROPIC_DEFAULT_OPUS_MODEL": None,
            "ANTHROPIC_DEFAULT_OPUS_MODEL_NAME": None,
            "ANTHROPIC_DEFAULT_OPUS_MODEL_DESCRIPTION": None,
            "ANTHROPIC_DEFAULT_OPUS_MODEL_SUPPORTED_CAPABILITIES": None,
            "ANTHROPIC_DEFAULT_SONNET_MODEL": None,
            "ANTHROPIC_DEFAULT_SONNET_MODEL_NAME": None,
            "ANTHROPIC_DEFAULT_SONNET_MODEL_DESCRIPTION": None,
            "ANTHROPIC_DEFAULT_SONNET_MODEL_SUPPORTED_CAPABILITIES": None,
            "ANTHROPIC_DEFAULT_HAIKU_MODEL": None,
            "ANTHROPIC_DEFAULT_HAIKU_MODEL_NAME": None,
            "ANTHROPIC_DEFAULT_HAIKU_MODEL_DESCRIPTION": None,
            "ANTHROPIC_DEFAULT_HAIKU_MODEL_SUPPORTED_CAPABILITIES": None,
            "ANTHROPIC_CUSTOM_MODEL_OPTION": "free-forever",
            "ANTHROPIC_CUSTOM_MODEL_OPTION_NAME": "9Router Auto",
            "ANTHROPIC_CUSTOM_MODEL_OPTION_DESCRIPTION": "9Router combo with automatic fallback across free and low-cost models",
            "ENABLE_EXPERIMENTAL_MCP_CLI": "true",
        },
        "settings_patch": {
            "model": "free-forever",
            "modelOverrides": {},
        },
    },
    "9Router Advanced": {
        "env": {
            "ANTHROPIC_AUTH_TOKEN": NINE_ROUTER_API_KEY,
            "ANTHROPIC_BASE_URL": "http://localhost:20128/v1",
            "ANTHROPIC_MODEL": "sonnet",
            "ANTHROPIC_DEFAULT_OPUS_MODEL": "cx/gpt-5.4",
            "ANTHROPIC_DEFAULT_OPUS_MODEL_NAME": "Codex via 9Router",
            "ANTHROPIC_DEFAULT_OPUS_MODEL_DESCRIPTION": "GPT-5.4 routed through 9Router",
            "ANTHROPIC_DEFAULT_OPUS_MODEL_SUPPORTED_CAPABILITIES": "effort,max_effort,thinking,adaptive_thinking,interleaved_thinking",
            "ANTHROPIC_DEFAULT_SONNET_MODEL": "gc/gemini-3-pro-preview",
            "ANTHROPIC_DEFAULT_SONNET_MODEL_NAME": "Gemini via 9Router",
            "ANTHROPIC_DEFAULT_SONNET_MODEL_DESCRIPTION": "Gemini 3 Pro routed through 9Router",
            "ANTHROPIC_DEFAULT_SONNET_MODEL_SUPPORTED_CAPABILITIES": "effort,max_effort,thinking,adaptive_thinking,interleaved_thinking",
            "ANTHROPIC_DEFAULT_HAIKU_MODEL": "qw/qwen3-coder-plus",
            "ANTHROPIC_DEFAULT_HAIKU_MODEL_NAME": "Qwen via 9Router",
            "ANTHROPIC_DEFAULT_HAIKU_MODEL_DESCRIPTION": "Qwen Coder Plus routed through 9Router",
            "ANTHROPIC_DEFAULT_HAIKU_MODEL_SUPPORTED_CAPABILITIES": "effort",
            "ANTHROPIC_CUSTOM_MODEL_OPTION": None,
            "ANTHROPIC_CUSTOM_MODEL_OPTION_NAME": None,
            "ANTHROPIC_CUSTOM_MODEL_OPTION_DESCRIPTION": None,
            "ENABLE_EXPERIMENTAL_MCP_CLI": "true",
        },
        "settings_patch": {
            "model": "sonnet",
            "modelOverrides": {
                "claude-sonnet-4-6": "gc/gemini-3-pro-preview",
                "claude-opus-4-6": "cx/gpt-5.4",
                "claude-haiku-4-5": "qw/qwen3-coder-plus",
                "claude-haiku-4-5-20251001": "qw/qwen3-coder-plus",
            },
        },
    },
    "Gemini Bifrost": {
        "provider": "gemini-cli",
        "env": {
            "ANTHROPIC_AUTH_TOKEN": NINE_ROUTER_API_KEY,
            "ANTHROPIC_BASE_URL": "http://localhost:20128/v1",
            "ANTHROPIC_MODEL": "gc/gemini-2.5-pro",
            "ANTHROPIC_DEFAULT_OPUS_MODEL": "gc/gemini-2.5-pro",
            "ANTHROPIC_DEFAULT_SONNET_MODEL": "gc/gemini-2.5-pro",
            "ANTHROPIC_DEFAULT_HAIKU_MODEL": "gc/gemini-2.5-flash",
            "CLAUDE_CODE_SUBAGENT_MODEL": "gc/gemini-2.5-flash",
            "ENABLE_EXPERIMENTAL_MCP_CLI": "true",
        }
    },
    "Codex": {
        "provider": "codex",
        "env": {
            "ANTHROPIC_AUTH_TOKEN": NINE_ROUTER_API_KEY,
            "ANTHROPIC_BASE_URL": "http://localhost:20128/v1",
            "ANTHROPIC_MODEL": "cx/gpt-5.4",
            "ANTHROPIC_DEFAULT_OPUS_MODEL": "cx/gpt-5.4",
            "ANTHROPIC_DEFAULT_SONNET_MODEL": "cx/gpt-5.4",
            "ANTHROPIC_DEFAULT_HAIKU_MODEL": "cx/gpt-5.1-codex-mini",
            "CLAUDE_CODE_SUBAGENT_MODEL": "cx/gpt-5.1-codex-mini",
            "ENABLE_EXPERIMENTAL_MCP_CLI": "true",
        }
    },
    "Qwen (Free)": {
        "env": {
            "ANTHROPIC_AUTH_TOKEN": NINE_ROUTER_API_KEY,
            "ANTHROPIC_BASE_URL": "http://localhost:20128/v1",
            "ANTHROPIC_MODEL": "qw/qwen3-coder-plus",
            "ANTHROPIC_DEFAULT_OPUS_MODEL": "qw/qwen3-coder-plus",
            "ANTHROPIC_DEFAULT_SONNET_MODEL": "qw/qwen3-coder-plus",
            "ANTHROPIC_DEFAULT_HAIKU_MODEL": "qw/qwen3-coder-plus",
            "CLAUDE_CODE_SUBAGENT_MODEL": "qw/qwen3-coder-plus",
            "ENABLE_EXPERIMENTAL_MCP_CLI": "true",
        }
    },
}


def run_command(args: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(args, cwd=str(cwd) if cwd else None, capture_output=True, text=True)


def load_json(path: Path, default: Any = None) -> Any:
    if not path.exists():
        return deepcopy(default)
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def load_settings(settings_path: Path = SETTINGS_PATH) -> dict[str, Any]:
    return load_json(settings_path, {})


def build_updated_settings(settings: dict[str, Any], replacement_env: dict[str, str]) -> dict[str, Any]:
    updated = deepcopy(settings)
    current_env = deepcopy(updated.get("env", {}))
    for key, value in deepcopy(replacement_env).items():
        if value is None:
            current_env.pop(key, None)
        else:
            current_env[key] = value
    if "CLAUDE_PLUGIN_ROOT" not in current_env and (Path.home() / ".claude" / "scripts" / "hooks" / "run-with-flags.js").exists():
        current_env["CLAUDE_PLUGIN_ROOT"] = str(Path.home() / ".claude")
    updated["env"] = current_env
    return updated


def backup_settings_file(settings_path: Path = SETTINGS_PATH, backups_dir: Path = BACKUPS_DIR) -> Path:
    backups_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = backups_dir / f"settings_{timestamp}.json"
    shutil.copy2(settings_path, backup_path)
    return backup_path


def write_settings(settings: dict[str, Any], settings_path: Path = SETTINGS_PATH) -> None:
    write_json(settings_path, settings)


def list_recent_backups(backups_dir: Path = BACKUPS_DIR, limit: int = 8) -> list[dict[str, Any]]:
    backups_dir.mkdir(parents=True, exist_ok=True)
    backups = []
    for path in backups_dir.glob("settings_*.json"):
        stat = path.stat()
        backups.append({"name": path.name, "path": str(path), "modified": int(stat.st_mtime)})
    backups.sort(key=lambda item: (item["modified"], item["name"]), reverse=True)
    return backups[:limit]


def get_accounts(directory: Path) -> list[str]:
    if not directory.exists():
        return []
    return sorted([entry.name for entry in directory.iterdir() if entry.is_dir()])


def read_codex_account(account_name: str | None = None) -> dict[str, Any] | None:
    path = CODEX_AUTH_PATH if not account_name else CODEX_ACCOUNTS_DIR / account_name / "auth.json"
    if not path.exists():
        return None
    data = load_json(path, {})
    tokens = data.get("tokens") or {}
    email = data.get("email") or data.get("account_email") or account_name
    return {
        "email": email,
        "access_token": tokens.get("access_token"),
        "refresh_token": tokens.get("refresh_token"),
        "id_token": tokens.get("id_token"),
        "account_id": tokens.get("account_id"),
        "path": str(path),
    }


def read_gemini_credentials(account_name: str | None = None) -> dict[str, Any] | None:
    path = GEMINI_CREDS_PATH if not account_name else GEMINI_ACCOUNTS_DIR / account_name / "credentials"
    if not path.exists():
        return None
    try:
        data = load_json(path, {})
    except json.JSONDecodeError:
        return None
    email = account_name
    if not email:
        info = load_json(GEMINI_ACCOUNTS_FILE, {})
        email = info.get("active")
    return {
        "email": email,
        "access_token": data.get("access_token"),
        "refresh_token": data.get("refresh_token"),
        "id_token": data.get("id_token"),
        "expiry_date": data.get("expiry_date"),
        "scope": data.get("scope"),
        "token_type": data.get("token_type"),
        "path": str(path),
    }


def get_active_account(preset_name: str) -> str | None:
    if preset_name == "Codex":
        current = read_codex_account()
        if not current:
            return None
        if current.get("email"):
            return current["email"]
        current_tokens = (
            current.get("access_token"),
            current.get("refresh_token"),
            current.get("id_token"),
            current.get("account_id"),
        )
        for name in get_accounts(CODEX_ACCOUNTS_DIR):
            candidate = read_codex_account(name)
            if not candidate:
                continue
            candidate_tokens = (
                candidate.get("access_token"),
                candidate.get("refresh_token"),
                candidate.get("id_token"),
                candidate.get("account_id"),
            )
            if candidate_tokens == current_tokens:
                return name
        accounts = get_accounts(CODEX_ACCOUNTS_DIR)
        return accounts[0] if len(accounts) == 1 else None
    if preset_name == "Gemini Bifrost":
        info = load_json(GEMINI_ACCOUNTS_FILE, {})
        return info.get("active")
    return None


def rotate_account(preset_name: str) -> str | None:
    if preset_name == "Codex":
        accounts = get_accounts(CODEX_ACCOUNTS_DIR)
        current = get_active_account(preset_name)
        if not accounts:
            return None
        next_idx = (accounts.index(current) + 1) % len(accounts) if current in accounts else 0
        next_acc = accounts[next_idx]
        src = CODEX_ACCOUNTS_DIR / next_acc / "auth.json"
        if src.exists():
            shutil.copy2(src, CODEX_AUTH_PATH)
            return next_acc
        return None
    if preset_name == "Gemini Bifrost":
        accounts = [name for name in get_accounts(GEMINI_ACCOUNTS_DIR) if read_gemini_credentials(name)]
        current = get_active_account(preset_name)
        if not accounts:
            return None
        next_idx = (accounts.index(current) + 1) % len(accounts) if current in accounts else 0
        next_acc = accounts[next_idx]
        info = load_json(GEMINI_ACCOUNTS_FILE, {"active": next_acc, "old": []})
        info["active"] = next_acc
        write_json(GEMINI_ACCOUNTS_FILE, info)
        src = GEMINI_ACCOUNTS_DIR / next_acc / "credentials"
        if src.exists():
            shutil.copy2(src, GEMINI_CREDS_PATH)
            return next_acc
    return None


def is_preset_configured(preset_name: str, preset: dict[str, Any]) -> bool:
    if preset_name == "Codex":
        return bool(get_accounts(CODEX_ACCOUNTS_DIR))
    if preset_name == "Gemini Bifrost":
        return bool([name for name in get_accounts(GEMINI_ACCOUNTS_DIR) if read_gemini_credentials(name)])
    return bool(preset["env"].get("ANTHROPIC_BASE_URL", "").strip())


def detect_active_preset(env: dict[str, str], settings: dict[str, Any] | None = None) -> str:
    base_url = (env or {}).get("ANTHROPIC_BASE_URL", "")
    if not base_url:
        return "Custom/Unknown"
    if PRESETS["9Router Advanced"]["env"].get("ANTHROPIC_BASE_URL") == base_url:
        model_name = env.get("ANTHROPIC_MODEL", "")
        custom_model = env.get("ANTHROPIC_CUSTOM_MODEL_OPTION", "")
        selected_model = (settings or {}).get("model", "")
        if model_name == "free-forever" or selected_model == "free-forever" or custom_model == "free-forever" and not env.get("ANTHROPIC_DEFAULT_SONNET_MODEL"):
            return "9Router Auto"
        if model_name == "sonnet" or selected_model == "sonnet":
            return "9Router Advanced"
    for name in PRESET_ORDER:
        preset = PRESETS[name]
        if not is_preset_configured(name, preset):
            continue
        if preset["env"].get("ANTHROPIC_BASE_URL") == base_url:
            model_name = env.get("ANTHROPIC_MODEL", "")
            if name == "Codex" and "cx/" in model_name:
                return "Codex"
            if name == "Gemini Bifrost" and "gc/" in model_name:
                return "Gemini Bifrost"
            if name == "OpenRouter":
                return "OpenRouter"
    for name in PRESET_ORDER:
        if PRESETS[name]["env"].get("ANTHROPIC_BASE_URL") == base_url:
            return name
    return "Custom/Unknown"


def is_port_open(host: str, port: int, timeout: float = 0.5) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        return sock.connect_ex((host, port)) == 0


def get_router_status() -> dict[str, Any]:
    pm2_result = run_command(["pm2", "jlist"])
    pm2_entries = []
    if pm2_result.returncode == 0 and pm2_result.stdout.strip():
        try:
            pm2_entries = json.loads(pm2_result.stdout)
        except json.JSONDecodeError:
            pm2_entries = []
    matching_entries = [item for item in pm2_entries if item.get("name") == NINE_ROUTER_PM2_NAME]
    pm2_entry = next((item for item in matching_entries if item.get("pm2_env", {}).get("status") == "online"), None)
    if not pm2_entry and matching_entries:
        pm2_entry = matching_entries[-1]
    is_online = bool(pm2_entry and pm2_entry.get("pm2_env", {}).get("status") == "online")
    pid = pm2_entry.get("pid") if pm2_entry else None
    api_ready = is_port_open("127.0.0.1", NINE_ROUTER_PORT)
    return {
        "pm2_online": is_online,
        "pm2_pid": pid,
        "api_ready": api_ready,
        "dashboard_url": f"{NINE_ROUTER_BASE_URL}/login",
        "api_url": f"{NINE_ROUTER_BASE_URL}/v1/models",
    }


def start_router() -> dict[str, Any]:
    if get_router_status()["pm2_online"]:
        return {"ok": True, "message": "9router is already running."}
    result = run_command(["pm2", "start", "npm", "--name", NINE_ROUTER_PM2_NAME, "--", "run", "dev"], cwd=NINE_ROUTER_DIR)
    if result.returncode == 0:
        return {"ok": True, "message": "Started 9router."}
    return {"ok": False, "message": result.stderr.strip() or result.stdout.strip() or "Failed to start 9router."}


def stop_router() -> dict[str, Any]:
    result = run_command(["pm2", "stop", NINE_ROUTER_PM2_NAME])
    if result.returncode == 0:
        return {"ok": True, "message": "Stopped 9router."}
    return {"ok": False, "message": result.stderr.strip() or result.stdout.strip() or "Failed to stop 9router."}


def restart_router() -> dict[str, Any]:
    result = run_command(["pm2", "restart", NINE_ROUTER_PM2_NAME])
    if result.returncode == 0:
        return {"ok": True, "message": "Restarted 9router."}
    return {"ok": False, "message": result.stderr.strip() or result.stdout.strip() or "Failed to restart 9router."}


def get_router_password_info() -> dict[str, Any]:
    initial_password = "change-me"
    if NINE_ROUTER_ENV_PATH.exists():
        for line in NINE_ROUTER_ENV_PATH.read_text(encoding="utf-8").splitlines():
            if line.startswith("INITIAL_PASSWORD="):
                initial_password = line.split("=", 1)[1].strip()
                break
    db = load_json(NINE_ROUTER_DB_PATH, {"settings": {}})
    settings = db.get("settings") or {}
    require_login = settings.get("requireLogin", True)
    has_stored_password = bool(settings.get("password"))
    return {
        "require_login": require_login,
        "has_stored_password": has_stored_password,
        "initial_password": None if has_stored_password else initial_password,
    }


def load_router_db() -> dict[str, Any]:
    default = {
        "providerConnections": [],
        "providerNodes": [],
        "proxyPools": [],
        "modelAliases": {},
        "combos": [],
        "apiKeys": [],
        "settings": {},
        "pricing": {},
        "mitmAlias": {},
    }
    data = load_json(NINE_ROUTER_DB_PATH, default)
    for key, value in default.items():
        data.setdefault(key, deepcopy(value))
    return data


def sync_accounts_to_router() -> dict[str, Any]:
    db = load_router_db()
    now = datetime.utcnow().isoformat() + "Z"
    codex_accounts = []
    for name in get_accounts(CODEX_ACCOUNTS_DIR):
        acct = read_codex_account(name)
        if acct and acct.get("access_token"):
            codex_accounts.append(acct)
    gemini_accounts = []
    for name in get_accounts(GEMINI_ACCOUNTS_DIR):
        acct = read_gemini_credentials(name)
        if acct and acct.get("access_token"):
            gemini_accounts.append(acct)

    def upsert(provider: str, account: dict[str, Any], priority: int, default_model: str) -> None:
        email = account.get("email") or f"{provider}-{priority}"
        existing = next(
            (
                conn
                for conn in db["providerConnections"]
                if conn.get("provider") == provider and conn.get("authType") == "oauth" and conn.get("email") == email
            ),
            None,
        )
        payload = {
            "provider": provider,
            "authType": "oauth",
            "name": email,
            "email": email,
            "priority": priority,
            "enabled": True,
            "isActive": True,
            "updatedAt": now,
            "defaultModel": default_model,
            "accessToken": account.get("access_token"),
            "refreshToken": account.get("refresh_token"),
            "idToken": account.get("id_token"),
            "tokenType": account.get("token_type"),
            "expiresAt": account.get("expiry_date"),
        }
        if existing:
            existing.update({k: v for k, v in payload.items() if v is not None})
        else:
            payload["id"] = f"{provider}-local-{email}"
            payload["createdAt"] = now
            db["providerConnections"].append({k: v for k, v in payload.items() if v is not None})

    for index, account in enumerate(codex_accounts, start=1):
        upsert("codex", account, index, "gpt-5.4")
    for index, account in enumerate(gemini_accounts, start=1):
        upsert("gemini-cli", account, index, "gemini-2.5-pro")

    write_json(NINE_ROUTER_DB_PATH, db)
    return {"ok": True, "message": f"Synced {len(codex_accounts)} Codex and {len(gemini_accounts)} Gemini accounts to 9router."}


def build_router_state() -> dict[str, Any]:
    status = get_router_status()
    password_info = get_router_password_info()
    return {**status, **password_info}


def build_accounts_state() -> dict[str, Any]:
    codex_accounts = get_accounts(CODEX_ACCOUNTS_DIR)
    gemini_accounts = [name for name in get_accounts(GEMINI_ACCOUNTS_DIR) if read_gemini_credentials(name)]
    db = load_router_db()
    router_codex_accounts = sorted(
        [
            conn.get("name") or conn.get("email") or "Unnamed"
            for conn in db.get("providerConnections", [])
            if conn.get("provider") == "codex"
        ]
    )
    router_gemini_accounts = sorted(
        [
            conn.get("name") or conn.get("email") or "Unnamed"
            for conn in db.get("providerConnections", [])
            if conn.get("provider") == "gemini-cli"
        ]
    )
    return {
        "codex_accounts": codex_accounts,
        "gemini_accounts": gemini_accounts,
        "router_codex_accounts": router_codex_accounts,
        "router_gemini_accounts": router_gemini_accounts,
        "active_codex_account": get_active_account("Codex"),
        "active_gemini_account": get_active_account("Gemini Bifrost"),
    }


def build_preset_state(active_preset: str) -> list[dict[str, Any]]:
    accounts = build_accounts_state()
    presets = []
    for name in PRESET_ORDER:
        preset = PRESETS[name]
        configured = is_preset_configured(name, preset)
        account = None
        if name == "Codex":
            account = accounts["active_codex_account"]
        elif name == "Gemini Bifrost":
            account = accounts["active_gemini_account"]
        presets.append({"name": name, "configured": configured, "active": name == active_preset, "account": account})
    return presets


def build_state() -> dict[str, Any]:
    settings = load_settings()
    active_preset = detect_active_preset(settings.get("env", {}), settings)
    return {
        "active_preset": active_preset,
        "presets": build_preset_state(active_preset),
        "recent_backups": list_recent_backups(),
        "router": build_router_state(),
        "accounts": build_accounts_state(),
    }


def switch_to_preset(preset_name: str) -> dict[str, Any]:
    if preset_name not in PRESETS:
        raise ValueError("Unknown preset")
    preset = PRESETS[preset_name]
    if not is_preset_configured(preset_name, preset):
        raise ValueError(f"{preset_name} is not configured yet")
    settings = load_settings()
    backup_settings_file()
    updated = build_updated_settings(settings, preset["env"])
    if "settings_patch" in preset:
        for key, value in preset["settings_patch"].items():
            updated[key] = deepcopy(value)
    elif "model" in updated:
        updated.pop("model", None)
        updated.pop("modelOverrides", None)
    write_settings(updated)
    return {"message": f"Switched to {preset_name} successfully! Restart Claude Code.", "state": build_state()}
