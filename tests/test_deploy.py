"""Tests voor deploy.py en de dunne bash/fish wrappers."""

import datetime
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
DEPLOY_PY = REPO_ROOT / "deploy.py"
DEPLOY_SH = REPO_ROOT / "deploy.sh"
DEPLOY_FISH = REPO_ROOT / "deploy.fish"

EXPECTED_AGENTS = sorted(p.name for p in (REPO_ROOT / "agents").glob("*.md"))
EXPECTED_COMMANDS = sorted(p.name for p in (REPO_ROOT / "commands").glob("*.md"))
EXPECTED_SKILLS = sorted(p.name for p in (REPO_ROOT / "skills").iterdir() if p.is_dir())
EXPECTED_PLUGINS = sorted(p.name for p in (REPO_ROOT / "plugins").iterdir() if p.is_dir())


def tree_snapshot(root: pathlib.Path) -> dict[str, bytes]:
    """Map van relatief pad naar bytes voor elk bestand onder root."""
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


class DeployTestCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="deploy-test-")
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        self.home = self.root / "home"
        self.xdg = self.root / "xdg"
        self.config = self.root / "config"
        for directory in (self.home, self.xdg, self.config):
            directory.mkdir()
        self.env = dict(
            os.environ,
            HOME=str(self.home),
            XDG_CONFIG_HOME=str(self.xdg),
            OPENCODE_CONFIG_DIR=str(self.config),
        )
        self.manifest_path = self.config / ".agentic-setup-manifest.json"
        self.ruff_target = self.xdg / "ruff" / "ruff.toml"
        self.lintr_target = self.home / ".lintr"

    def run_deploy(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(DEPLOY_PY)],
            env=self.env,
            capture_output=True,
            text=True,
        )

    def env_for(self, base: pathlib.Path) -> dict[str, str]:
        home = base / "home"
        xdg = base / "xdg"
        config = base / "config"
        for directory in (home, xdg, config):
            directory.mkdir(parents=True, exist_ok=True)
        return dict(
            os.environ,
            HOME=str(home),
            XDG_CONFIG_HOME=str(xdg),
            OPENCODE_CONFIG_DIR=str(config),
        )


class FreshDeployTest(DeployTestCase):
    def test_fresh_deploy_installs_expected_tree_and_counts(self):
        result = self.run_deploy()
        self.assertEqual(result.returncode, 0, result.stderr)

        self.assertEqual(
            (self.config / "AGENTS.md").read_bytes(),
            (REPO_ROOT / "global" / "AGENTS.md").read_bytes(),
        )
        self.assertEqual(
            sorted(p.name for p in (self.config / "agents").glob("*.md")),
            EXPECTED_AGENTS,
        )
        for name in EXPECTED_AGENTS:
            self.assertEqual(
                (self.config / "agents" / name).read_bytes(),
                (REPO_ROOT / "agents" / name).read_bytes(),
            )
        self.assertEqual(
            sorted(p.name for p in (self.config / "commands").glob("*.md")),
            EXPECTED_COMMANDS,
        )
        self.assertEqual(
            sorted(p.name for p in (self.config / "skills").iterdir() if p.is_dir()),
            EXPECTED_SKILLS,
        )
        self.assertEqual(
            tree_snapshot(self.config / "skills"),
            tree_snapshot(REPO_ROOT / "skills"),
        )
        for name in EXPECTED_PLUGINS:
            self.assertEqual(
                tree_snapshot(self.config / "plugins" / name),
                tree_snapshot(REPO_ROOT / "plugins" / name),
            )
        self.assertTrue((self.config / "plans").is_dir())
        self.assertEqual(
            self.lintr_target.read_bytes(),
            (REPO_ROOT / "lint" / ".lintr").read_bytes(),
        )
        self.assertEqual(
            self.ruff_target.read_bytes(),
            (REPO_ROOT / "lint" / "ruff.toml").read_bytes(),
        )

        manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(
            manifest,
            {
                "agents": EXPECTED_AGENTS,
                "commands": EXPECTED_COMMANDS,
                "skills": EXPECTED_SKILLS,
                "plugins": EXPECTED_PLUGINS,
            },
        )

        for key, names in (
            ("agents", EXPECTED_AGENTS),
            ("commands", EXPECTED_COMMANDS),
            ("skills", EXPECTED_SKILLS),
            ("plugins", EXPECTED_PLUGINS),
        ):
            self.assertIn(f"  {key}: {len(names)}\n", result.stdout)
        self.assertIn("  lint configs (2) -> ", result.stdout)


