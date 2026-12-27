# CleanYourTV · 系统应用审核

**Phase 2 · Step 3 已完成**　2026-12-25 · 小米电视 A Pro 55（L55MA-AP）· 用户 0

**本轮没有通过停用验证的包。** 电视和备份保持原状。优先保护 Home 键、遥控器、信号源、音量、设置和 ADB 恢复通道。没有重启电视或测试真实广告播放。

| 分类 | 数量 | 本轮决定 |
| --- | ---: | --- |
| KEEP | 62 | 必须保留现状，含原本停用的 1 个包。部分系统配套包因无明确改动收益而保留。 |
| DISABLE | 0 | 暂无。还没有包同时具备明确的去广告收益、依赖验证和回退测试。 |
| OPTIONAL | 9 | 按家庭需求评估。媒体应用可以优先从将来的首页白名单排除。 |
| UNKNOWN | 3 | 已找到部分组件，具体用途或停用影响待核实。 |

## 先保护桌面和遥控器

- **默认桌面**　备份和真机 HOME 查询都指向 `com.mitv.tvhome/.MainActivityUserMode`，优先级为 0。另一项 `com.android.tv.settings/.system.FallbackHome` 优先级为 −1000，是系统回退入口。没有发现已验证的替代桌面。新桌面通过真机启动、Home 键和重启测试前，保留原生桌面及其组件。
- **遥控器**　`com.xiaomi.mitv.remotecontroller.service` 在备份时就已停用，原因未知。运行中的蓝牙遥控和按键接收服务归属另一个包 `com.duokan.airkan.tvbox`。本轮没有实测遥控器按键。
- **第三方包**　6 个包中，`com.mitv.codec.update` 和上述已停用的遥控包与系统使用相同的 UID 1000。UID 是 Android 给进程分配的身份编号。共享身份提示需要谨慎，但不能单凭它判断依赖关系。

## 广告线索与证据边界

以下是包管理器登记的组件名。斜杠左边的包才是组件所属应用，类名里的其他包名可能来自复用的代码。

| 所属包 | 登记的组件示例 | 判断 |
| --- | --- | --- |
| `com.mitv.tvhome` | `.ads.pushad.PushAdReceiver`、`.receiver.AdFrequencyControlReceiver` | 桌面有广告相关代码，仍须保护 HOME。 |
| `com.mitv.mivideoplayer` | `com.mitv.tvhome.ads.pushad.PushAdReceiver` | 播放器中也有同名接收器，单看类名会误判来源。 |
| `com.duokan.videodaily` | `com.xiaomi.ad.internal.server.AdReceiver` | 可能与短视频广告有关。 |
| `com.xiaomi.mitv.appstore` | `com.xiaomi.ad.internal.server.AdReceiver` | 商店也有同名接收器。 |
| `com.ktcp.video` | `com.tencent.qqlivetv.start.ad.AdAlarmReceiver` | 应用启动与整机冷启动要分开验证。 |

**冷启动广告来源仍未确定。** 注册接收器只表明存在相关入口。运行中的服务绑定能证明采样时有调用关系，无法覆盖开机早期、按需启动或所有跨应用调用。没有证据表明停用统计、云控或推送包能消除开屏广告。

下一步建议只记录一次真实冷启动，区分厂商标志、进入桌面、打开媒体应用三个时点。记下广告开始和结束时画面所处的阶段，再对照可用的系统启动日志。待机唤醒要单独记录。不要为取证先改包状态。

## 清单核对

读取 `~/CleanYourTV/backup/` 下的五份文件。每份包清单都检查了格式和重复项，并与 ADB 实时结果按包名比对。未将原始属性或日志复制到项目。

| 备份 | 结果 |
| --- | --- |
| `packages-all.txt` | 74 个，和用户 0 的可见包集合一致。 |
| `packages-system.txt` | 68 个，和系统包查询一致。 |
| `packages-third-party.txt` | 6 个，和第三方包查询一致。两组无交集，合并后恰好覆盖全部 74 个。 |
| `packages-disabled.txt` | 1 个，与真机一致。另 73 个均在启用列表中。 |
| `original-launcher.txt` | 解析出的 HOME 组件与真机一致。 |

另有 3 条包管理器记录未出现在这 74 个可见包中。用户 0 下，`com.mitv.gallery` 和 `com.xiaomi.tv.gallery` 标为 `hidden=true`，`com.xiaomi.mi_connect_service` 标为 `hidden=false`，后者未列出的原因待核实。三者单列为待查记录，维持原状，不计入下表，也不把隐藏等同于停用。

## 逐包审核

版本、UID 和状态取自本次真机查询。下表将 `pm list packages -e` 中且 `enabled=0` 的包记为“默认启用”。组件名、绑定关系和运行记录来自系统诊断输出。功能描述和保留建议属于审核判断，未逐一启动应用测试。

