#!/bin/bash
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
base="$PWD/build/server/Jellyfin.app/Contents"
state="$PWD/.local/jellyfin"
test -s "$state/config/network.xml" || { echo "缺少本地网络配置，停止启动。" >&2; exit 1; }
exec "$base/MacOS/jellyfin" --service --nonetchange --datadir "$state/data" --configdir "$state/config" --cachedir "$state/cache" --logdir "$state/log" --webdir "$base/Resources/jellyfin-web" --ffmpeg "$base/MacOS/ffmpeg"
