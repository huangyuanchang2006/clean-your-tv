#!/bin/bash
# Standalone per-user process. No automatic login item or firewall change.
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
pidfile=.local/jellyfin/service.pid
running() {
  test -s "$pidfile" || return 1
  local pid
  pid=$(cat "$pidfile")
  [[ $pid =~ ^[1-9][0-9]*$ ]] && ps -p "$pid" -o command= | grep -Fq "$PWD/build/server/Jellyfin.app/Contents/MacOS/jellyfin --service --nonetchange --datadir $PWD/.local/jellyfin/data"
}
case "${1:-status}" in
  start)
    if ! running; then
      if lsof -nP -iTCP:8096 -sTCP:LISTEN >/dev/null; then echo '8096 已被使用，未启动。' >&2; exit 1; fi
      python3 - <<'PY'
from pathlib import Path
import subprocess
with open('.local/jellyfin/service.log','ab') as log:
    p=subprocess.Popen(['scripts/run-jellyfin.sh'],stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True)
    Path('.local/jellyfin/service.pid').write_text(str(p.pid))
PY
    fi
    for i in {1..45}; do
      if curl --max-time 2 --noproxy '*' -fs http://127.0.0.1:8096/health | grep -q '^Healthy'; then break; fi
      sleep 1
    done
    running && python3 scripts/media.py || exit 1 ;;
  stop)
    if running; then
      kill -TERM "$(cat "$pidfile")"
      for i in {1..25}; do running || exit 0; sleep 1; done
      echo '服务仍在退出，请稍后重试。' >&2; exit 1
    fi ;;
  status)
    running || { echo '服务未运行。'; exit 1; }
    lsof -nP -iTCP:8096 -sTCP:LISTEN
    python3 scripts/media.py ;;
  *) echo 'Use start, status or stop.' >&2; exit 2 ;;
esac
