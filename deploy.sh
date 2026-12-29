#!/usr/bin/env bash
# Deploy the v2 setup from this repo into the OpenCode config dir.
# Canonical sources live here; deployed copies are generated.
# Backup-before-remove of live v1 is done separately (see README).
set -euo pipefail

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
config_dir=${OPENCODE_CONFIG_DIR:-${XDG_CONFIG_HOME:-$HOME/.config}/opencode}

mkdir -p "$config_dir/agents" "$config_dir/skills" "$config_dir/plans"

cp "$script_dir"/agents/*.md "$config_dir/agents/"
cp -R "$script_dir"/skills/. "$config_dir/skills/"
cp "$script_dir/AGENTS.md" "$config_dir/AGENTS.md"

agent_count=$(find "$script_dir/agents" -maxdepth 1 -type f -name '*.md' | wc -l | tr -d '[:space:]')
skill_count=$(find "$script_dir/skills" -mindepth 1 -maxdepth 1 -type d | wc -l | tr -d '[:space:]')

printf 'Deployed to %s\n' "$config_dir"
printf '  agents: %s\n  skills: %s\n' "$agent_count" "$skill_count"
printf '  AGENTS.md -> %s/AGENTS.md\n' "$config_dir"
printf 'Plans archive: %s/plans/\n' "$config_dir"
