import importlib.util
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent
MODULE_PATH = REPO_ROOT / "web" / "claude-config-switcher-web.py"
SPEC = importlib.util.spec_from_file_location("claude_config_switcher_web", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class WebSwitcherTests(unittest.TestCase):
    def test_page_template_has_router_panel(self):
        self.assertIn("Router and Account Control", MODULE.PAGE_TEMPLATE)

    def test_page_template_has_sync_action(self):
        self.assertIn('async function syncAccounts()', MODULE.PAGE_TEMPLATE)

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
            "statusLine": {
                "type": "command",
                "command": "bash /home/pranav/.claude/statusline-command.sh",
            },
            "extra": {"keep": True},
        }
        replacement = {"ANTHROPIC_BASE_URL": "https://openrouter.ai/api"}
        updated = MODULE.build_updated_settings(original, replacement)

        self.assertEqual(updated["env"]["ANTHROPIC_BASE_URL"], replacement["ANTHROPIC_BASE_URL"])
        self.assertEqual(updated["env"]["CLAUDE_PLUGIN_ROOT"], "/tmp/plugin")
        self.assertEqual(updated["model"], original["model"])
        self.assertEqual(updated["statusLine"], original["statusLine"])
        self.assertEqual(updated["extra"], original["extra"])

    def test_list_recent_backups_returns_newest_first(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            backups_dir = Path(tmp_dir)
            (backups_dir / "settings_20260329_111111.json").write_text("{}", encoding="utf-8")
            (backups_dir / "settings_20260329_222222.json").write_text("{}", encoding="utf-8")
            (backups_dir / "settings_20260329_000000.json").write_text("{}", encoding="utf-8")

            recent = MODULE.list_recent_backups(backups_dir, limit=2)

            self.assertEqual(
                [item["name"] for item in recent],
                ["settings_20260329_222222.json", "settings_20260329_111111.json"],
            )

    def test_page_template_has_immediate_switch_state_updater(self):
        self.assertIn("function applyLocalSwitchState(name)", MODULE.PAGE_TEMPLATE)

    def test_page_template_has_visible_switch_animation_helper(self):
        self.assertIn("function animateSwitchSelection(name)", MODULE.PAGE_TEMPLATE)


if __name__ == "__main__":
    unittest.main()
