# 独立基础设施迁移可行性研究

日期：2026-12-29。只研究，未迁移/部署/停进程，未改资金/策略/DB/安全门。
依据：NVDA_VM_RESOURCE_INVESTIGATION_20261229.md（六进程约78MB RSS、CPU约3.5%、34次CELL_REPLACED）。

## 当前架构限制
- 环境为microVM内嵌systemd-nspawn cell；/home持久卷150G，/etc/systemd/system在易失overlay，cell替换后unit全丢，靠restore_systemd.sh+15分钟watchdog恢复，盘中断档最长370秒。
- 生命周期/空闲回收：guest内无原因码、无配额记录，UNVERIFIED；行为模式（休市空闲、任务结束同样回收，间隔15分钟至2小时不规则）符合平台生命周期回收。
- 能否取消回收/申请持久实例：guest内无开关、无文档证据，UNVERIFIED；需向平台方确认，当前不能假设可取消。即使可申请，也无SLA证据。
- 外部监控目前靠Muse定时任务（VM外），恢复靠人工/watchdog脚本，非guest自恢复（NOT VERIFIED）。

## 可迁移方案
推荐：独立持久VM（AWS Lightsail或EC2香港/新加坡，或Hetzner新加坡）单机部署。
- 系统盘持久：/etc/systemd/system unit、supervisor配置、代码全部落持久盘，重启自启（WantedBy=multi-user.target，Restart=on-failure）。
- DB/日志/策略配置：独立数据卷或同盘目录，每日快照备份到对象存储；SQLite WAL+FULL同步。
- 外部监控独立：VM外心跳探针（Muse定时或第三方uptime）+告警，不依赖VM自身。
- 恢复顺序：VM启动→只读核对长桥Demo订单/成交/持仓→与本地账本对账→不一致BLOCKED人工确认→一致才恢复策略发单通道。禁止恢复后直接发单。
- 密钥：独立VM上用环境文件权限600或云密钥管理，不进代码仓库。

## 月度成本（公开价格，2026-12-28核查，来源见下）
| 方案 | 规格 | 月成本USD |
|---|---|---:|
| AWS Lightsail香港/新加坡 2GB | 2vCPU/2GB/60GB SSD/IPv4 | 12 |
| AWS Lightsail 1GB | 2vCPU/1GB/40GB | 7 |
| AWS EC2 t4g.small新加坡 | 2vCPU/2GiB ARM，按730h | 15.48+盘约2+IPv4 3.65≈21 |
| AWS EC2 t4g.small香港 | 同上 | 16.94+盘+IPv4≈23 |
| Hetzner新加坡 CX22级 | 2vCPU/4GB/40GB | 约4.35-4.50（新加坡实际机型/流量需下单页确认，CPX新加坡价更高约€26.99/4GB，UNVERIFIED） |
六进程仅78MB，1-2GB内存足够；Lightsail 2GB $12/月为简单可预测首选，EC2更灵活但账单项多。备份快照另计小额。价格为公开列表价，购买前以官网结算页为准。

## 迁移风险
- 双跑风险：新旧同时发单重复下单，必须单写者切换，旧通道先停再启新。
- 账本一致性：DB拷贝时点与Demo持仓对账，切换选收盘空仓窗口。
- 网络延迟：香港/新加坡到长桥接口延迟需实测，UNVERIFIED。
- 密钥迁移与权限、时区/NTP、systemd unit适配（multi-user.target）。
- 云账号安全、费用超支告警、地域合规与支付方式。

## 回滚方案
- 保留当前环境与DB快照不动；新VM先影子只读运行对账，验证后再切换发单。
- 切换失败：停新VM通道，恢复旧环境restore流程，账本以切换前快照+Demo订单对账为准。
- 回滚窗口选收盘后，持仓为0时风险最低。

## 是否需要停机
- 需要短暂停机窗口：收盘空仓时停旧通道、拷贝DB、启新VM对账，约30-60分钟（估算，未演练）。
- 盘中迁移不建议。

## 结论
迁移可行，成本约$7-23/月；当前平台回收不可控且无取消证据，独立持久VM是根治断档的唯一确定方案。等frank批准后另行制定迁移计划，本阶段未执行任何迁移。

价格来源（2026-12-28核查）：Lightsail $12/2GB香港新加坡 serverworth.com/plans/lightsail/general-2gb；EC2 t4g.small新加坡$0.0212/h、香港$0.0232/h cld2day.com（AWS Price List API 2026-12-28）；Hetzner CX22约$4.35 selfhost-cost.pages.dev 2026-12-28核查，新加坡CPX价deployment.sh 2026-11-29。
