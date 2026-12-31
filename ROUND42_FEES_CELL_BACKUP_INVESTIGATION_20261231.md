# Round42 只读调查：Paper 手续费 + CELL 根因 + 备份现状

- 时间：2026-12-31 12:16–12:25 北京时间（frank 指令）
- 范围：**只读**。未下单、未改代码、未重启任何进程。Longbridge 仅调用只读 GET 接口（asset/stock、asset/account、asset/cashflow、trade/order/today、trade/order 详情、trade/order/history、trade/execution/today、trade/execution/history）。
- 账户核实：`account_channel = lb_papertrading`（Paper/Demo），持仓为空（stock_info=[]，与 runner held V2U=0 一致）。

---

## 1. Longbridge Paper 实际手续费：已证实为 $0.00/笔（12 笔全查）

### 1.1 证据一：订单详情 charge_detail（权威字段）

对 runner_state.json 中全部 12 笔 V2U 成交逐笔调用 `GET /v1/trade/order?order_id=...`，每笔返回：

- `charge_detail.total_amount = "0.00"`，`charge_detail.currency = "USD"`
- `charge_detail.items`：BROKER_FEES（收费明细）fees=[]；THIRD_FEES（第三方收费明细）fees=[]
- `fee_currency = "USD"`，`free_status=None`，`deductions_status=NONE`，`platform_deducted_status=NONE`，对应金额均为空

| 本地单号 | 券商订单号 | 方向 | 股数 | 成交价 | charge_detail 合计 |
|---|---|---|---|---|---|
| V2U-BUY-1798523376-LAUNCH | 1322441362301267968 | Buy | 541 | 142.3200 | 0.00 USD |
| V2U-SELL-1798523376 | 1322461785483128832 | Sell | 541 | 142.6200 | 0.00 USD |
| V2U-BUY-1798528500-84027 | 1322463057850413056 | Buy | 540 | 142.6700 | 0.00 USD |
| V2U-SELL-1798528560 | 1322480810611191808 | Sell | 540 | 142.9600 | 0.00 USD |
| V2U-BUY-1798532820-94302 | 1322481179265363968 | Buy | 540 | 142.9800 | 0.00 USD |
| V2U-SELL-1798532880 | 1322491748856918016 | Sell | 540 | 142.4900 | 0.00 USD |
| V2U-BUY-1798644878-MANUALTEST | 1322950931058290688 | Buy | 557 | 137.8700 | 0.00 USD |
| V2U-SELL-1798644878 | 1322951061220126720 | Sell | 557 | 137.5698 | 0.00 USD |
| V2U-BUY-1798662720-68393 | 1323026021972209664 | Buy | 562 | 136.3450 | 0.00 USD |
| V2U-SELL-1798662780 | 1323031576065363968 | Sell | 562 | 136.9250 | 0.00 USD |
| V2U-BUY-1798686600-44887 | 1323126175442169856 | Buy | 560 | 137.2900 | 0.00 USD |
| V2U-SELL-1798686660 | 1323127172226904064 | Sell | 560 | 137.0496 | 0.00 USD |

覆盖时段：盘前/夜盘限价单（LO+OVERNIGHT/ANY_TIME）与盘中市价单（MO）两种类型，结论一致。

### 1.2 证据二：资金流水金额 = 股数 × 成交价，精确到分，无费用扣减

`GET /v1/asset/cashflow` 返回流水中，12 笔金额与股数×成交价逐笔相等，例如：

- MANUALTEST 买：557 × 137.87 = 76,793.59，流水 -76,793.59（股票买入成交）
- MANUALTEST 卖：557 × 137.5698 = 76,626.38，流水 +76,626.38（股票卖出成交）
- 信号单买：562 × 136.345 = 76,625.89，流水 -76,625.89；卖：562 × 136.925 = 76,951.85，流水 +76,951.85
- 其余 8 笔同样精确相等（541/540/560 股各笔已逐笔核对）。

流水中**没有** NVDA 的手续费类条目。返回集（316 条）中仅有 1 条「股票买入手续费」：2026-05-20、TSLA.US、-8.46 USD，属 V2U 之前的旧活动，与本次 NVDA Paper 交易无关；其来源/性质 UNVERIFIED，不作推断。注：cashflow 接口对 14/30/90 天参数返回条数相同（316），分页/时间过滤语义 UNVERIFIED；但订单详情 charge_detail 是逐笔权威字段，不依赖流水分页。

### 1.3 需注意的字段：frozen_transaction_fees

`GET /v1/asset/account` 显示 `frozen_transaction_fees = [{USD, 886.07}]`，且 USD `frozen_cash = 886.07`、`settling_cash = 258,752.35`、`available_cash = 876.98`。两次查询（约 12:17 与 12:18 北京时间）数值不变。