### KEEP · 62 个

| 包名 | 类型 | 版本 | UID | 用户 0 | 依据及建议 |
| --- | --- | --- | ---: | --- | --- |
| `com.mitv.tvhome` | 系统 | 4.9.613 | 1000 | 默认启用 | 当前 HOME，语音进程绑定其 ContextService，另有播放服务。保留整个包及入口。 |
| `com.android.tv.settings` | 系统 | 1.0 | 1000 | 默认启用 | 包含 FallbackHome 和设备设置，保留系统回退入口。 |
| `com.xiaomi.mitv.settings` | 系统 | 3.0 | 1000 | 默认启用 | 有显示声音、蓝牙配对界面，SystemInitService 在运行。 |
| `com.xiaomi.mitv.systemui` | 系统 | 2024.05.22.1025 | 1000 | 默认启用 | MiTVSystemUIService 在运行，注册 ARC 音量变化接收器。 |
| `com.android.systemui` | 系统 | 9 | 10011 | 默认启用 | Android 系统界面，保留与小米界面并存的配置。 |
| `com.droidlogic.tvinput` | 系统 | 1.0 | 1000 | 默认启用 | 系统绑定 Hdmi1–4InputService、ArcInputService 和 SPDIFInputService。 |
| `com.droidlogic` | 系统 | 9 | 1000 | 默认启用 | 运行 DroidLogicPowerService、DialogBluetoothService 等平台服务。 |
| `mitv.service` | 系统 | 1.1.0 | 1000 | 默认启用 | TvServer 和 TvSettingService 在运行，涉及电视基础服务。 |
| `com.xiaomi.mitv.tvplayer` | 系统 | 1.3.1 | 1000 | 默认启用 | 有 ExternalSourceActivity、SourceEventReceiver 和 BleIrService，保护信号源切换。 |
| `com.android.bluetooth` | 系统 | 9 | 1002 | 默认启用 | 系统和设置等进程绑定蓝牙服务，涉及遥控和音频。 |
| `com.duokan.airkan.tvbox` | 系统 | 2.0.05 | 1000 | 默认启用 | 运行 BluetoothRcService、RCDaemon、ReceiveKeyUDTService，涉及遥控按键。 |
| `com.xiaomi.mitv.remotecontroller.service` | 第三方 | 2.7.5 | 1000 | **已停用** | 唯一原已停用包，保留停用状态。另一个包正在提供同类服务。 |
| `com.xiaomi.mitv.tvpush.tvpushservice` | 系统 | 1.5 | 1000 | 默认启用 | Airkan 进程绑定其 TVMQTTPushService，且有安装白名单组件。 |
| `com.xiaomi.mitv.tvmanager` | 系统 | 2.7.24 | 1000 | 默认启用 | 运行 CentralService 和 MitvNetworkExtService，涉及系统管理和遥控。 |
| `com.xiaomi.tvqs` | 系统 | 1.1.33 | 1000 | 默认启用 | 系统和 xiaomi.tvservice 进程均绑定 MitvPerfService。 |
| `com.xiaomi.voicecontrol` | 系统 | 5.12.0.7 | 1000 | 默认启用 | 系统绑定 VoiceAccessibilityService，蓝牙进程绑定其 UiService。 |
| `com.xiaomi.wakeupservice` | 系统 | 1.1.1.6 | 1000 | 默认启用 | 与语音控制进程相互绑定，保护唤醒功能。 |
| `com.sohu.inputmethod.sogou.tv` | 系统 | 7.4.83.240327 | 10030 | 默认启用 | 当前默认输入法 SogouIME，系统正绑定。 |
| `com.xiaomi.mitv.smartpanel` | 系统 | 1.0.114 | 1000 | 默认启用 | 有 USBReceiver 和 TVLockReceiver，保护 USB 与电视锁功能。 |
| `com.xiaomi.mitv.smartshare` | 系统 | 2.40.645.0612.cn | 1000 | 默认启用 | 正运行 AirPlay、DLNA 服务，应用商店还绑定其 MessengerService。 |
| `com.xiaomi.miplay` | 系统 | 2.6.22 | 1000 | 默认启用 | 语音控制进程绑定 MiTVHostService，可能影响设备联动。 |
| `com.xiaomi.mitv.appstore` | 系统 | 2.24.0 | 1000 | 默认启用 | 原生桌面绑定 RemoteUpgradeService，保留应用管理功能。 |
| `com.xiaomi.mitv.upgrade` | 系统 | 1.1.2 | 1000 | 默认启用 | UpgradeService 在运行，保留固件更新能力。 |
| `com.xiaomi.setupwizard` | 系统 | 1.01.013 | 1000 | 默认启用 | 有 BootGuideActivity 和登录引导，保留系统初始化路径。 |
| `com.xiaomi.account` | 系统 | 2.3.144 | 1000 | 默认启用 | 有 BootLoginActivity，保留账号登录链路。 |
| `com.xiaomi.account.auth` | 系统 | 1.3 | 10029 | 默认启用 | 有授权界面 AuthorizeActivity，保留账号授权。 |
| `com.xiaomi.mitv.mediaexplorer` | 系统 | 5.0.12 | 1000 | 默认启用 | 正运行 DMScannerService，绑定 AirkanVideoService，保护本地媒体浏览。 |
| `com.mitv.mivideoplayer` | 系统 | 3.22.421 | 10015 | 默认启用 | 有 VideoPlayerActivity，保留视频打开和播放能力。 |
| `com.mitv.codec.update` | 第三方 | 4.2 | 1000 | 默认启用 | 有 mivideoplayer_lib_update.LibUpdateService，保护播放库更新。 |
| `com.droidlogic.imageplayer` | 系统 | 1.0 | 10031 | 默认启用 | 有 FullImageActivity，保留图片打开方式。 |
| `com.xm.webcontent` | 系统 | 3.19 | 10033 | 默认启用 | 有 WebViewActivity 和 DownloadManagerReceiver，保留网页和下载入口。 |
| `android` | 系统 | 9 | 1000 | 默认启用 | Android 框架资源与核心服务。 |
| `android.ext.services` | 系统 | 1 | 10013 | 默认启用 | 系统绑定通知助手 Assistant。 |
| `android.ext.shared` | 系统 | 1 | 10027 | 默认启用 | Android 共享扩展，保留框架配套组件。 |
| `com.android.shell` | 系统 | 9 | 2000 | 默认启用 | 保留 ADB 命令行管理和恢复通道。 |
| `com.android.providers.settings` | 系统 | 9 | 1000 | 默认启用 | 系统配置存储。 |
| `com.android.inputdevices` | 系统 | 9 | 1000 | 默认启用 | 系统输入设备支持。 |
| `com.android.companiondevicemanager` | 系统 | 9 | 10028 | 默认启用 | 配套设备管理，保留外设关联能力。 |
| `com.android.packageinstaller` | 系统 | 10.5.1 | 10002 | 默认启用 | 有 InstallStart，保留 APK 安装入口。 |
| `com.android.defcontainer` | 系统 | 9 | 10006 | 默认启用 | 系统安装容器配套组件。 |
| `com.android.providers.downloads` | 系统 | 9 | 10005 | 默认启用 | 系统下载服务，保留应用下载链路。 |
| `com.android.externalstorage` | 系统 | 9 | 10009 | 默认启用 | 外部存储访问，保护 USB 文件读取。 |
| `com.android.providers.media` | 系统 | 9 | 10005 | 默认启用 | 媒体索引与访问。 |
| `com.android.providers.tv` | 系统 | 9 | 10016 | 默认启用 | 电视节目及频道数据，有 BootCompletedReceiver。 |
| `com.android.providers.userdictionary` | 系统 | 9 | 10003 | 默认启用 | 输入法词典支持。 |
| `com.android.webview` | 系统 | 66.0.3359.158 | 10024 | 默认启用 | 系统内嵌网页渲染。 |
| `com.android.htmlviewer` | 系统 | 9 | 10026 | 默认启用 | 系统 HTML 查看入口。 |
| `com.android.certinstaller` | 系统 | 9 | 10020 | 默认启用 | 证书安装入口。 |
| `com.android.captiveportallogin` | 系统 | 9 | 10018 | 默认启用 | 需要网页认证的网络登录支持。 |
| `com.android.pacprocessor` | 系统 | 9 | 10019 | 默认启用 | 网络自动代理配置支持。 |
| `com.android.proxyhandler` | 系统 | 9 | 10007 | 默认启用 | 代理处理配套组件。 |
| `com.android.vpndialogs` | 系统 | 9 | 10010 | 默认启用 | VPN 授权与确认界面。 |
| `com.android.location.fused` | 系统 | 9 | 1000 | 默认启用 | 系统绑定 FusedLocationService。 |
| `com.android.statementservice` | 系统 | 1.0 | 10004 | 默认启用 | 系统链接验证配套服务。 |
| `com.android.se` | 系统 | 9 | 1068 | 默认启用 | 安全元件配套服务，保留系统默认配置。 |
| `com.android.backupconfirm` | 系统 | 9 | 10000 | 默认启用 | 系统备份与恢复确认界面。 |
| `com.android.sharedstoragebackup` | 系统 | 9 | 10012 | 默认启用 | 共享存储备份组件。 |
| `com.android.wallpaperbackup` | 系统 | 9 | 1000 | 默认启用 | 壁纸备份组件，维持系统默认配置。 |
| `com.android.wallpapercropper` | 系统 | 9 | 10001 | 默认启用 | 壁纸裁剪界面，保留桌面配套功能。 |
| `com.android.cts.ctsshim` | 系统 | 8.1.0-4396705 | 10025 | 默认启用 | 系统兼容性测试占位包，保持原状。 |
| `com.android.cts.priv.ctsshim` | 系统 | 8.1.0-4396705 | 10008 | 默认启用 | 特权兼容性测试占位包，保持原状。 |
| `com.android.smspush` | 系统 | 9 | 10021 | 默认启用 | 系统 WAPPushManager，未发现与电视广告的直接关联。 |

