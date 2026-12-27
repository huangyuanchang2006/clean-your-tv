# Kodi 21.3 Omega · 小米电视本地播放候选

2026-12-25 在 Mac 完成安装包静态验证。Kodi [Android 下载页](https://kodi.tv/download/android/)推荐稳定版 21.3 Omega。采用 [ARMv7 32 位正式包](https://mirrors.kodi.tv/releases/android/arm/kodi-21.3-Omega-armeabi-v7a.apk)。[官方镜像目录](https://mirrors.kodi.tv/releases/android/arm/)中的 22.0 为预发布版，本次未选用。Kodi 主程序[许可为 GPL-2.0-or-later](https://github.com/xbmc/xbmc/blob/21.3-Omega/LICENSE.md)，部分依赖另有许可。

## 安装包核验

| 项目 | 结果 |
| --- | --- |
| 本地文件 | [kodi-21.3-Omega-armeabi-v7a.apk](https://mirrors.kodi.tv/releases/android/arm/kodi-21.3-Omega-armeabi-v7a.apk)，67,832,726 字节 |
| 下载链路 | 官方 mirrors.kodi.tv 经 HTTPS 跳转至 ftp.hosteurope.de 的 xbmc.org 镜像 |
| SHA-256 | `12d75e895649f68f217e42c2d881a94fd3177d7b9a7937825852aed545520cc8`，与[官方散列文件](https://mirrors.kodi.tv/releases/android/arm/kodi-21.3-Omega-armeabi-v7a.apk.sha256)一致 |
| 应用 | `org.xbmc.kodi`，版本名 21.3，版本码 2103000 |
| 电视入口 | `org.xbmc.kodi/.Splash`，支持 MAIN、LAUNCHER 和 LEANBACK_LAUNCHER |
| SDK | 最低 API 21，目标 API 34，符合 Android 9 API 28 的最低版本条件 |
| 处理器 | 仅 armeabi-v7a，[46 个原生库](armv7.txt)的 ELF 文件头均确认为 32 位 ARM |
| 签名 | Android SDK Build Tools 34.0.0 的 [apksigner 全版本检查](signature.txt)显示 v1、v2、v3 通过，[仅 API 28 检查](signature-api28.txt)显示 v3 通过，单一签名者 XBMC Foundation |
| 证书 SHA-256 | `f517b44b5db5e62a6c1ec55ba47526db7de0d61f6ba26a7987520e293499b8d5` |

全版本检查对 5 个 META-INF 元信息条目有 JAR 签名警告，限定 API 28 的 v3 检查无此警告。原始[安装包信息](badging.txt)、[应用清单](manifest.txt)及[下载目录快照](index.html)均保存在本目录。在此目录执行 `shasum -a 256 -c sha256.txt` 可重新对照官方数据。

## Android 9 与权限

- 安装包要求横屏，蓝牙、触摸屏、麦克风、USB 主机、Wi-Fi 和 Leanback 为可选硬件或软件特性。默认电视应用入口不要求原生小米桌面停用。
- 清单申请外部存储写入，aapt 还列出隐含外部存储读取权限。另有网络访问与状态、蓝牙、开机广播、音频设置、录音和电视节目表读写。声明权限不代表已获授权。建议普通安装，避免一键授予所有权限，播放已审核文件时再按需处理读写权限。仅观看视频无需主动授权麦克风。
- 清单另列 [MANAGE_EXTERNAL_STORAGE](https://developer.android.com/reference/android/Manifest.permission#MANAGE_EXTERNAL_STORAGE)，Android 从 API 30 引入此项，Android 9 不具备该权限开关。
- 清单中有网络播放入口。要限制内容来源，应在实际配置中限定审核目录、外部源和插件，并核对用户可见的菜单。

## 性能验收边界

[Kodi 官方 Android 硬件要求](https://kodi.wiki/view/Android_hardware#Basic_requirements)列出支持 NEON 的 ARM 处理器，流畅播放高清视频通常依赖硬件解码。文档没有给 Android 单独规定固定的最低运行内存。此 APK 中全部文件的解压体积约 138 MiB，该数值不能用于推算运行内存。

这台电视配备 2 GB RAM，前次可用内存约 678 MiB。静态检查仅确认 SDK、文件完整性、签名和 ABI 匹配。真机仍需检查 CPU 指令特性、遥控操作、Kodi 空闲及播放时的 PSS、系统可用内存和播放稳定性。先用家长批准的英语原声样片验证音轨和字幕，再根据实际片源测试分辨率、编码和码率。屏幕支持 4K 不代表所有 4K 文件都能顺畅播放。
