import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import control_center_core as core


class ControlCenterCoreTests(unittest.TestCase):
    def test_build_updated_settings_preserves_unrelated_env(self):
        original = {
            "env": {"ANTHROPIC_BASE_URL": "https://old.example", "CLAUDE_PLUGIN_ROOT": "/tmp/plugin"},
            "model": "sonnet[1m]",
            "extra": {"keep": True},
        }
        replacement = {"ANTHROPIC_BASE_URL": "https://new.example"}
        updated = core.build_updated_settings(original, replacement)
        self.assertEqual(updated["env"]["ANTHROPIC_BASE_URL"], replacement["ANTHROPIC_BASE_URL"])
        self.assertEqual(updated["env"]["CLAUDE_PLUGIN_ROOT"], "/tmp/plugin")
        self.assertEqual(updated["model"], original["model"])
        self.assertEqual(updated["extra"], original["extra"])

    def test_detect_active_preset_uses_router_model_prefix(self):
        env = {"ANTHROPIC_BASE_URL": "http://localhost:20128/v1", "ANTHROPIC_MODEL": "cx/gpt-5.4"}
        with patch.object(core, "is_preset_configured", return_value=True):
            self.assertEqual(core.detect_active_preset(env), "Codex")

    def test_detect_active_preset_supports_router_advanced_mode(self):
        env = {"ANTHROPIC_BASE_URL": "http://localhost:20128/v1"}
        with patch.object(core, "is_preset_configured", return_value=True):
            self.assertEqual(core.detect_active_preset(env, {"model": "sonnet"}), "9Router Advanced")

    def test_detect_active_preset_supports_router_auto_mode(self):
        env = {"ANTHROPIC_BASE_URL": "http://localhost:20128/v1", "ANTHROPIC_MODEL": "free-forever"}
        with patch.object(core, "is_preset_configured", return_value=True):
            self.assertEqual(core.detect_active_preset(env, {"model": "free-forever"}), "9Router Auto")

    def test_get_router_password_info_reads_env_password(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            env_path = Path(tmp_dir) / ".env"
            env_path.write_text("INITIAL_PASSWORD=secret-pass\n", encoding="utf-8")
            db_path = Path(tmp_dir) / "db.json"
            db_path.write_text(json.dumps({"settings": {"requireLogin": True}}), encoding="utf-8")
            with patch.object(core, "NINE_ROUTER_ENV_PATH", env_path), patch.object(core, "NINE_ROUTER_DB_PATH", db_path):
                info = core.get_router_password_info()
        self.assertTrue(info["require_login"])
        self.assertFalse(info["has_stored_password"])
        self.assertEqual(info["initial_password"], "secret-pass")

    def test_build_accounts_state_uses_discovered_accounts(self):
        with patch.object(core, "get_accounts", side_effect=[["a@example.com"], ["g@example.com"]]), patch.object(
            core, "read_gemini_credentials", return_value={"access_token": "x"}
        ), patch.object(core, "get_active_account", side_effect=["a@example.com", "g@example.com"]), patch.object(
            core,
            "load_router_db",
            return_value={
                "providerConnections": [
                    {"provider": "codex", "name": "a@example.com"},
                    {"provider": "codex", "name": "Account 2"},
                    {"provider": "gemini-cli", "name": "g@example.com"},
                ]
            },
        ):
            state = core.build_accounts_state()
        self.assertEqual(state["codex_accounts"], ["a@example.com"])
        self.assertEqual(state["gemini_accounts"], ["g@example.com"])
        self.assertEqual(state["router_codex_accounts"], ["Account 2", "a@example.com"])
        self.assertEqual(state["router_gemini_accounts"], ["g@example.com"])
        self.assertEqual(state["active_codex_account"], "a@example.com")
        self.assertEqual(state["active_gemini_account"], "g@example.com")


if __name__ == "__main__":
    unittest.main()
