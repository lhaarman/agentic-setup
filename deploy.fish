#!/usr/bin/env fish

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

cp "$script_dir/agents/"*.md "$config_dir/agents/"
cp "$script_dir/commands/"*.md "$config_dir/commands/"
cp -R "$script_dir/skills/." "$config_dir/skills/"

set agent_count (count (find "$script_dir/agents" -maxdepth 1 -type f -name '*.md'))
set command_count (count (find "$script_dir/commands" -maxdepth 1 -type f -name '*.md'))
set skill_count (count (find "$script_dir/skills" -mindepth 1 -maxdepth 1 -type d))

echo "Deployed to $config_dir"
echo "  agents: $agent_count"
echo "  commands: $command_count"
echo "  skills: $skill_count"
