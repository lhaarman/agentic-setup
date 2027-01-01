#!/usr/bin/env python3
"""Deploy de canonieke setup uit deze repo naar de OpenCode config dir."""

from __future__ import annotations

import argparse
import datetime
import json
import os
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
MANIFEST_NAME = ".agentic-setup-manifest.json"
MANIFEST_KEYS = ("agents", "commands", "skills", "plugins")
DEFAULT_MODEL = "opencode-go/glm-5.3-flash"
CONFIG_FILENAMES = ("opencode.jsonc", "opencode.json")


def home_dir() -> Path:
    """Home dir uit HOME (testbaar) met Path.home() als fallback."""
    home = os.environ.get("HOME")
    return Path(home) if home else Path.home()


def xdg_config_home() -> Path:
    """XDG config base: XDG_CONFIG_HOME of $HOME/.config."""
    xdg = os.environ.get("XDG_CONFIG_HOME")
    return Path(xdg) if xdg else home_dir() / ".config"


def resolve_config_dir(override: str | None) -> Path:
    """Config dir: --config-dir, dan OPENCODE_CONFIG_DIR, dan XDG."""
    if override:
        return Path(override).expanduser()
    env_dir = os.environ.get("OPENCODE_CONFIG_DIR")
    if env_dir:
        return Path(env_dir).expanduser()
    return xdg_config_home() / "opencode"


def deploy_files(source_dir: Path, target_dir: Path) -> list[str]:
    """Kopieer top-level *.md bestanden en geef de gedeployde namen terug."""
    target_dir.mkdir(parents=True, exist_ok=True)
    names = sorted(path.name for path in source_dir.glob("*.md") if path.is_file())
    for name in names:
        shutil.copy2(source_dir / name, target_dir / name)
    return names


def deploy_skills(source_dir: Path, target_dir: Path) -> list[str]:
    """Kopieer elke skill-dir recursief; waarschuw en sla over bij ontbrekende bron."""
    if not source_dir.is_dir():
        print(f"Warning: skills source directory missing: {source_dir}", file=sys.stderr)
        return []
    target_dir.mkdir(parents=True, exist_ok=True)
    names = sorted(path.name for path in source_dir.iterdir() if path.is_dir())
    for name in names:
        shutil.copytree(source_dir / name, target_dir / name, dirs_exist_ok=True)
    return names


def deploy_plugins(source_dir: Path, target_dir: Path) -> list[str]:
    """Clean sync per plugin: vervang alleen de target subdir van die plugin."""
    if not source_dir.is_dir():
        return []
    target_dir.mkdir(parents=True, exist_ok=True)
    names = sorted(path.name for path in source_dir.iterdir() if path.is_dir())
    for name in names:
        target_plugin = target_dir / name
        if target_plugin.exists():
            shutil.rmtree(target_plugin)
        shutil.copytree(source_dir / name, target_plugin)
    return names


def plugin_config_entry(name: str) -> str:
    """Config-entry voor een gedeployde plugin, relatief aan de config-dir."""
    return f"./plugins/{name}"


def resolve_config_file(config_dir: Path) -> Path:
    """Bestaande opencode.jsonc/opencode.json in de config-dir, anders nieuw opencode.json."""
    for filename in CONFIG_FILENAMES:
        candidate = config_dir / filename
        if candidate.exists():
            return candidate
    return config_dir / "opencode.json"


