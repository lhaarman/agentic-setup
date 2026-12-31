#!/usr/bin/env bash
# Thin bash wrapper: the deployment logic lives in deploy.py.
set -euo pipefail

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
exec python3 "$script_dir/deploy.py" "$@"