class ManifestCleanupTest(DeployTestCase):
    def test_stale_manifest_entry_removed_user_items_and_siblings_preserved(self):
        self.assertEqual(self.run_deploy().returncode, 0)

        manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        manifest["agents"].append("old-agent.md")
        self.manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        stale_agent = self.config / "agents" / "old-agent.md"
        stale_agent.write_text("verouderd\n", encoding="utf-8")

        user_agent = self.config / "agents" / "user-agent.md"
        user_agent.write_text("van de gebruiker\n", encoding="utf-8")
        user_skill = self.config / "skills" / "user-skill"
        user_skill.mkdir()
        user_skill_file = user_skill / "SKILL.md"
        user_skill_file.write_text("van de gebruiker\n", encoding="utf-8")
        sibling_plugin = self.config / "plugins" / "topic-compaction"
        sibling_plugin.mkdir()
        sibling_file = sibling_plugin / "plugin.ts"
        sibling_file.write_text("sibling\n", encoding="utf-8")

        result = self.run_deploy()
        self.assertEqual(result.returncode, 0, result.stderr)

        self.assertFalse(stale_agent.exists())
        self.assertEqual(user_agent.read_text(encoding="utf-8"), "van de gebruiker\n")
        self.assertEqual(user_skill_file.read_text(encoding="utf-8"), "van de gebruiker\n")
        self.assertEqual(sibling_file.read_text(encoding="utf-8"), "sibling\n")
        for name in EXPECTED_AGENTS:
            self.assertTrue((self.config / "agents" / name).is_file())
        updated = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        self.assertNotIn("old-agent.md", updated["agents"])


class LinterBackupTest(DeployTestCase):
    def test_backup_created_once_and_not_overwritten_same_day(self):
        self.lintr_target.write_text("oud lintr\n", encoding="utf-8")
        self.ruff_target.parent.mkdir(parents=True)
        self.ruff_target.write_text("oude ruff\n", encoding="utf-8")

        self.assertEqual(self.run_deploy().returncode, 0)
        stamp = datetime.date.today().strftime("%Y%m%d")
        lintr_backup = self.home / f".lintr.bak-{stamp}"
        ruff_backup = self.xdg / "ruff" / f"ruff.toml.bak-{stamp}"
        self.assertEqual(lintr_backup.read_text(encoding="utf-8"), "oud lintr\n")
        self.assertEqual(ruff_backup.read_text(encoding="utf-8"), "oude ruff\n")
        self.assertEqual(
            self.lintr_target.read_bytes(),
            (REPO_ROOT / "lint" / ".lintr").read_bytes(),
        )
        self.assertEqual(
            self.ruff_target.read_bytes(),
            (REPO_ROOT / "lint" / "ruff.toml").read_bytes(),
        )

        self.lintr_target.write_text("tweede oude lintr\n", encoding="utf-8")
        self.ruff_target.write_text("tweede oude ruff\n", encoding="utf-8")
        self.assertEqual(self.run_deploy().returncode, 0)

        self.assertEqual(lintr_backup.read_text(encoding="utf-8"), "oud lintr\n")
        self.assertEqual(ruff_backup.read_text(encoding="utf-8"), "oude ruff\n")
        self.assertEqual(len(list(self.home.glob(".lintr.bak-*"))), 1)
        self.assertEqual(len(list((self.xdg / "ruff").glob("ruff.toml.bak-*"))), 1)


class IdempotentDeployTest(DeployTestCase):
    def test_second_deploy_leaves_identical_tree(self):
        self.assertEqual(self.run_deploy().returncode, 0)
        first_snapshot = tree_snapshot(self.root)

        result = self.run_deploy()
        self.assertEqual(result.returncode, 0, result.stderr)

        self.assertEqual(tree_snapshot(self.root), first_snapshot)
        self.assertEqual(list(self.root.rglob("*.bak-*")), [])


