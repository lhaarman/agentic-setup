#!/usr/bin/env fish
# Thin fish wrapper: the deployment logic lives in deploy.py.
exec python3 (dirname (status --current-filename))/deploy.py $argv
