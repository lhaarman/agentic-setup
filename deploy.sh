#!/usr/bin/env bash
# Deploy the v2 setup from this repo into the OpenCode config dir.
# Canonical sources live here; deployed copies are generated.
# Backup-before-remove of live v1 is done separately (see README).
set -euo pipefail

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
config_dir=${OPENCODE_CONFIG_DIR:-${XDG_CONFIG_HOME:-$HOME/.config}/opencode}

mkdir -p "$config_dir/agents" "$config_dir/commands" "$config_dir/skills" "$config_dir/plans"

cp "$script_dir"/agents/*.md "$config_dir/agents/"
cp "$script_dir"/commands/*.md "$config_dir/commands/"
cp -R "$script_dir"/skills/. "$config_dir/skills/"
plugin_count=""
if [ -d "$script_dir/plugins" ]; then
  mkdir -p "$config_dir/plugins"
  cp -R "$script_dir"/plugins/. "$config_dir/plugins/"
  plugin_count=$(find "$script_dir/plugins" -mindepth 1 -maxdepth 1 -type d | wc -l | tr -d '[:space:]')
fi
cp "$script_dir/AGENTS.md" "$config_dir/AGENTS.md"

# Linter fallbacks: user-level config, deployed from lint/ in this repo.
# Per-project config in the repo being worked on wins when present.
ruff_dir=${XDG_CONFIG_HOME:-$HOME/.config}/ruff
r_dir=${XDG_CONFIG_HOME:-$HOME/.config}/R
mkdir -p "$ruff_dir" "$r_dir"
cp "$script_dir/lint/ruff.toml" "$ruff_dir/ruff.toml"
cp "$script_dir/lint/.lintr" "$r_dir/.lintr"

agent_count=$(find "$script_dir/agents" -maxdepth 1 -type f -name '*.md' | wc -l | tr -d '[:space:]')
skill_count=$(find "$script_dir/skills" -mindepth 1 -maxdepth 1 -type d | wc -l | tr -d '[:space:]')
lint_count=$(find "$script_dir/lint" -maxdepth 1 -type f | wc -l | tr -d '[:space:]')

printf 'Deployed to %s\n' "$config_dir"
printf '  agents: %s\n  commands: %s\n  skills: %s\n' "$agent_count" 1 "$skill_count"
if [ -n "$plugin_count" ]; then
  printf '  plugins: %s\n' "$plugin_count"
fi
printf '  AGENTS.md -> %s/AGENTS.md\n' "$config_dir"
printf '  lint configs (%s) -> %s/ruff/, %s/R/\n' "$lint_count" "${XDG_CONFIG_HOME:-$HOME/.config}" "${XDG_CONFIG_HOME:-$HOME/.config}"
printf 'Plans archive: %s/plans/\n' "$config_dir"