- 已证实：这不是已扣费用——12 笔成交流水无对应扣减，charge_detail 全为 0.00。
- UNVERIFIED：该冻结额的计算口径（疑似与未结算资金/预冻结有关，但无官方字段说明证据，不猜）。它不影响「Paper 实际已收手续费 = $0」结论，但若后续出现实际扣费流水，需重新核对。

### 1.4 结论与口径影响

- **已证实：Longbridge Paper 对这 12 笔 NVDA 交易实际收取手续费 $0.00/笔，往返 $0。**
- 本地账本现行假设 fee_buy=fee_sell=$2.10、往返 $4.20（V2U/config.json）是**本地预留假设，不是 Paper 实际收费**。用它算的「本地净盈亏」比 Paper 账户实际变动每往返少 $4.20（保守方向）。是否调整本地口径、或保留 $4.20 作为未来实盘成本预演，**需 frank 批准**，本轮未改。
- **实盘手续费 UNVERIFIED**：无实盘订单证据，Paper 免费不能推导实盘收费；实盘费率需以长桥官方费率表/实盘成交为准，本轮未查实盘、不猜。

---

## 2. CELL 替换根因：证据链（已证实 vs UNVERIFIED）

### 2.1 已证实事实

1. **当前环境是新 boot**：boot_id `e7c146d1-0af2-44fb-bb55-cda681660ebc`，系统启动 2026-12-31 03:52:15 UTC（北京时间 11:52），wtmp 自该时刻始，`journalctl --list-boots` 只有这一个 boot。调查时 uptime 约 25 分钟。
2. **根文件系统是易失 overlay**：`/` 与 `/home/hatch` 均为 overlay，upperdir 在 `/run/hatch/overlay/upper`（tmpfs 语义，fsync=volatile）；`/home/hatch` 底层是持久卷 `/dev/mapper/rv` 150G（已用 6.5G）。这解释了「/etc/systemd 单元每次丢失、workspace 数据保留」：/etc 在 overlay 上层随环境替换消失，workspace 在持久卷上保留。
3. **单元是恢复时重装的**：/etc/systemd/system 下 nvda-* 单元文件时间戳为 03:56–03:57 UTC，与 autorecover 03:56:56Z 检出 CELL_REPLACED、03:57:06Z RECOVERED 的日志吻合；runner 11:57 北京时间 RESUME（processed=12、held=0、blocked=False），对账 broker=0 一致，无新成交丢失。
4. **替换频繁且呈周期性**：autorecover.log 中可去重的真实替换 24 次（2026-12-29 07:01Z 至 12-31 03:56Z，另有 1 次 stage5 伪造 prev_boot 的测试记录已剔除）；相邻检出间隔中位数 120 分钟，多数在 75–140 分钟，个别 46 分钟与 296 分钟。最近几次检出：12-31 01:21Z、02:36Z、03:56Z（北京时间 09:21、10:36、11:56），与 runner.log 的 RESUME 时刻一一对应。
5. **GAP 数字是上限、不是实测停机时长**：autorecover 的 GAP from=上次 last_seen（上次巡检时刻）to=本次检出时刻，巡检间隔约 5 分钟且 last_seen 只在巡检时更新；例如本次 boot 实际发生于 03:52:15Z、03:56:56Z 才检出，GAP 显示的 02:36:52Z→03:56:59Z（约 80 分钟）绝大部分是「上个 cell 正常运行但未被巡检记录」的时间，不能当作停机/数据缺口时长引用。真实不可用窗口约为 boot 时刻到 runner READY（本次约 03:52→03:57Z，约 5 分钟），但每次的 boot 精确时刻在旧 cell 消失后无从追溯，逐次窗口 UNVERIFIED。
6. **本机资源快照（12:17 北京时间）**：内存总 8,189,768 kB，MemAvailable 约 690 MB，swap 已用约 434 MB/1,024 MB；量化进程本身很小（runner RSS 约 17 MB、executor 约 11 MB、collector 约 39 MB、四 worker 各约 11 MB）；当时另有 pytest 进程占用 CPU。当前 boot 的 journal 无 OOM/killed 记录（grep 无命中）；dmesg 无权限读取（Operation not permitted）。

### 2.2 UNVERIFIED（不得猜测平台原因）

