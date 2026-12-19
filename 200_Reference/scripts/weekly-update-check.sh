#!/usr/bin/env bash
# Arry's entry point for the weekly update check (Claude scheduled task `weekly-update-check`).
#
# The engine is the shared weekly-update-check skill; this repo only supplies the local
# config next to this file (weekly-update-check.conf). All arguments pass through:
#   weekly-update-check.sh --dry-run [--quick] | --apply | --print-config | --report-dir DIR
#   weekly-update-check.sh --init-config | --help   (see the engine's --help for what each does)
set -uo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENGINE=""
for root in "${SYNC_ROOT:-}" "$HOME/.codex" "$HOME/.claude" "$SCRIPT_DIR/../../../../codex_symlink"; do
  candidate="$root/skills/weekly-update-check/scripts/weekly_update_check.sh"
  if [ -n "$root" ] && [ -f "$candidate" ]; then ENGINE="$candidate"; break; fi
done
if [ -z "$ENGINE" ]; then
  printf 'weekly-update-check skill not found; install it from LazyPack Item 58.\n' >&2
  exit 2
fi
exec bash "$ENGINE" --config "$SCRIPT_DIR/weekly-update-check.conf" "$@"
