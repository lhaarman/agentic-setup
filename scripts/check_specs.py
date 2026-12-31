#!/usr/bin/env python3
"""Spec-lint voor de canonieke OpenCode-setup (read-only)."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
S11_MODES = {"primary", "subagent", "all"}
S11_EFFECTS = {"allow", "ask", "deny"}
S2_PHASES = ("planning", "building", "reviewing", "verifying", "done")
PHASE_ENUM_TEXT = "planning | building | reviewing | verifying | done"
HEADER_KEYS = (
    "Repo",
    "Worktree",
    "Branch",
    "Tier",
    "Phase",
    "Units",
    "Verification",
    "Deltas",
)
BUILTIN_SKILLS = {"opencode", "report"}
SKILL_CLOSURE = {
    "head-orchestrator": {
        "grilling",
        "in-your-own-words",
        "user-questions",
        "writing-agents-md",
        "planning-templates",
        "anti-sycophancy",
        "opencode",
    },
    "planner": {
        "anti-sycophancy",
        "user-questions",
        "writing-agents-md",
        "code-quality",
        "test-quality",
        "documentation-quality",
        "planning-templates",
        "grilling",
        "opencode",
    },
    "coder": {"code-quality", "test-quality", "documentation-quality", "opencode"},
    "reviewer": {
        "anti-sycophancy",
        "code-quality",
        "test-quality",
        "documentation-quality",
        "opencode",
    },
    "q-and-a": {"anti-sycophancy", "in-your-own-words", "user-questions", "opencode"},
}
PATH_CANDIDATE = re.compile(r"^[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*/?$")
KNOWN_SUFFIXES = (
    ".md",
    ".py",
    ".sh",
    ".fish",
    ".json",
    ".toml",
    ".yml",
    ".yaml",
    ".ts",
    ".tsx",
)


class SpecError(Exception):
    """Frontmatter-fout met file:line-context."""


def split_frontmatter(text: str, rel_path: str) -> tuple[dict[str, Any], list[str]]:
    """Parse YAML-frontmatter en geef (data, regels) terug."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise SpecError(f"{rel_path}:1: frontmatter ontbreekt (regel 1 moet --- zijn)")
    for index in range(1, len(lines)):
        if lines[index].strip() != "---":
            continue
        raw = "\n".join(lines[1:index])
        try:
            data = yaml.safe_load(raw) or {}
        except yaml.YAMLError as error:
            mark = getattr(error, "problem_mark", None)
            line = mark.line + 2 if mark is not None else 2
            raise SpecError(f"{rel_path}:{line}: frontmatter YAML ongeldig: {error}") from error
        if not isinstance(data, dict):
            raise SpecError(f"{rel_path}:2: frontmatter is geen mapping")
        return data, lines
    raise SpecError(f"{rel_path}:1: frontmatter niet afgesloten met ---")


def line_of(lines: list[str], needle: str, fallback: int = 1) -> int:
    """Geef de 1-based regelindex van de eerste regel met needle."""
    for index, line in enumerate(lines, start=1):
        if needle in line:
            return index
    return fallback


def add_error(errors: list[str], rel_path: str, line: int, message: str) -> None:
    """Voeg een file:line-diagnose toe aan de foutlijst."""
    errors.append(f"{rel_path}:{line}: {message}")


def load_docs(
    paths: list[Path], root: Path, errors: list[str]
) -> list[tuple[str, list[str], dict[str, Any]]]:
    """Lees markdown-bestanden met frontmatter; parsefouten gaan naar errors."""
    docs: list[tuple[str, list[str], dict[str, Any]]] = []
    for path in paths:
        rel = path.relative_to(root).as_posix()
        try:
            data, lines = split_frontmatter(path.read_text(encoding="utf-8"), rel)
        except SpecError as error:
            errors.append(str(error))
            continue
        docs.append((rel, lines, data))
    return docs


