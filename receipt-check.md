# Uptime Kuma 测试成功，手机为什么没有故障提醒？

先在 WxPusher 消息列表中找同一时间的记录。下面是一个虚构测试项 `lab-catalog` 的三条示例，按你已经看到的最后一条往下查。

| 顺序 | 消息摘要示例 | 可以确认什么 |
| --- | --- | --- |
| ① 测试 | `UptimeKuma Message` | 这次测试消息到了这个账号 |
| ② 故障 | `UptimeKuma Monitor Down lab-catalog` | 这个测试项的故障提醒到了 |
| ③ 恢复 | `UptimeKuma Monitor Up lab-catalog` | 同一个测试项的恢复提醒也到了 |

摘要来自 [Uptime Kuma 2.5.0 的状态判断](https://github.com/louislam/uptime-kuma/blob/2.5.0/server/notification-providers/wxpusher.js#L61-L69)。实际显示可能截断。按现象展开一项即可，不用重装。

<details open>
<summary><b>一条都没有，或者还没配置</b></summary>

1. 先在 [WxPusher 官网](https://wxpusher.zjiecode.com/?utm_source=github&utm_medium=integration&utm_campaign=kuma-check-202612&utm_content=home) 选择客户端下载，登录后打开消息列表。可在「我的 → SPT」找到[个人推送令牌](https://wxpusher.zjiecode.com/docs/spt.html)。
2. 在自己管理的 Kuma 测试实例中，新建一条仅自己使用的通知，类型选 WxPusher。测试地址、名称与出错内容只用合成信息。令牌只填入通知设置的 SPT 输入框，别贴进网址、命令、工单或截图。没有此类型时先核对版本。
3. 确认只有自己的收件端，才点一次测试。这个动作会真实发送。先看同一账号的消息列表和时间，确认收到后保存通知，暂不应用到全部监控项。

测试返回成功但列表仍空时，先核对登录的是哪个账号、是否已更换个人令牌、通知是否真的保存。使用多人配置时不要直接向整组反复测试。用独立的个人测试通知定位问题。

</details>

<details>
<summary><b>只有 ① 测试，没有 ② 故障</b></summary>

先看监控历史中有没有从 Up 变成 Down。

- **始终是 Up。** 如果维护页照样返回 200，普通 HTTP 检查可能一直通过。用[离线实验](./README.md)选择「维护页仍是 200」，比较关键字检查和状态码检查。
- **只有 Pending 就恢复了。** 比如间隔和重试间隔都是 60 秒，最多重试一次。第 60 秒检查失败，第 90 秒页面已正常，第 120 秒重试通过，这段故障就没有进入 Down。不要为了验证而改动正式告警阈值。
- **已从 Up 变为 Down。** 在这个测试项中检查通知是否启用、选中并保存。确认维护时段和通知错误。先用合成测试页恢复到 Up，再单独验证新的一次变化。

</details>

<details>
<summary><b>有 ② 故障，缺 ③ 恢复</b></summary>

按时间对齐同一个监控项。它还处在 Down 时，先查实际响应和关键字。只有状态从 Down 回到 Up 后，才继续查恢复提醒。此时确认通知仍绑定到同一测试项，再看消息列表中有没有同名的 Up。单独点一次「测试」无法替代这次转换。

</details>

<details>
<summary><b>列表里有记录，锁屏没响，或者响了两遍</b></summary>

列表里有记录时，先检查客户端系统通知权限、勿扰设置和[手机后台设置](https://wxpusher.zjiecode.com/docs/open-app-note/)。列表出现两条时，对照名称和时间，检查是否有两个监控项同时失败、同时开了内置通知与 Webhook，或开启了连续失败重复提醒。不要在还没定位时再加一个渠道。

</details>

## 为什么不能只看绿色成功提示？

下面两份响应只保留结果码，全部是合成示例。假设每次向两个目标发送。

```json
{"code":1000,"data":[{"code":1000},{"code":1000}]}
```

```json
{"code":1000,"data":[{"code":1000},{"code":1001}]}
```

两次的顶层结果相同。第一份的两个目标都已受理。第二份只有第一个目标确认受理。目标结果数量不足也不能判断全部成功。即便都受理了，仍要到设备核对收件。

[2.5.0 的发送逻辑](https://github.com/louislam/uptime-kuma/blob/2.5.0/server/notification-providers/wxpusher.js#L31-L49)在这里检查顶层结果，无法单凭这个提示确认每个目标都成功。排查时不要把带有收件信息的真实响应发到公开平台。

## 下一次不用再建通知

先用[隔离练习](./README.md)收齐一对 Down 和 Up。再把这条个人通知绑定到一个由你负责、允许向手机发送提醒的监控项。先停用演练项，再关闭临时服务，避免多报一次。保留一条真正需要你处理的提醒即可。

由 WxPusher 团队编写，AI 辅助整理。独立教学材料，按公开版本与合成样例核对，没有连接实际监控或发送消息。
