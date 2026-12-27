#!/bin/bash
cd "$(dirname "$0")" || exit 1
if scripts/server.sh start; then
  echo "英语媒体库已启动。请保持 Mac 联网、唤醒。可以关闭此窗口。"
else
  echo "启动失败。请查看 .local/jellyfin/service.log，确认家庭网络与地址没有改变。"
  exit 1
fi
