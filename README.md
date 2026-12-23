# Uptime Kuma 通知实验室

商品目录被换成维护页，顾客下不了单，手机为什么没响？这个小实验可以把页面故障、检查时机和通知绑定分开看。由 WxPusher 团队独立制作，含自有产品介绍与 AI 辅助开发。非 Uptime Kuma 官方组件。

**测试成功却收不到告警？** [按手机上最后一条消息排查](./receipt-check.md)。从测试、故障、恢复三条摘要出发，分清监控没变红、规则没绑定和锁屏没提醒。

[下载单文件演练页](https://github.com/cicdworker/kuma-notification-lab/releases/download/v0.1.0/kuma-lab.html) · [查看源码](kuma-lab.html) · [下载与校验](https://github.com/cicdworker/kuma-notification-lab/releases/tag/v0.1.0) · [English](#english)

![两项监控都每分钟检查一次。商品维护页返回 200，关键字消失，第 2 分钟出现故障，第 3 分钟恢复](preview.png)

## 1. 双击 HTML，先猜手机会收到几条

先审阅文件，用桌面浏览器在本地打开 `kuma-lab.html`。无需安装、登录或输入任何凭据。它只用合成数据做计算，不读监控配置，也不发送请求。点击官网或教程链接才会打开外部页面。

两项监控在 00:00 都正常，00:10 换成故障页。都接受 200 到 299，第二项还要求源码中有 `catalog-ready`。这里假定两项都绑定通知，关闭连续故障重复提醒。点四个场景，对照逐次检查明细。

| 场景 | 模拟结果 | 改一个参数再看 |
| --- | --- | --- |
| 维护页仍是 200 | 01:00 关键字检查等待重试，02:00 故障，03:00 恢复。状态码检查保持正常 | 改成 503，两项都提醒 |
| 故障落在间隔内 | 00:45 已恢复，01:00 才检查。没有提醒 | 把间隔调到 30 秒，重试维持 0 次 |
| 重试时已恢复 | 01:00 失败，02:00 重试时已正常。没有进入故障状态 | 保持 60 秒间隔，把最多重试调到 0 次 |
| 两项一起报警 | 两次故障提醒加两次恢复提醒 | 把最多重试改成 2 次，看两项是否还会进入故障 |

模型参照 Uptime Kuma 2.5.0 的[重试逻辑](https://github.com/louislam/uptime-kuma/blob/2.5.0/server/model/monitor.js#L947-L970)和[状态变化判断](https://github.com/louislam/uptime-kuma/blob/2.5.0/server/model/monitor.js#L1385-L1443)。假设检查与重试间隔相同，忽略请求耗时、启动、维护时段、反向匹配和网络波动。这里的维护页只是站点返回的内容。通知预览是预计的变化次数，真实收件还取决于通知设置和设备状态。

## 2. 可选，用自己的 Kuma 验证同一地址

下载 [catalog.py](https://github.com/cicdworker/kuma-notification-lab/releases/download/v0.1.0/catalog.py)，审阅后用 Python 3.9 及以上版本运行。只适用于**直接运行在同一台测试机、共享回环地址**的 Kuma。容器默认有自己的回环地址，遇到这种情况先用离线页。不要更改绑定地址或把端口映射到公网。

```sh
python3 -I -B catalog.py
```

它只在 `127.0.0.1:8766` 提供合成页面，初始为 `ok`。不读取工作目录，不接受网页切换命令。端口占用时先停止演练，不要停掉其他服务。

在隔离测试实例中创建两个 GET 监控项，地址都用 `http://127.0.0.1:8766/catalog`，先取消所有默认通知。两项的检查和重试间隔都设为 60 秒，最多重试 1 次，连续失败重复提醒间隔为 0。保留 200 到 299 的成功范围。

- `lab-http` 选择 HTTP(s)。
- `lab-catalog` 选择 HTTP(s) - Keyword，关键字填 `catalog-ready`，不要开启反向匹配。

在运行脚本的终端逐次输入命令并回车。每行都等到看到对应状态再继续。这里只检查状态转换，不要求秒数与上表一致。

| 输入 | 页面 | lab-http | lab-catalog |
| --- | --- | --- | --- |
| 初始或 `ok` | 200，有关键字 | Up | Up |
| `maintenance` | 200，无关键字 | Up | Pending 后 Down |
| `ok` | 200，有关键字 | Up | Up |
| `outage` | 503，无关键字 | Pending 后 Down | Pending 后 Down |
| `ok` | 恢复 | Up | Up |

## 3. 可选，先试一条，再接收一组故障与恢复提醒

以下步骤可能真实发送消息。只在自己的测试实例上给自己验证。无需手机提醒时，先暂停两个监控项，再输入 `quit` 结束。

1. 从 [WxPusher 官网](https://wxpusher.zjiecode.com/?utm_source=github&utm_medium=integration&utm_campaign=kuma-lab-202612&utm_content=home) 安装客户端，登录后在「我的 → SPT」查看[个人推送令牌](https://wxpusher.zjiecode.com/docs/spt.html)。
2. 在 Kuma 设置的通知列表中选择内置 [WxPusher](https://github.com/louislam/uptime-kuma/blob/2.5.0/server/notification-providers/wxpusher.js)，只配置自己的 SPT。不要应用到全部监控项。点一次测试，到手机客户端消息列表核对时间和内容。不要将令牌放入实验页、脚本、网址、公开截图或工单。保护好 Kuma 管理权限与备份。
3. 状态恢复正常后，只给 `lab-catalog` 绑定这条通知，保存。终端输入 `maintenance`，等它进入 Down，检查手机。再输入 `ok`，等 Up 后核对恢复提醒。若只能收到测试，可按[通知绑定排查](https://www.cnblogs.com/zjiecode/p/24017159)逐项确认。
4. 结束时**先暂停两个测试监控项**，再输入 `quit`，避免因为关闭实验站点多收一轮告警。日常可复用同一条通知，选择自己负责的公开页面。成功标记必须在原始响应里，且不应出现在维护页。失败信息可能包括页面片段，勿监控含敏感信息的内容。详见[关键字演练](https://www.cnblogs.com/zjiecode/p/24038970)。

## English

Open the reviewed `kuma-lab.html` locally to compare two monitors over five simulated minutes. Both accept HTTP 200–299. Only the second checks for `catalog-ready`. Try a 200 maintenance page, a short outage missed between checks, a recovery during retries and a 503 detected by both monitors. The presets predict 2, 0, 0 and 4 notification events. No account, token or server is required for the simulation. The interface is in Chinese.

For a real local target, use `python3 -I -B catalog.py` on the same loopback interface as an isolated Kuma test instance. Configure HTTP and keyword GET checks on `http://127.0.0.1:8766/catalog`. Keep notifications off. At the terminal, switch between `maintenance`, `ok` and `outage`. Wait for the state changes. Pause both monitors before typing `quit`. Do not expose the example server to a network.

Optional delivery uses Kuma's existing WxPusher provider. Test with only your own recipient, bind the keyword monitor, then check the actual device for Down and Up. Keep credentials out of this demo. The WxPusher team maintains this independent, AI-assisted teaching example.

## 验证范围 / Checks

```sh
node test_model.cjs
python3 -B -m unittest test_catalog
```

对 468 组参数检查事件时刻及每次状态，另有 3 项本机回环 HTTP 测试。已在 WebKit 检查预设、参数切换和三种宽度。未连接真实 Kuma 实例或实发。

The offline tests use Node.js 22 and Python 3.9+. Live integration and device delivery remain unverified.
