#!/usr/bin/env bash
set -euo pipefail

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
config_dir=${OPENCODE_CONFIG_DIR:-${XDG_CONFIG_HOME:-$HOME/.config}/opencode}

mkdir -p "$config_dir/agents" "$config_dir/commands" "$config_dir/skills" "$config_dir/plans"

cp "$script_dir"/agents/*.md "$config_dir/agents/"
cp "$script_dir"/commands/*.md "$config_dir/commands/"
cp -R "$script_dir"/skills/. "$config_dir/skills/"

agent_count=$(find "$script_dir/agents" -maxdepth 1 -type f -name '*.md' | wc -l | tr -d '[:space:]')
command_count=$(find "$script_dir/commands" -maxdepth 1 -type f -name '*.md' | wc -l | tr -d '[:space:]')
skill_count=$(find "$script_dir/skills" -mindepth 1 -maxdepth 1 -type d | wc -l | tr -d '[:space:]')

printf 'Deployed to %s\n' "$config_dir"
printf '  agents: %s\n  commands: %s\n  skills: %s\n' "$agent_count" "$command_count" "$skill_count"