def validate_permission_entry(
    errors: list[str], rel: str, line: int, entry: Any
) -> None:
    """Controleer één permission-entry tegen S11."""
    if not isinstance(entry, dict):
        add_error(errors, rel, line, f"permission entry is geen mapping: {entry!r}")
        return
    for key in ("action", "resource", "effect"):
        if not isinstance(entry.get(key), str):
            add_error(errors, rel, line, f"permission entry mist string-veld '{key}': {entry!r}")
    effect = entry.get("effect")
    if isinstance(effect, str) and effect not in S11_EFFECTS:
        add_error(
            errors, rel, line, f"permission effect '{effect}' niet in {sorted(S11_EFFECTS)}"
        )


def validate_agent_frontmatter(
    rel: str, lines: list[str], data: dict[str, Any], errors: list[str]
) -> None:
    """Controleer agent-frontmatter: mode, steps en permissions."""
    mode = data.get("mode")
    if mode not in S11_MODES:
        add_error(
            errors,
            rel,
            line_of(lines, "mode:"),
            f"agent mode '{mode}' niet in {sorted(S11_MODES)}",
        )
    steps = data.get("steps")
    if steps is not None and (
        isinstance(steps, bool) or not isinstance(steps, int) or steps <= 0
    ):
        add_error(
            errors, rel, line_of(lines, "steps:"), f"steps moet positief geheel getal zijn: {steps!r}"
        )
    permissions = data.get("permissions")
    if not isinstance(permissions, list):
        add_error(
            errors, rel, line_of(lines, "permissions:"), "permissions ontbreekt of is geen lijst"
        )
        return
    perm_line = line_of(lines, "permissions:")
    for entry in permissions:
        validate_permission_entry(errors, rel, perm_line, entry)


def check_frontmatter(
    root: Path,
    agent_docs: list[tuple[str, list[str], dict[str, Any]]],
    command_docs: list[tuple[str, list[str], dict[str, Any]]],
    errors: list[str],
) -> None:
    """Check 1: agent- en command-frontmatter per S11."""
    for rel, lines, data in agent_docs:
        validate_agent_frontmatter(rel, lines, data, errors)
    for rel, lines, data in command_docs:
        agent = data.get("agent")
        if agent is None:
            continue
        if not isinstance(agent, str) or not (root / "agents" / f"{agent}.md").is_file():
            add_error(
                errors,
                rel,
                line_of(lines, "agent:"),
                f"command agent '{agent}' bestaat niet als agents/{agent}.md",
            )


def check_subagent_targets(
    agent_docs: list[tuple[str, list[str], dict[str, Any]]], errors: list[str]
) -> None:
    """Check 2: subagent-allow-resources wijzen op bestaande subagent/all-agents."""
    modes = {Path(rel).stem: data.get("mode") for rel, _, data in agent_docs}
    for rel, lines, data in agent_docs:
        for entry in data.get("permissions") or []:
            if not isinstance(entry, dict) or entry.get("action") != "subagent":
                continue
            if entry.get("effect") != "allow":
                continue
            resource = entry.get("resource")
            if not isinstance(resource, str) or resource == "*":
                continue
            line = line_of(lines, f"resource: {resource}")
            if resource not in modes:
                add_error(
                    errors,
                    rel,
                    line,
                    f"subagent allow target '{resource}' bestaat niet als agents/{resource}.md",
                )
            elif modes[resource] not in {"subagent", "all"}:
                add_error(
                    errors,
                    rel,
                    line,
                    f"subagent allow target '{resource}' heeft mode "
                    f"'{modes[resource]}', verwacht subagent of all",
                )


