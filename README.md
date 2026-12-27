# Clean Your TV

[家长使用说明](家长使用说明.md) · 首页长按确认启动计时，片墙按菜单筛选，全屏按菜单选择「看完本集」。

小米电视上的双入口桌面。家里看 U 盘影片，选 **USB 电影库**，按确认。电视本地运行 Kodi 和原版 TV Timer。日常播放无需电脑常开。左侧 Jellyfin 入口保留，使用它时需要另有媒体服务器在线。

**先看 [PRD 第 9 节及后续记录](PRD.md)**，以最近一次实机结果为准。第 8 节是首次部署记录。附加的长期目标不代表已启用，也不要把选人页当成整机锁。

## 改哪里

| 要排查的事情 | 从这里开始 | 关键约束 |
| --- | --- | --- |
| 首页、打开 USB、后台启动计时 | [FamilyHome.java](launcher/FamilyHome.java) · [唤醒代码](launcher/wake/) | 保留现有 HOME 包名、签名和双入口。小米可能强停从 TV Timer 主界面切走的进程。 |
| 片库入口、刷新、焦点 | [addon.xml](kodi/plugin.video.cytusb/addon.xml) · [service.py](kodi/plugin.video.cytusb/service.py) | 桌面打开 Kodi 的 USB 入口，后台将其转到片墙。此处还驱动按集计时，切换视图时保留。 |
| 跨目录汇总、缩略图、筛选 | [catalog.py](kodi/plugin.video.cytusb/catalog.py) · [wall.py](kodi/plugin.video.cytusb/wall.py) | 保留真实路径和旧链接兼容映射。让 Kodi 在完整列表上筛选，筛选后的位置与全库位置分开处理。 |
| 遥控器、播放事件、家长授权 | [按键映射](scripts/episode/cyt-episode.xml) · [episode_kodi.py](kodi/plugin.video.cytusb/episode_kodi.py) · [episode.py](kodi/plugin.video.cytusb/episode.py) | 全屏菜单键进入「看完本集」。只有自然结束算播完，已自动加时后取消还需撤销临时余量。 |
| 构建、唤醒与回退 | [构建脚本](scripts/build-home.sh) · [唤醒说明](optional/power-on/README.md) · [原桌面回退](CleanYourTV-MVP.md) | 构建依赖固定上游版本、本地 SDK 和原签名。先看说明，不在正在观看时切换。 |

## 本地验证

在项目根目录运行以下命令。模拟测试不访问电视，不使用家长密码。

```sh
python3 -m unittest discover -s scripts/episode
```

实机另验完整流程。分别记录电视画面、Kodi 播放事件、计时状态和手机结果。播放时长、媒体库条目数和缩略图命中数各自记录。不要用一次扫描的数量作为收录上限。

## 维护与恢复

- 先确认电视空闲。改动前备份正在使用的插件、按键映射、配置和安装包。按文件回退，保留后来新增的观看进度。
- 保留 U 盘目录和文件名。不要用旧的审批快照重新生成片库，也不要在现有环境重跑初装脚本。
- 不公开私有备份、签名、影片清单、家长密码或原始日志。`.local/` 和 `build/` 未纳入版本管理，其中有恢复所需材料。
- [维护与归档清单](docs/maintenance.md) 区分现用代码、一次性工具与历史资料。

## 公开版本与上游

本仓库保存家庭电视的定制代码、方案和实测记录。手机控制仅在可信家庭局域网内验证。请勿将 TV Timer 管理端口暴露到公网。

- 桌面基于 [Gathin23/cleanyourtv 固定版本](https://github.com/Gathin23/cleanyourtv/tree/2e51b2920d3c1162cdc1cbbcb760ff745a34e29a)，随附[上游 MIT 许可](docs/CleanYourTV-upstream-LICENSE.txt)。构建脚本要求该版本位于 `build/upstream`，还需本地 Android SDK、JDK 17、Gradle 离线依赖和自己的签名环境。不同签名不能直接覆盖已有桌面。
- 播放器使用 [Kodi](https://kodi.tv/)，详见[安装包核验](docs/kodi-package-check.md)。计时使用[原版 TV Timer v1.16](https://github.com/SammyLin/tv-timer/releases/tag/v1.16)。
- [早期方案](CleanYourTV-MVP.md) · [产品调研](CleanYourTV-Market-Research-2026-12-27.md) · [系统应用审核](Phase-2-Step-3.md) · [历史方案和维护清单](docs/maintenance.md)

不含家庭媒体、私有配置、设备备份、签名密钥和编译产物。文档中的实测结果对应特定电视与固件，初装和回退脚本需要先按实际环境核对。