### OPTIONAL · 9 个

| 包名 | 类型 | 版本 | UID | 用户 0 | 依据及建议 |
| --- | --- | --- | ---: | --- | --- |
| `com.mitv.shoplugin` | 第三方 | 6.8.24 | 10034 | 默认启用 | 有 TVTaoService 和交易页面。若不用购物功能，先查桌面购物入口的调用关系。 |
| `com.duokan.videodaily` | 系统 | 2.7.5.8 | 10037 | 默认启用 | 有 VideoClipMainActivity 和 MiTVPlayService。若不用短视频，先核实桌面播放调用。 |
| `com.ktcp.video` | 第三方 | 20.6.0.2009 | 10038 | 默认启用 | 有腾讯视频相关组件及语音搜索入口，按家庭内容白名单决定是否展示。 |
| `com.xiaodianshi.tv.yst` | 第三方 | 1.9.0.2 | 10014 | 默认启用 | 有主界面和投屏入口 ProjectionEntryActivity，按内容白名单和投屏需求决定。 |
| `com.xiaomi.mitv.karaoke.service` | 系统 | 2.0.3 | 1000 | 默认启用 | 有 KaraokeService 和 PuremicVoiceService，按 K 歌及麦克风需求评估。 |
| `com.xiaomi.gamecenter.sdk.service.mibox` | 系统 | 4.6.0 | 1000 | 默认启用 | 有游戏 SDK 的 Service4SDK，先核实已用游戏及登录依赖。 |
| `com.xiaomi.wfdsinkhelperservice` | 系统 | 9 | 1000 | 默认启用 | 有 WfdSinkHelper，按无线投屏需求评估。 |
| `com.xiaomi.mitv.healthdiagnosis` | 系统 | 1.0 | 1000 | 默认启用 | 有诊断主界面，建议保留以方便排障。 |
| `com.android.printspooler` | 系统 | 9 | 10023 | 默认启用 | 打印队列，按打印需求评估，去广告无直接收益。 |