def check_skill_closure(root: Path, agent_docs, errors: list[str]) -> None:
    """Check 3: skill-closure-tabel per agent en cross-checks."""
    for rel, lines, data in agent_docs:
        agent_id = Path(rel).stem
        required = SKILL_CLOSURE.get(agent_id)
        if required is None:
            add_error(errors, rel, 1, f"agent '{agent_id}' ontbreekt in de skill-closure tabel")
            continue
        perm_line = line_of(lines, "permissions:")
        allowed = {
            entry.get("resource")
            for entry in data.get("permissions") or []
            if isinstance(entry, dict)
            and entry.get("action") == "skill"
            and entry.get("effect") == "allow"
            and isinstance(entry.get("resource"), str)
        }
        for skill in sorted(required):
            if skill not in allowed:
                add_error(
                    errors, rel, perm_line, f"skill '{skill}' niet toegestaan in permissions"
                )
            if skill not in BUILTIN_SKILLS and not (
                root / "skills" / skill / "SKILL.md"
            ).is_file():
                add_error(
                    errors, rel, perm_line, f"skill '{skill}' ontbreekt als skills/{skill}/SKILL.md"
                )
    writing = root / "skills/writing-agents-md/SKILL.md"
    if writing.is_file():
        writing_text = writing.read_text(encoding="utf-8")
        if "grilling" not in writing_text:
            add_error(
                errors,
                "skills/writing-agents-md/SKILL.md",
                1,
                "verwijzing naar 'grilling' ontbreekt",
            )
    check_planner_grilling(agent_docs, errors)


def check_planner_grilling(agent_docs, errors: list[str]) -> None:
    """Cross-check: Planner-allowlist bevat grilling."""
    for rel, lines, data in agent_docs:
        if Path(rel).stem != "planner":
            continue
        allowed = {
            entry.get("resource")
            for entry in data.get("permissions") or []
            if isinstance(entry, dict)
            and entry.get("action") == "skill"
            and entry.get("effect") == "allow"
        }
        if "grilling" not in allowed:
            add_error(
                errors, rel, line_of(lines, "permissions:"), "Planner mist skill allow 'grilling'"
            )
        return


def extract_sample_header(
    templates_text: str, rel: str, errors: list[str]
) -> str | None:
    """Pak het ```markdown-blok onder '## Canonical filled sample header'."""
    lines = templates_text.splitlines(keepends=True)
    heading = next(
        (
            index
            for index, line in enumerate(lines)
            if line.strip() == "## Canonical filled sample header"
        ),
        None,
    )
    if heading is None:
        add_error(errors, rel, 1, "heading '## Canonical filled sample header' ontbreekt")
        return None
    fence_start = next(
        (index for index in range(heading + 1, len(lines)) if lines[index].strip() == "```markdown"),
        None,
    )
    if fence_start is None:
        add_error(errors, rel, heading + 1, "```markdown fence ontbreekt na de heading")
        return None
    fence_end = next(
        (index for index in range(fence_start + 1, len(lines)) if lines[index].strip() == "```"),
        None,
    )
    if fence_end is None:
        add_error(errors, rel, fence_start + 1, "sluitende ``` fence ontbreekt")
        return None
    return "".join(lines[fence_start + 1:fence_end])


def check_phase_contract(root: Path, templates_text: str, sample: str, errors: list[str]) -> None:
    """Controleer S2 Phase-enum in de sample en de documentatie."""
    templates_rel = "skills/planning-templates/references/templates.md"
    skill_rel = "skills/planning-templates/SKILL.md"
    for match in re.finditer(r"Phase:\s*([^\s]+)", sample):
        value = match.group(1)
        if value not in S2_PHASES:
            add_error(errors, templates_rel, 1, f"sample Phase '{value}' niet in S2")
    for rel, text in (
        (templates_rel, templates_text),
        (skill_rel, (root / skill_rel).read_text(encoding="utf-8")),
    ):
        if PHASE_ENUM_TEXT not in text:
            add_error(errors, rel, line_of(text.splitlines(), "planning"), "S2 Phase-enum ontbreekt")


