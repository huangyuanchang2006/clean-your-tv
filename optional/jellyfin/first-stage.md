# CleanYourTV · 家庭英语电视

## 采用范围

选用 [CleanYourTV](https://github.com/Gathin23/cleanyourtv/tree/2e51b2920d3c1162cdc1cbbcb760ff745a34e29a) 的桌面，源码版本 3.8，MIT 许可。最初的 Gath23/tv-vl 返回 404，无法确认两个地址的关系。已按用户选择切换来源。

| 需求 | 实现方式 | 验收条件 |
|---|---|---|
| 无推荐首页 | 本地桌面，固定媒体入口，隐藏未批准应用，关闭自动填充 | Home 和开机后检查首屏 |
| 英语内容 | 候选 Jellyfin 服务端仅挂载家长审核通过的目录，电视客户端使用受限账户 | 不显示未批准内容，1–2 次按键进入 |
| 语言 | 英语音轨优先，中文字幕按需选择 | 用含双音轨及中文字幕的授权样片实测 |
| 保留基础功能 | 小米设置、输入源、蓝牙和遥控服务保持原状 | 按键、长按音量、HDMI 音画、返回和设置均正常 |
| 开屏广告 | 将冷启动、唤醒、首页、应用内广告分别记录 | 只对有证据的来源进行单项可逆测试 |

隐藏图标不能阻止语音和其他应用跳转。内容准入由媒体库权限和审核目录控制。未取得家长批准的素材前，媒体库保持为空。SmartTube 不默认进入儿童首页。Mac 承担构建和管理，如果兼作媒体服务器，播放时需要在线。

## 小米适配依据

本机 Android 9 API 28，桌面最低 API 26，Java 17 构建。源码未见原生 .so 库，最终以 APK 为准。官方不提供预编译包。仅编译 launcher，跳过会改默认桌面的 build-and-install.sh，跳过批量停用脚本。默认包名 com.gathin.tvhome。初测不授予辅助功能、位置、通知读取或写安全设置权限。

[同平台记录](https://github.com/Gathin23/cleanyourtv/blob/2e51b2920d3c1162cdc1cbbcb760ff745a34e29a/examples/xiaomi-mitv-astp0/README.md) 的 24.7.4.3982 与本机备份一致。实机只读查询确认 HDMI 1–3 分别为 HW5、HW6、HW7，AV 1 为 HW1，EXTSRC_PLAY 解析到小米 ExternalSourceActivity。配置中的 23、24、25、2 来自上游，仍需验证实际切换。其他固件报告辅助功能拦截 Home 可能影响长按音量。先保留原桌面，不照搬其他固件的停用清单。

## 回退与测试顺序

1. 安装前确认新包不存在，记录 HOME 和停用清单。先单独打开测试桌面，保持原生桌面启用。
2. 用遥控器检查方向、确认、返回、音量长按和设置。记录 HDMI 画面与声音。仅在独立测试通过后尝试设置默认 HOME。
3. 若出现异常，用下方命令直接打开原桌面。只有更改过默认 HOME 才需运行第二条。检查最后一条返回原生入口，再考虑撤销新增的测试应用。不要恢复出厂设置。

```bash
# TV 为 adb devices 中这台电视的地址和端口
adb -s "$TV" shell am start -n com.mitv.tvhome/.MainActivityUserMode
adb -s "$TV" shell cmd package set-home-activity --user 0 com.mitv.tvhome/.MainActivityUserMode
adb -s "$TV" shell cmd package resolve-activity --brief --user 0 -a android.intent.action.MAIN -c android.intent.category.HOME
```

[应用状态基线](Phase-2-Step-3.md) · [候选配置](mulan-home.json)

## 2026-12-25 实测进度

- 从固定提交编译 3.8，版本码 17，373 项测试通过。APK 为 633577 字节，v2 签名通过，无 .so 文件。按上游配置使用本地调试签名，不用于公开分发。
- 已验证目标为 mulan，安装前未发现 com.gathin.tvhome。单独安装成功，未运行上游接管脚本。已写入候选配置，启动后 4 秒前台仍为 com.gathin.tvhome/.MainActivity。待核对可见图标。
- HOME 候选增加到三个，默认仍是 com.mitv.tvhome/.MainActivityUserMode。安装后停用列表仍只有原先的遥控包。没有开启辅助功能，没有修改系统包。
- Mac 已建立空目录「英语媒体库/已审核」和「英语媒体库/待审核」，尚未部署媒体服务。以后只接入「已审核」。不要在本地浏览器入口放入未经审核的内容。
- 尚待验证实际遥控器、设置、音量、HDMI、重启、广告和播放。若需撤销本次新增应用，先确认原桌面恢复并备份新应用配置，再运行下方命令。此命令删除新应用及其数据。

```bash
adb -s "$TV" uninstall com.gathin.tvhome
```
