"""Tests voor scripts/apply_policies.py en de static policy-invarianten."""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "apply_policies.py"
FRAGMENT = REPO_ROOT / "config" / "policies.fragment.json"
DUMMY_SECRET = "sk-dummy-not-a-secret"
RISKY_PREFIXES = (
    "rm",
    "rmdir",
    "dd",
    "sudo",
    "git push",
    "git reset",
    "git rebase",
    "git checkout",
    "bash -c",
    "sh -c",
)


class PoliciesScriptTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="policies-test-")
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        self.target = self.root / "opencode.json"
        self.fragment = json.loads(FRAGMENT.read_text(encoding="utf-8"))

    def sample_config(self) -> dict:
        """Kleine synthetische opencode.json zonder echte waarden."""
        return {
            "providers": {"opencode-go": {"apiKey": DUMMY_SECRET}},
            "models": {"title": "opencode-go/deepseek-v4.1-flash"},
            "model": "opencode-go/glm-5.3-flash",
            "experimental": {"subagent_depth": 2},
            "compaction": {"threshold": "80%"},
            "share": "manual",
            "autoupdate": False,
        }

    def write_config(self, data: dict) -> bytes:
        self.target.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        return self.target.read_bytes()

    def run_script(self, *extra: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--file", str(self.target), *extra],
            capture_output=True,
            text=True,
        )

    def backups(self) -> list[pathlib.Path]:
        return sorted(self.root.glob("opencode.json.bak-*"))

    def test_merge_preserves_all_other_top_level_keys(self):
        original = self.sample_config()
        original["policies"] = [
            {"action": "tool.use", "resource": "shell:ls *", "effect": "allow"}
        ]
        self.write_config(original)

        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)

        merged = json.loads(self.target.read_text(encoding="utf-8"))
        for key in ("providers", "models", "model", "experimental", "compaction", "share"):
            self.assertEqual(merged[key], original[key])
        self.assertIs(merged["autoupdate"], False)
        self.assertEqual(
            merged["policies"][0],
            {"action": "tool.use", "resource": "shell:ls *", "effect": "allow"},
        )
        self.assertEqual(merged["policies"][1:], self.fragment)
        self.assertNotIn(DUMMY_SECRET, result.stdout + result.stderr)

    def test_second_run_is_idempotent(self):
        self.write_config(self.sample_config())
        first = self.run_script()
        self.assertEqual(first.returncode, 0, first.stderr)
        after_first = self.target.read_bytes()
        first_backups = self.backups()

        second = self.run_script()
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(self.target.read_bytes(), after_first)
        self.assertEqual(self.backups(), first_backups)
        self.assertIn("added 0, replaced 0", second.stdout)

    def test_dry_run_writes_nothing(self):
        original_bytes = self.write_config(self.sample_config())

        result = self.run_script("--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Dry run", result.stdout)
        self.assertEqual(self.target.read_bytes(), original_bytes)
        self.assertEqual(self.backups(), [])

    def test_backup_created_before_modifying(self):
        original_bytes = self.write_config(self.sample_config())

        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        backups = self.backups()
        self.assertEqual(len(backups), 1)
        self.assertRegex(backups[0].name, r"^opencode\.json\.bak-\d{8}-\d{6}$")
        self.assertEqual(backups[0].read_bytes(), original_bytes)
        self.assertNotEqual(self.target.read_bytes(), original_bytes)

    def test_replaces_existing_matching_policy(self):
        original = self.sample_config()
        original["policies"] = [
            {"action": "tool.use", "resource": "read:*.env", "effect": "allow"},
            {"action": "tool.use", "resource": "shell:ls *", "effect": "allow"},
        ]
        self.write_config(original)

        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        merged = json.loads(self.target.read_text(encoding="utf-8"))
        env_entries = [
            entry
            for entry in merged["policies"]
            if entry.get("resource") == "read:*.env"
        ]
        self.assertEqual(
            env_entries, [{"action": "tool.use", "resource": "read:*.env", "effect": "deny"}]
        )
        self.assertIn(
            {"action": "tool.use", "resource": "shell:ls *", "effect": "allow"},
            merged["policies"],
        )
        self.assertIn("replaced 1", result.stdout)


class PolicyFragmentInvariantTest(unittest.TestCase):
    def setUp(self):
        self.fragment = json.loads(FRAGMENT.read_text(encoding="utf-8"))

    def tool_use_index(self, resource: str) -> int:
        for index, entry in enumerate(self.fragment):
            if entry["action"] == "tool.use" and entry["resource"] == resource:
                return index
        raise AssertionError(f"tool.use entry voor {resource!r} ontbreekt")

    def test_env_denies_precede_env_example_allow(self):
        env_deny = self.tool_use_index("read:*.env")
        env_any_deny = self.tool_use_index("read:*.env.*")
        example_allow = self.tool_use_index("read:*.env.example")
        self.assertEqual(self.fragment[env_deny]["effect"], "deny")
        self.assertEqual(self.fragment[env_any_deny]["effect"], "deny")
        self.assertEqual(self.fragment[example_allow]["effect"], "allow")
        self.assertLess(env_deny, example_allow)
        self.assertLess(env_any_deny, example_allow)

    def test_no_blanket_wildcard_action(self):
        self.assertTrue(all(entry["action"] != "*" for entry in self.fragment))

    def test_risky_prefix_save_denies_present(self):
        resources = {
            entry["resource"]
            for entry in self.fragment
            if entry["action"] == "experimental.permission.save" and entry["effect"] == "deny"
        }
        for prefix in RISKY_PREFIXES:
            self.assertIn(f"shell:{prefix} *", resources)


if __name__ == "__main__":
    unittest.main()