### UNKNOWN · 3 个

| 包名 | 类型 | 版本 | UID | 用户 0 | 依据及建议 |
| --- | --- | --- | ---: | --- | --- |
| `com.mitv.cloudcontrol` | 系统 | 1.0.11 | 1000 | 默认启用 | 有 BootReceiver，无法确定接收哪些配置及停用影响。 |
| `com.miui.analytics` | 第三方 | 5.14.0 | 10032 | 默认启用 | 有 OneTrackService 和 MarketingDistrictService，未证实与开屏广告的因果关系。 |
| `com.miui.tv.analytics` | 系统 | 2.0.05 | 10022 | 默认启用 | xiaomi.tvservice 绑定其 DataCollectorService，且该包进程绑定蓝牙 HID 服务。需核实调用影响。 |

## 复核与回退注意事项

下面的 Bash 命令只读。Mac 上已经授权并连接电视时，输入 `adb devices -l` 中这台电视的第一列，避免选错设备。

```bash
adb devices -l
printf '输入电视的 ADB 序列号（局域网地址和端口）> '
read -r TV
if [ -n "$TV" ] && [ "$(adb -s "$TV" get-state)" = device ]; then
  adb -s "$TV" shell pm list packages -d --user 0
  adb -s "$TV" shell cmd package resolve-activity --brief --user 0 \
    -a android.intent.action.MAIN -c android.intent.category.HOME
  adb -s "$TV" shell cmd package query-activities --brief --user 0 \
    -a android.intent.action.MAIN -c android.intent.category.HOME
fi
```

后续改动前要重新核对目标包和组件的状态。本机 `pm help` 列有 `default-state`。原值为 0 时，应恢复清单默认值。直接用 `enable` 会把状态设为显式启用（1）。唯一原已停用包的值是 2，与 `disable-user` 设置的 3 不同，保持原值。上述状态快照不能恢复应用数据或固件。

包类别与查询选项见 [Android 官方 ADB 文档](https://developer.android.com/tools/adb#pm)。状态值见 [Android PackageManager 常量定义](https://developer.android.com/reference/android/content/pm/PackageManager#COMPONENT_ENABLED_STATE_DEFAULT)。
