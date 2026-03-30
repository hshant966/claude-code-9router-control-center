import importlib.util
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent
MODULE_PATH = REPO_ROOT / "desktop" / "claude-config-switcher.py"
SPEC = importlib.util.spec_from_file_location("claude_config_switcher", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ConfigSwitcherTests(unittest.TestCase):
    def test_module_exports_shared_helpers(self):
        self.assertTrue(callable(MODULE.detect_active_preset))
        self.assertTrue(callable(MODULE.build_updated_settings))

    def test_detect_active_preset_uses_base_url(self):
        env = {"ANTHROPIC_BASE_URL": "https://openrouter.ai/api"}
        self.assertEqual(MODULE.detect_active_preset(env), "OpenRouter")

    def test_detect_active_preset_supports_router_advanced_mode(self):
        env = {"ANTHROPIC_BASE_URL": "http://localhost:20128/v1"}
        self.assertEqual(MODULE.detect_active_preset(env, {"model": "sonnet"}), "9Router Advanced")

    def test_detect_active_preset_supports_router_auto_mode(self):
        env = {"ANTHROPIC_BASE_URL": "http://localhost:20128/v1", "ANTHROPIC_MODEL": "free-forever"}
        self.assertEqual(MODULE.detect_active_preset(env, {"model": "free-forever"}), "9Router Auto")

    def test_build_updated_settings_preserves_unrelated_env(self):
        original = {
            "env": {"ANTHROPIC_BASE_URL": "https://old.example", "CLAUDE_PLUGIN_ROOT": "/tmp/plugin"},
            "model": "sonnet[1m]",
            "skipDangerousModePermissionPrompt": True,
            "statusLine": {
                "type": "command",
                "command": "bash /home/pranav/.claude/statusline-command.sh",
            },
            "extra": {"keep": True},
        }
        replacement_env = {"ANTHROPIC_BASE_URL": "https://openrouter.ai/api"}
        updated = MODULE.build_updated_settings(original, replacement_env)

        self.assertEqual(updated["env"]["ANTHROPIC_BASE_URL"], replacement_env["ANTHROPIC_BASE_URL"])
        self.assertEqual(updated["env"]["CLAUDE_PLUGIN_ROOT"], "/tmp/plugin")
        self.assertEqual(updated["model"], original["model"])
        self.assertEqual(updated["statusLine"], original["statusLine"])
        self.assertEqual(updated["extra"], original["extra"])


if __name__ == "__main__":
    unittest.main()
