#!/usr/bin/env bash
set -euo pipefail

die() { printf 'Error: %s\n' "$*" >&2; exit 1; }

# Target: sessions DB inside the persisted workspace
if [[ -z ${WORKSPACE_DIR:-} ]]; then
  die "WORKSPACE_DIR is not set"
fi
if [[ ! -d $WORKSPACE_DIR ]]; then
  die "WORKSPACE_DIR is not an existing directory: $WORKSPACE_DIR"
fi
target=$WORKSPACE_DIR/opencode.db

# PRAGMA integrity_check on a read-only connection; prints the first row
db_integrity() {
  python3 - "$1" <<'PY'
import sqlite3, sys
conn = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
print(conn.execute("pragma integrity_check").fetchone()[0])
conn.close()
PY
}

if ! service_db=$(opencode service get env OPENCODE_DB); then
  die "opencode service get env OPENCODE_DB failed"
fi
service_db=$(printf '%s' "$service_db" | tr -d '[:space:]')

# Already pointed at the target: verify only, no restart
if [[ $service_db == "$target" ]]; then
  [[ -f $target ]] || die "target DB missing: $target"
  integrity=$(db_integrity "$target") || die "PRAGMA integrity_check on $target failed"
  [[ $integrity == ok ]] || die "PRAGMA integrity_check on $target returned: $integrity"
  printf 'Sessions already directed to %s\n' "$target"
  printf '  action: already configured\n  integrity: %s\n' "$integrity"
  exit 0
fi

# Source: current service DB if it exists, else the default data location
source=$service_db
if [[ ! -f $source ]]; then
  source=${XDG_DATA_HOME:-$HOME/.local/share}/opencode/opencode.db
fi

action="already configured"
if [[ ! -f $target ]]; then
  if [[ -f $source ]]; then
    # Live copy: plain cp would miss the source WAL
    python3 - "$source" "$target" <<'PY'
import sqlite3, sys
src = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
dst = sqlite3.connect(sys.argv[2])
src.backup(dst)
dst.close()
src.close()
PY
    chmod 600 "$target"
    action=copied
  else
    action="created new"
  fi
fi

if [[ -f $target ]]; then
  integrity=$(db_integrity "$target") || die "PRAGMA integrity_check on $target failed"
  [[ $integrity == ok ]] || die "PRAGMA integrity_check on $target returned: $integrity"
fi

# Same invocation: point the service at the target and restore it
if ! opencode service set env OPENCODE_DB "$target"; then
  die "opencode service set env OPENCODE_DB $target failed"
fi
if ! opencode service restart; then
  opencode service start || die "opencode service restart and start both failed"
fi

if ! readback=$(opencode service get env OPENCODE_DB); then
  die "opencode service get env OPENCODE_DB failed"
fi
readback=$(printf '%s' "$readback" | tr -d '[:space:]')
[[ $readback == "$target" ]] || die "service OPENCODE_DB is '$readback', expected '$target'"

if ! url=$(opencode service status); then
  die "opencode service status failed"
fi
url=$(printf '%s' "$url" | tr -d '[:space:]')
[[ $url == http* ]] || die "opencode service status reports no URL: '$url'"

printf 'Sessions DB set to %s\n' "$target"
printf '  action: %s\n  integrity: %s\n  service: %s\n' "$action" "${integrity:-n/a}" "$url"