def check_forbidden_tokens(root: Path, errors: list[str]) -> None:
    """Check 4: verboden glyph en ready-to-merge-token in planning-templates."""
    base = root / "skills/planning-templates"
    for path in sorted(base.rglob("*.md")):
        rel = path.relative_to(root).as_posix()
        in_token_scope = path == base / "SKILL.md" or (base / "references") in path.parents
        for index, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if "\u2261" in line:
                add_error(errors, rel, index, "equivalentie-glyph U+2261 aanwezig")
            if in_token_scope and "`ready-to-merge`" in line:
                add_error(errors, rel, index, "backticked `ready-to-merge` token aanwezig")


def check_header_keys(root: Path, errors: list[str]) -> None:
    """Controleer de HEADER_FIELD-key-set uit plan-parse.ts."""
    rel = "plugins/worktree-overview/src/plan-parse.ts"
    source = (root / rel).read_text(encoding="utf-8")
    match = re.search(r"HEADER_FIELD\s*=\s*/\^\(([^)]+)\):", source)
    if match is None:
        add_error(errors, rel, 1, "HEADER_FIELD regex niet gevonden")
        return
    keys = match.group(1).split("|")
    if set(keys) != set(HEADER_KEYS) or len(keys) != len(HEADER_KEYS):
        add_error(
            errors,
            rel,
            line_of(source.splitlines(), "HEADER_FIELD"),
            f"HEADER_FIELD keys {keys} wijken af van {list(HEADER_KEYS)}",
        )


def check_template_contract(root: Path, errors: list[str]) -> None:
    """Check 4: template/fixture-pariteit en header-contract."""
    templates_rel = "skills/planning-templates/references/templates.md"
    fixture_rel = "plugins/worktree-overview/test/fixtures/template-header.md"
    templates_path = root / templates_rel
    fixture_path = root / fixture_rel
    if not templates_path.is_file():
        add_error(errors, templates_rel, 1, "bestand ontbreekt")
        return
    if not fixture_path.is_file():
        add_error(errors, fixture_rel, 1, "bestand ontbreekt")
        return
    templates_text = templates_path.read_text(encoding="utf-8")
    fixture_text = fixture_path.read_text(encoding="utf-8")
    sample = extract_sample_header(templates_text, templates_rel, errors)
    if sample is not None:
        if sample != fixture_text:
            add_error(
                errors, fixture_rel, 1, "template-header fixture wijkt af van het templates.md sample"
            )
        else:
            print("template header parity: ok")
        check_phase_contract(root, templates_text, sample, errors)
    check_forbidden_tokens(root, errors)
    check_header_keys(root, errors)


def is_repo_path_candidate(token: str) -> bool:
    """Bepaal of een backtick/link-token een repo-relatief pad kan zijn."""
    if not token or not PATH_CANDIDATE.match(token):
        return False
    if token.startswith(("~", "/", ".git")):
        return False
    if "://" in token:
        return False
    if "/" in token:
        return True
    return token.endswith(KNOWN_SUFFIXES) or token == ".lintr"


def extract_readme_candidates(text: str) -> list[tuple[int, str]]:
    """Verzamel (regel, token) uit markdown-links en backticks in README."""
    candidates: list[tuple[int, str]] = []
    for index, line in enumerate(text.splitlines(), start=1):
        for match in re.finditer(r"\[[^\]]*\]\(([^)]+)\)", line):
            candidates.append((index, match.group(1).strip()))
        for match in re.finditer(r"`([^`]+)`", line):
            candidates.append((index, match.group(1).strip()))
    return candidates


def tracked_paths(root: Path) -> tuple[set[str], bool]:
    """Geef (paden, git_available) uit git ls-files of filesystem-fallback."""
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "ls-files", "--cached", "--others", "--exclude-standard"],
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        walked = {
            path.relative_to(root).as_posix()
            for path in root.rglob("*")
            if path.is_file() and ".git" not in path.relative_to(root).parts
        }
        return walked, False
    return {line for line in result.stdout.splitlines() if line}, True


