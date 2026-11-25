#!/bin/sh
# Install the current official Heptabase runtime without installing a separate skill copy.
set -eu
command -v git >/dev/null 2>&1 || { echo '請先安裝 git，再重新執行。' >&2; exit 1; }
command -v uv >/dev/null 2>&1 || { echo '請先安裝 uv，再重新執行。' >&2; exit 1; }
work_dir=$(mktemp -d "${TMPDIR:-/tmp}/heptabase-explainer.XXXXXXXX")
printf '下載 Heptabase 官方安裝器到 %s\n' "$work_dir"
git clone --depth 1 https://github.com/heptameta/heptabase-agent-plugins.git "$work_dir/plugin"
installer="$work_dir/plugin/plugins/heptabase/skills/explainer-studio/scripts/install.sh"
[ -f "$installer" ] || { echo '官方安裝器不存在；請查看上游安裝說明。' >&2; exit 1; }
UV_NO_MODIFY_PATH=1 sh "$installer"