- **替换触发原因 UNVERIFIED**：无平台侧日志/配额/调度证据。周期性（约 2 小时间隔）与「平台主动回收/轮换」相容，但也无法排除资源、部署更新、宿主机维护等其他原因；本机侧没有能区分这些假设的证据。
- **旧 boot 的系统日志不可得**：journal 只保留当前 boot（/run/log/journal 易失），旧 cell 消失前的最后日志、是否收到 SIGTERM、是否有 OOM，均 UNVERIFIED。guest 自恢复在「持仓中替换」场景下的表现仍未实测（本次及近几次替换时均为空仓）。
- 内存可用量偏低是当前快照事实，但**不能**据此断言替换由内存引起：无替换时刻的资源记录，且量化进程占比很小。
- 平台是否提供常驻/不回收保证：本机文档（~/docs）未查到相关说明，UNVERIFIED；需平台侧答复或 frank 决定迁移（如此前研究的 Lightsail 约 $12/月，仅研究、未决定）。

### 2.3 风险含义（基于已证实事实）

- 替换约每 75–140 分钟一次、恢复约 5 分钟量级：盘中持仓期间若发生替换，止盈/止损监控存在数分钟盲区，且无券商侧止损单兜底（现状如此，非本轮新发现）。
- autorecover + 对账 + 单元重装链路本次实测有效（空仓场景）；持仓场景、订单在途场景仍属未验证。

---

## 3. 异机备份现状与可选目标（需 frank 批准，未执行任何备份变更）

### 3.1 现状（已证实）

- **唯一持久层是本机持久卷**（/home/hatch，150G）：workspace、账本 DB、runner_state.json、日志都在这里。cell 替换不丢 workspace（多次实测），但**没有异机副本**——持久卷本身故障/账号问题时无恢复来源。
- **GitHub 仓库 frank9965774/abcde-open-source-full-audit 是公开仓库**（API 实测 private=false、visibility=public，1007 个文件，含 logs/NVDA_V2_runner_20261231.log 等）。报告/日志/源码已按既有规矩上传，但**账本 DB、runner_state.json、持仓/资金状态类文件从未也不应上传到这个公开仓库**（含订单号、资金与策略状态，公开即全网可见且删除后仍可能被缓存/fork）。
- 本地已有多个历史备份目录（如 backups_unified_20261229_*、E_LAYER_STAGING_BACKUP_*.tar.gz），但都在同一持久卷上，只防误删、不防卷级故障。
- 数据量级：NVDA_V2_UNIFIED 约 9.6M，NVDA_EXPERIMENT_V1 约 136M，NVDA_ADAPTIVE_KDJ_SYSTEM 约 1.1G（含 .venv 等可重建内容，真正需备份的状态/账本远小于此）。
- 本机有 gpg、openssl；无 age/rclone/restic/borg（which 实测）。Dropbox 未连接（既有记录）。

### 3.2 可选目标（请 frank 批准其一或组合，本轮不执行）

- **选项 A：GitHub 私有仓库**（新建 private repo，如 frank9965774/nvda-private-backup）：定期把账本 DB 快照、runner_state.json、config、关键日志以加密或明文推送。优点：已有 GitHub 连接、零新增成本、版本历史。风险：私有仓库仍托管在第三方；若明文推送，账号被盗即泄露——建议配合选项 C 加密后再推。需 frank 批准：建私有仓 + 推送范围 + 频率。
- **选项 B：frank 本地电脑/手机定期拉取**：生成加密压缩包后由 frank 下载保管。优点：数据不出 frank 手。缺点：依赖人工、频率低、恢复时需 frank 在场。需 frank 批准：打包范围与交付方式。
- **选项 C：本地加密后上传任意目标**：用 gpg 对称加密（口令由 frank 经安全存储提供，不进聊天/不进仓库）或公钥加密，密文可放公开仓库也不泄露内容。优点：与 A/B 叠加后安全性最高。缺点：口令丢失=备份作废；需 frank 提供/保管口令并批准方案。
- **选项 D：云存储（Dropbox/Google Drive 等）**：需 frank 先连接账号（Dropbox 现未连接），再定同步范围。优点：自动同步。缺点：新增账号依赖与授权。
- **不推荐**：把账本/状态明文放进现有公开仓库；把备份只放在同一持久卷的另一目录（现状，已证明不防卷级故障）。

### 3.3 建议的最小备份集（批准后执行）

runner_state.json + V2U 账本 DB + config.json + runner/autorecover 日志 + systemd 单元源文件 + 恢复脚本，单次快照预计数 MB 级，可在每次收盘后或每小时增量推送；恢复演练需单独批准后做一次「异机还原对账」才算验证。

---

## 4. 本轮未做 / 待批准清单

1. 未改本地手续费口径（$2.10/边假设保留）——是否调整待 frank 批准。
2. 未做任何备份/建仓/加密——选项 A/B/C/D 待 frank 批准。
3. 未重启、未下单、未改代码；Paper 账户只读查询共 5 类接口，订单详情 12 笔。
4. 实盘手续费、CELL 触发原因、frozen_transaction_fees 口径、持仓中替换恢复：均 UNVERIFIED，不猜。