def merge_opencode_config(
    config_dir: Path,
    plugin_names: list[str],
    previous_plugins: list[str],
) -> tuple[Path, bool]:
    """Zet het default-model en registreer plugins in opencode.json(c).

    Providers, credentials en overige keys blijven onaangeroerd. Registraties
    van eerder gedeployde maar inmiddels verwijderde plugins worden gedropt;
    overige plugin-entries blijven staan. Bij een wijziging wordt eerst een
    .bak-YYYYMMDD-HHMMSS-kopie gemaakt. Ongeldige JSON (bv. JSONC-commentaar)
    wordt overgeslagen met een waarschuwing. Retourneert (pad, gewijzigd).
    """
    target = resolve_config_file(config_dir)
    if target.exists():
        try:
            data = json.loads(target.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as error:
            print(
                f"Warning: kan {target} niet als JSON lezen, config-merge overgeslagen: {error}",
                file=sys.stderr,
            )
            return target, False
        if not isinstance(data, dict):
            print(
                f"Warning: {target} bevat geen JSON-object, config-merge overgeslagen",
                file=sys.stderr,
            )
            return target, False
    else:
        data = {"$schema": "https://opencode.ai/config.json"}

    changed = False
    if data.get("model") != DEFAULT_MODEL:
        data["model"] = DEFAULT_MODEL
        changed = True

    existing = data.get("plugins", [])
    if isinstance(existing, list):
        stale = {
            plugin_config_entry(name)
            for name in previous_plugins
            if name not in plugin_names
        }
        merged = [entry for entry in existing if entry not in stale]
        for name in plugin_names:
            entry = plugin_config_entry(name)
            if entry not in merged:
                merged.append(entry)
        if merged != existing:
            data["plugins"] = merged
            changed = True
    else:
        print(
            f"Warning: 'plugins' in {target} is geen array, plugin-registratie overgeslagen",
            file=sys.stderr,
        )

    if not changed:
        return target, False
    if target.exists():
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        shutil.copy2(target, target.with_name(f"{target.name}.bak-{stamp}"))
    target.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return target, True


def read_manifest(path: Path) -> dict[str, list[str]]:
    """Lees het vorige manifest; ontbrekend, kapot of verkeerd gevormd telt als leeg."""
    empty: dict[str, list[str]] = {key: [] for key in MANIFEST_KEYS}
    if not path.is_file():
        return empty
    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return empty
    if not isinstance(loaded, dict):
        return empty
    manifest: dict[str, list[str]] = {}
    for key in MANIFEST_KEYS:
        values = loaded.get(key, [])
        if not isinstance(values, list) or not all(isinstance(v, str) for v in values):
            return empty
        manifest[key] = list(values)
    return manifest


def safe_child(base: Path, name: str) -> Path | None:
    """Geef base/name terug alleen als name een kale naam is die binnen base blijft."""
    if not name or name in (".", "..") or "/" in name or "\\" in name:
        return None
    candidate = base / name
    try:
        resolved = candidate.resolve()
    except OSError:
        return None
    if resolved.parent != base.resolve():
        return None
    return candidate


def remove_stale(
    previous: dict[str, list[str]],
    current: dict[str, list[str]],
    config_dir: Path,
) -> list[str]:
    """Verwijder alleen vorige manifest-items die niet meer in de bron staan."""
    bases = {
        "agents": config_dir / "agents",
        "commands": config_dir / "commands",
        "skills": config_dir / "skills",
        "plugins": config_dir / "plugins",
    }
    removed: list[str] = []
    for key, base in bases.items():
        stale = sorted(set(previous[key]) - set(current[key]))
        for name in stale:
            path = safe_child(base, name)
            if path is None:
                continue
            if path.is_dir():
                shutil.rmtree(path)
                removed.append(str(path))
            elif path.exists():
                path.unlink()
                removed.append(str(path))
    return removed


def deploy_linter(source_file: Path, target_file: Path) -> None:
    """Kopieer een linter-config; maak hooguit één .bak-YYYYMMDD per dag."""
    data = source_file.read_bytes()
    target_file.parent.mkdir(parents=True, exist_ok=True)
    if target_file.exists() and target_file.read_bytes() != data:
        stamp = datetime.date.today().strftime("%Y%m%d")
        backup = target_file.with_name(f"{target_file.name}.bak-{stamp}")
        if not backup.exists():
            shutil.copy2(target_file, backup)
    target_file.write_bytes(data)


def lint_targets(repo_root: Path) -> list[tuple[Path, Path]]:
    """Bron- en doelpad voor de twee linter-fallback configs."""
    return [
        (repo_root / "lint" / "ruff.toml", xdg_config_home() / "ruff" / "ruff.toml"),
        (repo_root / "lint" / ".lintr", home_dir() / ".lintr"),
    ]


def print_report(
    config_dir: Path,
    current: dict[str, list[str]],
    lint_files: list[tuple[Path, Path]],
    config_file: Path,
    config_changed: bool,
) -> None:
    """Print de echte aantallen van wat er gedeployd is."""
    print(f"Deployed to {config_dir}")
    for key in MANIFEST_KEYS:
        print(f"  {key}: {len(current[key])}")
    print(f"  AGENTS.md -> {config_dir / 'AGENTS.md'}")
    lint_paths = ", ".join(str(target) for _, target in lint_files)
    print(f"  lint configs ({len(lint_files)}) -> {lint_paths}")
    print(f"  opencode config: {config_file} ({'updated' if config_changed else 'unchanged'})")
    print(f"Plans archive: {config_dir / 'plans'}/")


def deploy(config_dir: Path, repo_root: Path = REPO_ROOT) -> dict[str, list[str]]:
    """Voer de volledige deploy uit en schrijf het managed manifest."""
    config_dir.mkdir(parents=True, exist_ok=True)
    (config_dir / "plans").mkdir(parents=True, exist_ok=True)
    manifest_path = config_dir / MANIFEST_NAME
    previous = read_manifest(manifest_path)

    current = {
        "agents": deploy_files(repo_root / "agents", config_dir / "agents"),
        "commands": deploy_files(repo_root / "commands", config_dir / "commands"),
        "skills": deploy_skills(repo_root / "skills", config_dir / "skills"),
        "plugins": deploy_plugins(repo_root / "plugins", config_dir / "plugins"),
    }
    remove_stale(previous, current, config_dir)

    shutil.copy2(repo_root / "global" / "AGENTS.md", config_dir / "AGENTS.md")

    config_file, config_changed = merge_opencode_config(
        config_dir, current["plugins"], previous["plugins"]
    )

    lint_files = lint_targets(repo_root)
    for source_file, target_file in lint_files:
        deploy_linter(source_file, target_file)

    manifest_path.write_text(
        json.dumps(current, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print_report(config_dir, current, lint_files, config_file, config_changed)
    return current


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Deploy de canonieke OpenCode-setup uit deze repo."
    )
    parser.add_argument(
        "--config-dir",
        default=None,
        help="OpenCode config dir; overschrijft OPENCODE_CONFIG_DIR en XDG_CONFIG_HOME",
    )
    args = parser.parse_args(argv)
    deploy(resolve_config_dir(args.config_dir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
