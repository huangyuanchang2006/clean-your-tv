#!/bin/bash
set -eu
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
command -v adb >/dev/null || { echo '请先安装 Android Platform Tools。'; exit 1; }
echo '1  临时打开小米桌面'
echo '2  打开腾讯视频（云视听极光）'
echo '3  将小米桌面设为默认'
echo '4  将 CleanYourTV 设为默认'
printf '输入编号并回车，直接回车退出 > '
read -r n
case "$n" in 1|2|3|4) ;; *) exit 0 ;; esac
TV=$(adb devices -l | awk '$2=="device" && /model:MiTV_ASTP0/ && /device:mulan/ {print $1}')
if [[ -z "$TV" || "$TV" == *$'\n'* ]]; then
  printf '请填写这台电视当前的局域网 IPv4 地址（不带端口）> '
  read -r addr
  if ! [[ "$addr" =~ ^(192\.168\.[0-9]+|10\.[0-9]+\.[0-9]+|172\.(1[6-9]|2[0-9]|3[01])\.[0-9]+)\.[0-9]+$ ]]; then echo '需要家庭局域网地址。'; exit 1; fi
  TV="$addr:5555"
  adb connect "$TV"
fi
tv(){ adb -s "$TV" shell "$@"; }
[[ "$(tv getprop ro.product.device)" = mulan && "$(tv getprop ro.product.model)" = MiTV_ASTP0 ]] || { echo '设备不符，已停止。'; exit 1; }
stock='com.mitv.tvhome/.MainActivityUserMode'
clean='com.ts.launcher/com.gathin.tvhome.MainActivity'
case "$n" in
  1) tv am start -W -n "$stock";;
  2) tv am start -W -n com.ktcp.video/.activity.MainActivity;;
  3|4)
    target="$stock"
    if [[ "$n" = 4 ]]; then target="$clean"; fi
    tv cmd package query-activities --brief --user 0 -a android.intent.action.MAIN -c android.intent.category.HOME | grep -Fq "$target" || { echo '未找到桌面，未更改。'; exit 1; }
    tv cmd package set-home-activity --user 0 "$target"
    resolved=$(tv cmd package resolve-activity --brief --user 0 -a android.intent.action.MAIN -c android.intent.category.HOME | tail -1)
    if [[ "$resolved" = "$target" ]]; then tv input keyevent 3; echo '系统已确认默认桌面。'; else echo '系统未确认更改，请查看电视端的桌面选择提示。'; exit 1; fi;;
esac
