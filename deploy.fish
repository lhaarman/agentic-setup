#!/usr/bin/env fish
# Deploy the v2 setup from this repo into the OpenCode config dir.
# Twin of deploy.sh — keep both in sync.
# Canonical sources live here; deployed copies are generated.
# Backup-before-remove of live v1 is done separately (see README).

set script_dir (cd (dirname (status --current-filename)) && pwd)
set config_dir "$OPENCODE_CONFIG_DIR"

if test -z "$config_dir"
    if test -n "$XDG_CONFIG_HOME"
        set config_dir "$XDG_CONFIG_HOME/opencode"
    else
        set config_dir "$HOME/.config/opencode"
    end
end

mkdir -p "$config_dir/agents" "$config_dir/commands" "$config_dir/skills" "$config_dir/plans"

cp "$script_dir"/agents/*.md "$config_dir/agents/"
cp "$script_dir"/commands/*.md "$config_dir/commands/"
cp -R "$script_dir"/skills/. "$config_dir/skills/"
set plugin_count ""
if test -d "$script_dir/plugins"
    mkdir -p "$config_dir/plugins"
    cp -R "$script_dir"/plugins/. "$config_dir/plugins/"
    set plugin_count (count (find "$script_dir/plugins" -mindepth 1 -maxdepth 1 -type d))
end
cp "$script_dir/AGENTS.md" "$config_dir/AGENTS.md"

# Linter fallbacks: user-level config, deployed from lint/ in this repo.
# Per-project config in the repo being worked on wins when present.
if test -n "$XDG_CONFIG_HOME"
    set base_config "$XDG_CONFIG_HOME"
else
    set base_config "$HOME/.config"
end
set ruff_dir "$base_config/ruff"
set r_dir "$base_config/R"
mkdir -p "$ruff_dir" "$r_dir"
cp "$script_dir/lint/ruff.toml" "$ruff_dir/ruff.toml"
cp "$script_dir/lint/.lintr" "$r_dir/.lintr"

set agent_count (count (find "$script_dir/agents" -maxdepth 1 -type f -name '*.md'))
set command_count (count (find "$script_dir/commands" -maxdepth 1 -type f -name '*.md'))
set skill_count (count (find "$script_dir/skills" -mindepth 1 -maxdepth 1 -type d))
set lint_count (count (find "$script_dir/lint" -maxdepth 1 -type f))

echo "Deployed to $config_dir"
echo "  agents: $agent_count"
echo "  commands: $command_count"
echo "  skills: $skill_count"
if test -n "$plugin_count"
    echo "  plugins: $plugin_count"
end
echo "  AGENTS.md -> $config_dir/AGENTS.md"
echo "  lint configs ($lint_count) -> $base_config/ruff/, $base_config/R/"
echo "Plans archive: $config_dir/plans/"
