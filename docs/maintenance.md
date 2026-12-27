# 维护与归档清单

2026-12-27 · 保留现用文件和历史资料，仅按确认移除重复补丁。当前目录没有 Git 提交历史，清理前无法依赖版本库恢复。

## 按用途找文件

| 用途 | 文件 | 维护建议 |
| --- | --- | --- |
| 电视运行 | [桌面](../launcher/) · [Kodi 插件](../kodi/plugin.video.cytusb/) · [按键映射](../scripts/episode/cyt-episode.xml) | 配套保存。桌面用原版 TV Timer 的后台启动入口，Kodi 调用本机计时接口。升级 TV Timer 时先验两处。 |
| 重新构建桌面 | [构建脚本](../scripts/build-home.sh) · [整合补丁](../patches/mulan-family.patch) · [首页配置](../mulan-home.json) | 保留背景素材、唤醒补丁及原签名。脚本依赖本地上游工作树及 SDK，不能单靠 APK 复原。 |
| 诊断与实测 | [只读统计](../scripts/usb-audit.py) · [Kodi 状态](../scripts/kodi-status.py) · [回调与计时测试](../scripts/episode/) | USB 统计使用独立扩展名列表，不能代替逐路径核对。日志只留匿名数量和事件。 |
| 初装与迁移 | [stage.py](../scripts/wall/stage.py) | 从备份恢复旧续播路径、缩略图映射和插件登记。日常刷新由电视处理。 |
| 系统回退 | [系统应用审核](../Phase-2-Step-3.md) · [唤醒说明](../optional/power-on/README.md) · [切换工具](../切换电视桌面.command) | 保留原厂应用状态记录和撤回方法。旧应用清单不能直接用于新固件。 |
| 独立的 Jellyfin 入口 | [启动工具](../启动英语媒体库.command) · [旧方案](../optional/jellyfin/) | 保留可选入口及其脚本。不要把旧补丁套在当前双入口桌面上。 |
| 产品研究 | [市场调研](../CleanYourTV-Market-Research-2026-12-27.md) | 仅作研究参考。部署决策和验收结论见 [PRD](../PRD.md)。 |

## 待确认的历史材料

1. **旧审批快照工具** [kodi-library.py](../scripts/kodi-library.py) 假定首次快照恰好有 666 项，并要求单盘。已经不用它日常建库。建议只归档脚本，保留电视上的旧链接和续播数据。
2. **早期预截帧试验** [Frames.java](../scripts/wall/Frames.java) 与 [构建脚本](../scripts/wall/build-frames.sh) 只用于试验。建议成对归档。保留迁移工具和 Kodi 缩略图缓存。
3. **旧 Jellyfin 首版桌面补丁** 已位于 [optional/jellyfin](../optional/jellyfin/)，继续原地留档。删掉当前媒体服务器工具会影响左侧入口的使用和恢复。

已核对两份旧 Jellyfin 补丁内容完全相同，按家长确认只保留 optional 里的版本。需要还原时复制回 patches/ 下同名文件。

前两组是否移入历史目录，待家长确认。移动前检查脚本相对路径及文档链接。不要连带清理 `build/`、`.local/`、原盘、旧链接、数据库或密钥。

## 架构调整顺序

**优先收拢单集授权判断。** [episode_kodi.py](../kodi/plugin.video.cytusb/episode_kodi.py) 知道文件、播放代次和回调顺序，[episode.py](../kodi/plugin.video.cytusb/episode.py) 知道计时人、余量和加时。两处共同决定是否停表。建议把授权有效期及撤销条件放在同一个模块内，让现有 Kodi 代码只解释遥控器和播放事件。测试从用户动作出发，检查发出的加时与停止次数，尤其覆盖同人重开、陈旧片尾与写入超时。原版缺少唯一会话编号，整理代码本身无法消除所有竞态。

**其次收拢片库位置恢复。** 全库位置必须跟随文件标识。搜索结果的第几行只在筛选期间有意义。继续复用 Kodi 原生筛选，回归测试用同一批跨目录文件验证筛选、清空、重开与续播。不要维护第二套匹配规则。

以上是后续重构建议。电视实测、已部署内容与回退材料均以 [PRD](../PRD.md) 为准。