def is_gitignored(root: Path, candidate: str, git_available: bool) -> bool:
    """Vraag git of candidate door een ignore-regel wordt geraakt."""
    if not git_available:
        return False
    result = subprocess.run(
        ["git", "-C", str(root), "check-ignore", "--no-index", "-q", "--", candidate],
        capture_output=True,
        text=True,
    )
    return result.returncode == 0


def check_readme_candidate(
    root: Path,
    tracked: set[str],
    git_available: bool,
    line: int,
    raw: str,
    errors: list[str],
) -> None:
    """Controleer één README-pad tegen gitignore en tracked-set."""
    candidate = raw.rstrip("/")
    if is_gitignored(root, raw, git_available):
        add_error(errors, "README.md", line, f"verwijst naar gitignored pad '{raw}'")
        return
    if not (root / candidate).exists():
        return
    prefix_match = candidate in tracked or any(
        path.startswith(candidate + "/") for path in tracked
    )
    if not prefix_match:
        add_error(errors, "README.md", line, f"verwijst naar untracked pad '{raw}'")


def check_readme_links(root: Path, errors: list[str]) -> None:
    """Check 5: README-paden zijn tracked en niet gitignored."""
    readme = root / "README.md"
    if not readme.is_file():
        add_error(errors, "README.md", 1, "README.md ontbreekt")
        return
    before = len(errors)
    tracked, git_available = tracked_paths(root)
    checked: set[str] = set()
    for line, raw in extract_readme_candidates(readme.read_text(encoding="utf-8")):
        normalized = raw.removeprefix("./")
        if not is_repo_path_candidate(normalized):
            continue
        candidate = normalized.rstrip("/")
        if candidate in checked:
            continue
        checked.add(candidate)
        check_readme_candidate(root, tracked, git_available, line, normalized, errors)
    if len(errors) == before:
        print(f"README links: ok ({len(checked)} checked)")


def check_permission_order(agent_docs, errors: list[str]) -> None:
    """Check 6: specifieke excepties staan na de 'allow *'-entry."""
    for rel, lines, data in agent_docs:
        permissions = data.get("permissions") or []
        wildcard_index = None
        for index, entry in enumerate(permissions):
            if (
                isinstance(entry, dict)
                and entry.get("action") == "*"
                and entry.get("resource") == "*"
                and entry.get("effect") == "allow"
            ):
                wildcard_index = index
                break
        perm_line = line_of(lines, "permissions:")
        if wildcard_index is None:
            add_error(errors, rel, perm_line, "permission 'allow *' ontbreekt")
            continue
        for index, entry in enumerate(permissions):
            if index < wildcard_index:
                add_error(
                    errors, rel, perm_line, f"specifieke permission vóór 'allow *': {entry!r}"
                )


def run_checks(root: Path) -> list[str]:
    """Voer alle zes spec-checks uit en geef de fouten terug."""
    errors: list[str] = []
    agents_dir = root / "agents"
    commands_dir = root / "commands"
    agent_docs = load_docs(sorted(agents_dir.glob("*.md")), root, errors)
    command_docs = load_docs(sorted(commands_dir.glob("*.md")), root, errors)
    check_frontmatter(root, agent_docs, command_docs, errors)
    check_subagent_targets(agent_docs, errors)
    check_skill_closure(root, agent_docs, errors)
    check_template_contract(root, errors)
    check_readme_links(root, errors)
    check_permission_order(agent_docs, errors)
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Spec-lint voor de canonieke OpenCode-setup.")
    parser.add_argument(
        "--root",
        default=str(REPO_ROOT),
        help="Repo-root; alleen bedoeld voor negatieve testkopieën",
    )
    args = parser.parse_args(argv)
    errors = run_checks(Path(args.root))
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        print(f"spec lint: {len(errors)} error(s)", file=sys.stderr)
        return 1
    print("spec lint: ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
