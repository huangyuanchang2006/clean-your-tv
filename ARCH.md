# Clean Your TV 架构

[返回首页](README.md) · [单独查看 SVG](docs/architecture.svg) · [家长操作指南](家长使用说明.md)

这套方案把**视频文件留在 U 盘，播放和计时放在电视上**。手机只在家长需要查看或操作时参与。电视已接受的单集授权由 Kodi 继续执行，家长可以关掉 Safari。

![家庭电视架构。蓝色为 USB 播放路径，绿色为计时和手机控制路径。](docs/architecture.svg)

## 运行环境

| 位置 | 技术栈 | 作用 |
| --- | --- | --- |
| 电视首页 | Android、Java、CleanYourTV 定制桌面 | 通过 Android Intent 打开 USB 片库，按需发送广播启动计时。 |
| 电视播放器 | Kodi 21.3 Omega、Estuary、官方简体中文包、BasePY | 提供缩略图墙、筛选、拼音输入、解码和续播。 |
| Kodi 内部 | Python 3 插件、Kodi Player 回调与本机 JSON-RPC | 递归汇总文件、恢复焦点、处理单集授权和结束事件。 |
| 电视计时器 | [SammyLin/tv-timer v1.16](https://github.com/SammyLin/tv-timer/releases/tag/v1.16) 原版 Android 应用 | 保存观看额度、显示选人页和倒计时，提供手机网页与 HTTP 接口。 |
| 家长手机 | iPhone Safari | 访问电视上的管理页，查看状态、加时和停止。没有单独的 iOS 客户端依赖。 |

**为什么不用另配服务器？** Kodi 直接读 U 盘，网页由 TV Timer 自带的 HTTP 服务提供。Kodi 使用电视本机地址，手机使用电视在家庭网络中的地址。电脑只参与构建、安装或诊断。可选的 Jellyfin 播放路径另需媒体服务器。

## 从首页到片尾

### 1. 打开片库，按需开始计时

首页短按确认打开 Kodi。长按确认时，[FamilyHome.java](launcher/FamilyHome.java) 还会向 TV Timer 的 BootReceiver 发送显式广播。这样做是因为实测小米系统会在离开 TV Timer 主界面时强停带悬浮窗的应用。广播路径允许选人页覆盖已打开的 Kodi。

[唤醒逻辑](launcher/wake/) 和默认 HOME 处理属于桌面。设备移植时需单独测试遥控器长按、待机恢复和后台存活，不能仅凭 Android 版本推断兼容。

### 2. 汇总目录，交给 Kodi 筛选

[service.py](kodi/plugin.video.cytusb/service.py) 把桌面入口转到 USB 片墙，并处理挂载变化和焦点。[catalog.py](kodi/plugin.video.cytusb/catalog.py) 递归读取移动卷、去重和排序。[wall.py](kodi/plugin.video.cytusb/wall.py) 把结果一次性交给 Kodi，保留真实播放路径和旧链接兼容映射。

原生筛选只作用于当前列表。实测根目录直接浏览只有 7 个目录，汇总后同一列表覆盖了 666 个 MP4。这个数字是一次盘点结果。片墙菜单键调用 Estuary 的筛选控件，清空后按原影片标识恢复位置。没有额外搜索数据库，也不需要移动原文件。

### 3. 授权本集，直到文件自然结束

[遥控器映射](scripts/episode/cyt-episode.xml) 在全屏播放时通知 [EpisodePlayer](kodi/plugin.video.cytusb/episode_kodi.py)。它检查 USB 来源、当前文件、队列、循环和自动连播，再交给 [Episode](kodi/plugin.video.cytusb/episode.py) 验证家长密码和限时会话。

| 事件 | 处理 |
| --- | --- |
| 授权成功 | 绑定当前文件和本次播放，密码只在插件内存中临时使用。已有多项队列、循环或连播时拒绝启用，保留原设置。 |
| 暂停、继续、快进、回看 | 同一文件继续有效。TV Timer 独立倒计时，剩余至最后一分钟时按需加 5 分钟，不修改每日上限，不跨越预设锁定时间加时。 |
| 自然结束 | 收到 `onPlayBackEnded()`，核对会话与播放代次，发送一次停止指令并检查返回状态。 |
| 主动停止、换片、播放错误或取消 | 撤销本集许可。若已临时加时，尝试结束原计时以清除额外余量。 |
| 家长提前停止或接口失联 | 检测到会话变化后撤销许可。无法确认停表时提示家长检查，不盲目重复发送命令。 |

这里的“一集”指一个文件。同一文件包含多集时只能识别文件结尾。原版没有唯一会话编号，同一人快速重开、并发操作或进程突然退出仍有风险。当前方案不能充当整机锁。

## 两条控制路径

- **电视内部**　Kodi 访问 `127.0.0.1:8765`，通过 `GET /api/state` 读取状态，使用带家长密码的 `POST /api/do` 执行验证、加时或停止。
- **家庭网络**　手机访问 TV Timer 显示的网址。原版网页使用 HTTP，状态与历史允许免密查询。仅限可信局域网，未实现异地控制。请勿将该端口映射到公网。

## 构建与验证

桌面基于 [Gathin23/cleanyourtv 固定提交](https://github.com/Gathin23/cleanyourtv/tree/2e51b2920d3c1162cdc1cbbcb760ff745a34e29a)，附[上游 MIT 许可](docs/CleanYourTV-upstream-LICENSE.txt)。[构建脚本](scripts/build-home.sh) 需要将该版本置于 `build/upstream`，并准备 Android SDK、JDK 17、Gradle 离线依赖和自己的签名环境。不同签名无法覆盖现有桌面。另见 [Kodi 安装包核验](docs/kodi-package-check.md)。

在仓库根目录运行下面的模拟测试，无需电视或家长密码。

```sh
python3 -m unittest discover -s scripts/episode
```

实机验收分别核对视频是否停播、是否出现下一次播放、计时是否清空、电视是否回到选人页。已验证的环境为小米电视、Android 9、32 位 ARM、2 GB 内存。其他设备还需验证存储权限、悬浮窗、后台限制和遥控器映射。完整记录见 [PRD 第 9 节](PRD.md#9-2026-12-27-客厅复验)，恢复步骤见[维护清单](docs/maintenance.md)。
