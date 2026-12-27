# CleanYourTV 家庭电视

日常使用 **小米电视 → CleanYourTV → Kodi → 电视直插 USB**。影片和播放进度均在本地，Mac、无线调试、Jellyfin 和外网不参与播放。尚未实际断网重启或拔插 U 盘验收。

## 日常操作

- 按 Home 回到两个媒体入口。默认选中右侧「USB 电影库」，按确认直接进入 Kodi 缩略图墙，方向键选片，按确认播放。按「左 → 确认」打开 Jellyfin。下方保留 HDMI 和系统设置。
- 新片拷进家庭 U 盘即可，不用分类、复审或手动刷新。打开片库会扫描各级目录，缩略图随浏览生成。暂时拔盘不会清除进度。播放时若要退出并保存进度，使用 Kodi 的停止键，普通返回可能让视频继续在后台播放。
- Kodi 的播放菜单可选择音轨和字幕。首选英语，默认关闭字幕，优先选择中文。需要影片本身提供英语及中文字幕。使用原盘并保持目录与文件名不变。Kodi 把进度和缓存记在电视内部。
- 腾讯视频在系统里叫“云视听极光”。从右下角系统设置进入应用，找到云视听极光，选择打开。使用后按 Home 返回。腾讯视频的在线功能仍需网络。
- 临时打开小米桌面、改回长期默认或再次启用新桌面，双击项目中的「切换电视桌面.command」按提示操作。Mac 需装 ADB 并获电视授权。此工具未执行，以免改变正在使用的桌面。

## 设备状态

小米 L55MA-AP，MiTV_ASTP0，mulan，24.7.4.3982，Android 9，ARMv7。默认 HOME 已核对为 com.ts.launcher/com.gathin.tvhome.MainActivity，保留 com.mitv.tvhome/.MainActivityUserMode。无需 Root，未刷机，未停用原厂应用。最初测试桌面 com.gathin.tvhome 已按用户 0 停用，保留安装及数据，避免重复桌面。com.xiaomi.mitv.remotecontroller.service 在改造前已停用，维持原状态。

Jellyfin 及账号数据保留，Mac 服务已停止。首页左侧可以打开客户端，播放需要媒体服务器在线。如需单独启用，双击「启动英语媒体库.command」。旧方案存档在 optional/jellyfin/，不要把旧配置覆盖到现用桌面。

## 证据和边界

Kodi 21.3 ARMv7，官方 APK 已核对 SHA-256 与 Android 9 签名。电视上的 [USB 插件](kodi/plugin.video.cytusb/) 直接读取移动存储，保留旧 .strm 和进度数据库，未改原文件。Kodi 在 Android 9 要求存储权限，已关闭文件删除、网络遥控、在线自动更新和字幕下载，拒绝录音。USB 没有硬件写保护。首次扫描有 666 个独立条目，后续自动增减。

实际测试已打开英语分类、播放和停止视频并看到续播选项，恢复时播放位置约 10.8 秒。日志有 H.264/AAC 记录，Kodi 播放期间内存实测约 104–108 MiB。先前切片时存在解码器报错，短测未出现持续无法播放的现象，未逐片验证。Kodi 已产生部分本地视频缩略图，未做全库海报。电视已显示输入源菜单和设置，未实测外接 HDMI 的图像与声音。已安装[开机与唤醒更新](optional/power-on/README.md)并将开机广告开关设为 0，用户确认待机唤醒后没有广告，小米首页短暂闪现后自动返回 CleanYourTV。冷启动待验。

## 管理与回退

在 Mac 项目目录打开 Terminal，TV 填写 adb devices 中这台电视的地址和端口。以下操作按需单独执行。

```bash
adb devices -l
read -r TV
# 临时打开小米桌面
adb -s "$TV" shell am start -W -n com.mitv.tvhome/.MainActivityUserMode
```

恢复小米默认桌面，保留现有应用和媒体文件。

```bash
adb -s "$TV" shell cmd package set-home-activity --user 0 com.mitv.tvhome/.MainActivityUserMode
adb -s "$TV" shell cmd package resolve-activity --brief --user 0 -a android.intent.action.MAIN -c android.intent.category.HOME
adb -s "$TV" shell input keyevent 3
```

切回 CleanYourTV。

```bash
adb -s "$TV" shell cmd package set-home-activity --user 0 com.ts.launcher/com.gathin.tvhome.MainActivity
adb -s "$TV" shell cmd package resolve-activity --brief --user 0 -a android.intent.action.MAIN -c android.intent.category.HOME
adb -s "$TV" shell input keyevent 3
```

如需恢复旧的 Jellyfin 测试桌面，可执行 `adb -s "$TV" shell pm default-state --user 0 com.gathin.tvhome`，可能再次出现桌面选择框。正常使用无需这一步。新电脑要重新授权 ADB，勿将 5555 暴露至公网。

[初始包清单](Phase-2-Step-3.md) · [CleanYourTV 上游](https://github.com/Gathin23/cleanyourtv/tree/2e51b2920d3c1162cdc1cbbcb760ff745a34e29a) · [Kodi 官方 Android 版](https://kodi.tv/download/android/)
