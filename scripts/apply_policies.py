#!/usr/bin/env python3
"""Merge het canonieke policy-fragment idempotent in opencode.json."""

from __future__ import annotations

import argparse
import datetime
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
FRAGMENT_PATH = REPO_ROOT / "config" / "policies.fragment.json"


def resolve_target(override: str | None) -> Path:
    """Doelbestand: --file, dan $OPENCODE_CONFIG_DIR/opencode.json, dan ~/.config."""
    if override:
        return Path(override).expanduser()
    env_dir = os.environ.get("OPENCODE_CONFIG_DIR")
    if env_dir:
        return Path(env_dir).expanduser() / "opencode.json"
    return Path.home() / ".config" / "opencode" / "opencode.json"


def validate_fragment(fragment: Any) -> str | None:
    """Geef een foutmelding terug als het fragment niet de verwachte vorm heeft."""
    if not isinstance(fragment, list):
        return "fragment moet een JSON-array zijn"
    for index, entry in enumerate(fragment):
        if not isinstance(entry, dict):
            return f"fragment-entry {index} is geen object"
        for field in ("action", "resource", "effect"):
            if not isinstance(entry.get(field), str) or not entry[field]:
                return f"fragment-entry {index} mist string-veld '{field}'"
    return None


def policy_key(entry: Any) -> tuple[Any, Any] | None:
    """Deduplicatie-sleutel (action, resource) voor een policy-entry."""
    if not isinstance(entry, dict):
        return None
    return (entry.get("action"), entry.get("resource"))


def merge_policies(
    existing: list[Any], fragment: list[dict[str, str]]
) -> tuple[list[Any], int, int, int]:
    """Vervang matching (action, resource)-entries en houd de rest in volgorde."""
    fragment_keys = {policy_key(entry) for entry in fragment}
    existing_by_key: dict[tuple[Any, Any], list[Any]] = {}
    for entry in existing:
        key = policy_key(entry)
        if key is not None:
            existing_by_key.setdefault(key, []).append(entry)
    added = replaced = unchanged = 0
    for entry in fragment:
        matches = existing_by_key.get(policy_key(entry), [])
        if not matches:
            added += 1
        elif len(matches) == 1 and matches[0] == entry:
            unchanged += 1
        else:
            replaced += 1
    kept = [entry for entry in existing if policy_key(entry) not in fragment_keys]
    return kept + list(fragment), added, replaced, unchanged


def backup_target(target: Path) -> Path:
    """Kopieer target naar een .bak-YYYYMMDD-HHMMSS-bestand."""
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = target.with_name(f"{target.name}.bak-{stamp}")
    shutil.copy2(target, backup)
    return backup


def load_data(target: Path) -> dict[str, Any] | None:
    """Lees opencode.json; None betekent ontbrekend of ongeldig."""
    if not target.exists():
        return {}
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as error:
        print(f"Error: kan {target} niet lezen: {error}", file=sys.stderr)
        return None
    if not isinstance(data, dict):
        print(f"Error: {target} bevat geen JSON-object", file=sys.stderr)
        return None
    return data


def apply_policies(fragment_path: Path, target: Path, dry_run: bool) -> int:
    """Voer de merge uit en print alleen aantallen en paden (geen inhoud)."""
    try:
        fragment = json.loads(fragment_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        print(f"Error: kan fragment {fragment_path} niet lezen: {error}", file=sys.stderr)
        return 1
    fragment_error = validate_fragment(fragment)
    if fragment_error is not None:
        print(f"Error: {fragment_error}", file=sys.stderr)
        return 1
    data = load_data(target)
    if data is None:
        return 1
    existing = data.get("policies", [])
    if not isinstance(existing, list):
        print(f"Error: 'policies' in {target} is geen JSON-array", file=sys.stderr)
        return 1

    merged, added, replaced, unchanged = merge_policies(existing, fragment)
    if merged == existing:
        print(f"No changes for {target}: added 0, replaced 0, unchanged {unchanged}")
        return 0
    summary = f"added {added}, replaced {replaced}, unchanged {unchanged}"
    if dry_run:
        print(f"Dry run (no file written) for {target}: {summary}")
        return 0

    backup = backup_target(target) if target.exists() else None
    data["policies"] = merged
    target.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    backup_note = f", backup {backup.name}" if backup is not None else ""
    print(f"Merged policies into {target}: {summary}{backup_note}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Merge config/policies.fragment.json in een opencode.json."
    )
    parser.add_argument(
        "--file",
        default=None,
        help="Doel-opencode.json; overschrijft OPENCODE_CONFIG_DIR",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Toon de aantallen zonder het doelbestand te schrijven",
    )
    args = parser.parse_args(argv)
    return apply_policies(FRAGMENT_PATH, resolve_target(args.file), args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
