# 开机和唤醒后回到 CleanYourTV

**已部署开机与唤醒版，未启用下方无障碍方案。** 固件 24.7.4.3982 的系统记录显示，待机时 PowerManagerService 请求休眠，系统随即强停 `com.ts.launcher`，唤醒时恢复小米的 BootActivity，稍后显示小米首页。期间系统没有重启。默认 HOME 仍正确。

## 已做的修改

第一轮用 `bash scripts/build-home.sh xiaomi-standby` 构建同签名更新包。启用上游的 `-PlauncherProcessName=:home`，让桌面运行在 `com.ts.launcher:home`。同类小米固件有[待机兼容记录](https://github.com/Gathin23/cleanyourtv/blob/2e51b2920d3c1162cdc1cbbcb760ff745a34e29a/examples/redmi-mitv-mftp0/debloat.txt#L43-L49)。本地核对了签名、权限和安装包内容，只有清单的进程名变化。374 项单元测试通过。覆盖安装后已核对新进程、四格桌面焦点、默认 HOME、原配置和原无障碍服务列表。

**第一轮实测未解决。** 本机待机时也会强停带 `:home` 的进程，但约 260 毫秒后系统重新创建了该进程，没有重新显示首页。亮屏后先出现小米广告，随后停留小米桌面。

**第二轮用 `bash scripts/build-home.sh xiaomi-wake`。** 现用 [FamilyWake](../../launcher/wake/FamilyWake.java) 随应用进程注册亮屏监听，在亮屏后约 0.9 秒请求一次首页。关屏或在家庭桌面收到普通按键时撤销待执行的请求。系统完成启动时也会检查一次。只在本型号 Android 9 且本应用仍为默认桌面时生效，不轮询、不监听通知、不接管按键。Mac 无需常驻。该版通过现有 374 项单元测试，已核对 APK 签名、权限清单和真机服务状态。测试套件不覆盖小米系统的电源行为。

**实测结果**　用户确认四格版待机唤醒时广告消失，小米首页短暂闪现后自动进入 CleanYourTV。实机记录的亮屏与回首页请求间隔约 0.93 秒。后续双入口版本沿用本逻辑。冷启动和多轮稳定性尚未验证。

经用户同意，已把 `system boot_ad_switch` 从不存在改为 `0` 并读回。未改其他广告项和原厂组件。仅恢复广告开关原状时，先确认当前值仍为本次设置的 0，再执行 `adb -s "$TV" shell settings delete system boot_ad_switch`。

本次私有快照保存在项目的 `.local/power-on/20261225-124216/`。回退时核对电视和签名，用 `adb -s "$TV" install -r .local/power-on/20261225-124216/original.apk` 覆盖安装原版，随后确认 Home。无需清数据或改 U 盘。不要在已有后续更新时直接降级。

## 备用配置（未应用）

[候选文件](mulan-home.json)基于[原配置](../../mulan-home.json)，只增加两项。当前家庭版 APK 已声明 HomeKeyService，配置在该无障碍服务启用并加载后生效。单独复制文件无法启用服务。

| 配置 | 作用 |
| --- | --- |
| `power_on_home_always: true` | 在开机初期服务连接时，或收到亮屏事件后，约 0.8 秒发起一次回首页请求。也会覆盖上次停留的 HDMI 或应用。 |
| `key_filter: false` | 让服务加载配置后不再过滤遥控器按键。保留系统的 Home 行为，降低长按音量不能连续调节的风险。 |

此方案没有开启持续重定向，仍允许家长手动进入小米桌面。服务在开机三分钟后才首次连接、被固件停用、未收到亮屏事件或小米桌面更晚启动时，单次跳转可能无效。关闭按键过滤后，服务也可能无法察觉唤醒后立即在其他应用按下的键。须检查快速操作会不会被打断。它不提供密码保护。

## 下次连接时的顺序

1. 家人空闲时，核对设备型号、固件、当前用户、系统默认 HOME、前台页面和服务状态。冷启动与待机唤醒分开观察，先检查系统是否已有可用的开机默认页面设置。若仅为系统设置问题，优先通过系统修复。
2. 只有默认 HOME 仍为 `com.ts.launcher/com.gathin.tvhome.MainActivity` 且开机落点异常时，才试本方案。先备份电视实际的 `/sdcard/Android/data/com.ts.launcher/files/config.json` 和服务启用状态。若实机配置与原配置不同，只合并上表两项，保留其他设置。检查是否有开机启动其他应用的规则冲突。
3. 核对并说明无障碍权限后，仅启用 CleanYourTV 的「主页键」服务 `com.ts.launcher/com.gathin.tvhome.HomeKeyService`。如果原先已启用，单独重新加载该服务。保留其他所有无障碍服务，不授予通知访问或修改安全设置的权限。不要停用小米桌面。
4. 确认服务确实已绑定。断开 Mac，分别从首页、Kodi 和 HDMI 待机再唤醒，并独立检查冷启动。按 [PRD](../../PRD.md) 验收，重点记录小米桌面是否闪现、是否又被拉回、长按音量和唤醒后立即操作表现。
5. 若仍停在小米桌面，先区分服务未绑定、系统没发亮屏事件和厂商桌面更晚启动。不要反复写默认 HOME，也不要用常驻循环强拉首页。若启用后影响正常操作，恢复原配置和该服务原先的启用状态，重新加载并确认 Home、音量、HDMI 正常。

## 依据

- 当前项目固定的 [HomeKeyService](https://github.com/Gathin23/cleanyourtv/blob/2e51b2920d3c1162cdc1cbbcb760ff745a34e29a/launcher/app/src/main/java/com/gathin/tvhome/HomeKeyService.java) 与 [同型号记录](https://github.com/Gathin23/cleanyourtv/blob/2e51b2920d3c1162cdc1cbbcb760ff745a34e29a/examples/xiaomi-mitv-astp0/README.md)。同固件记录主要验证输入源，长按音量问题来自另一固件，不能代替本机验证。