class PluginCleanSyncTest(DeployTestCase):
    def test_stale_plugin_file_removed_and_sibling_kept(self):
        self.assertEqual(self.run_deploy().returncode, 0)
        stale_file = self.config / "plugins" / "worktree-overview" / "stale-file.ts"
        stale_file.write_text("stale\n", encoding="utf-8")
        sibling = self.config / "plugins" / "topic-compaction"
        sibling.mkdir()
        sibling_file = sibling / "plugin.ts"
        sibling_file.write_text("sibling\n", encoding="utf-8")

        result = self.run_deploy()
        self.assertEqual(result.returncode, 0, result.stderr)

        self.assertFalse(stale_file.exists())
        self.assertEqual(sibling_file.read_text(encoding="utf-8"), "sibling\n")
        self.assertEqual(
            tree_snapshot(self.config / "plugins" / "worktree-overview"),
            tree_snapshot(REPO_ROOT / "plugins" / "worktree-overview"),
        )


class WrapperParityTest(DeployTestCase):
    @unittest.skipUnless(shutil.which("fish"), "fish is not installed")
    def test_bash_and_fish_wrappers_produce_identical_trees(self):
        bash_root = self.root / "bash-target"
        fish_root = self.root / "fish-target"

        bash_run = subprocess.run(
            [str(DEPLOY_SH)],
            env=self.env_for(bash_root),
            capture_output=True,
            text=True,
        )
        self.assertEqual(bash_run.returncode, 0, bash_run.stderr)
        fish_run = subprocess.run(
            [str(DEPLOY_FISH)],
            env=self.env_for(fish_root),
            capture_output=True,
            text=True,
        )
        self.assertEqual(fish_run.returncode, 0, fish_run.stderr)

        bash_tree = tree_snapshot(bash_root)
        # fish schrijft zelf xdg/fish/config.fish; dat hoort niet bij de deploy.
        fish_tree = {
            path: data
            for path, data in tree_snapshot(fish_root).items()
            if not path.startswith("xdg/fish/")
        }
        self.assertEqual(bash_tree, fish_tree)


class OpencodeConfigMergeTest(DeployTestCase):
    def read_config(self, name="opencode.json"):
        return json.loads((self.config / name).read_text(encoding="utf-8"))

    def test_fresh_deploy_creates_config_with_model_and_plugin_entries(self):
        self.assertEqual(self.run_deploy().returncode, 0)
        config = self.read_config()
        self.assertEqual(config["model"], "opencode-go/glm-5.3-flash")
        for name in EXPECTED_PLUGINS:
            self.assertIn(f"./plugins/{name}", config["plugins"])

    def test_existing_config_keys_preserved_and_backup_made(self):
        existing = {
            "$schema": "https://opencode.ai/config.json",
            "model": "SSPCloud LLM/qwen3-8-27b",
            "provider": {"SSPCloud LLM": {"models": {"qwen3-8-27b": {}}}},
        }
        target = self.config / "opencode.jsonc"
        target.write_text(json.dumps(existing, indent=2) + "\n", encoding="utf-8")

        self.assertEqual(self.run_deploy().returncode, 0)

        config = self.read_config("opencode.jsonc")
        self.assertEqual(config["model"], "opencode-go/glm-5.3-flash")
        self.assertEqual(config["provider"], existing["provider"])
        backups = sorted(self.config.glob("opencode.jsonc.bak-*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(json.loads(backups[0].read_text(encoding="utf-8")), existing)

    def test_stale_plugin_entry_removed_foreign_entry_kept(self):
        self.assertEqual(self.run_deploy().returncode, 0)
        config_path = self.config / "opencode.json"
        config = json.loads(config_path.read_text(encoding="utf-8"))
        config["plugins"] += ["./plugins/gone-plugin", "someone-else-plugin"]
        config_path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
        manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        manifest["plugins"].append("gone-plugin")
        self.manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

        self.assertEqual(self.run_deploy().returncode, 0)

        config = self.read_config()
        self.assertNotIn("./plugins/gone-plugin", config["plugins"])
        self.assertIn("someone-else-plugin", config["plugins"])
        for name in EXPECTED_PLUGINS:
            self.assertIn(f"./plugins/{name}", config["plugins"])


if __name__ == "__main__":
    unittest.main()
