# NVDA Round45 综合报告（2026-12-31）

依据 frank 2026-12-31 14:08 指令。本轮只做研发、独立审计、staging 审查与备份准备；未部署生产、未重启/停止生产组件、未更换券商凭证、未提交任何新订单、未影响四版本资金/订单/数据库/策略。

## 0. 口径冲突（待 frank 拍板）

部分指令称 V2 保持 blocked、不下单；活系统实际按 frank 2026-12-30 23:05 最终 Paper 授权运行。实测：executor/runner active、心跳 held V2U=0 空仓、blocked=false、processed=12，config TP +0.4% / SL -0.25% / 额度 $78,000。本轮未擅自停机。维持运行还是回 blocked，需 frank 明确；此冲突不解决，生产部署窗口不成立。

## 1. 研发代码 PASS/FAIL

- Round44 研发 PASS（本轮范围）：dev 3a3dd17，980 passed，55 文件冻结 Manifest 保留。
- Round45 研发 PASS（本轮范围）：dev f593bc3（BaseException fetched 结构化），流水线独立审计 ae25903 PASS（探针 69 项 50/69→69/69，隔离全量 1024 passed exit 0，新增 P3×2 待 Round46）。
- P3-a（int 键 / >4096 键 fetched 披露）已关闭：规则定版写入 build_table docstring/注释，逻辑零改动（行为本已 fail-closed）。fetched 键须真实 str 日期戳；任一非真实 str 键（int 含 bool、bytes、None、float、伪装 str）整份 fetched_malformed=True、所有行无披露、计数与 fetched=None 一致；int 键不强制转戳、不静默忽略，仓内无 int 调用方；恰好 4096 键接受，第 4097 键整份 malformed。新增 15 项边界测试锁定。
- 未修改冻结策略参数，未查看、未 fetch Holdout。Holdout 1/13 只计数，满 13 个完整日且 evaluator 达标后才按预注册规则评估。测试 PASS 不是策略盈利 PASS，策略负结果不变，NOT DEPLOYABLE。

## 2. 独立审计 PASS/FAIL

- Round44 独立审计 PASS（本轮范围）：923ad71，无 P0/P1/P2，980 passed exit 0，manifest55 f77b7b1c drift={}。
- Round45 独立审计 PASS + 交叉复核 PASS：自写探针 36 项 pre 27/36 → post 36/36；定向 79 passed exit 0；隔离 worktree 全量 1039 passed（1024+15）exit 0，失败 0。Manifest 独立重算 55 文件 f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c，drift={}。交叉复核提交 03f62e93，只含本轮 6 文件，四脏文件原状未碰。
- P0/P1/P2 无；P3-a CLOSED；ae25903 新增 P3×2 待 Round46（深嵌套/敌意 .exceptions 未结构化、伪装 __class__ 过度传播，均 fail-closed）。
- 滑点双池 n=0 INSUFFICIENT_DATA，P8 人工 0/100 BLOCKED_HUMAN，真实环境五项 NOT VERIFIED。

## 3. staging 验证

Round43 P0 第 1–4 项修复只在 staging（~/workspace/NVDA_RUNTIME_ROUND42_STAGING/），生产仍是修复前代码，运行安全不得宣称 PASS。本轮 SHA256 实测：生产 13 个对应文件与 staging orig/ 逐一相同、与 patched_r43/ 全部 DIFF；补出 evidence 未列的 safety/partial_fill.py、safety/recovery.py、supervisor.py、readonly_api.py、latest_io.py 同样 DIFF，部署清单漏 partial_fill 则旧枚举还在。

1. unfinished/UNKNOWN 冻结：生产 partial_fill.py 仍把 PartialFilledStatus 列为 TERMINAL（误终态），无 has_more 处理、无 unfinished_check、启动仅 blocked 时查、提交前不查。staging 已修（官方枚举、冻结落盘、启动无条件查、提交前必查）。部署影响：无关 symbol 未完成单也会冻结需人工解冻、每信号多一次查询；已落盘冻结不随回滚自动解除。
2. entries_disabled fail-closed：生产 config 损坏会穿透四版 config 放行 BUY；staging 三处前置+不可信即禁 BUY、autorecover JSON 解析启动前核查。部署前必须先核四版 config 均为 true 且合法，否则自锁；engine/supervisor 在四版共用目录，只换文件不启动四版不动其 DB。
3. OAuth 角色拆分：官方文档核实支持 scope 拆分（watchlist/account.read/trade.read/trade.write，行情免 scope，不符 403308），分工方案已列；多 client 并存与当前共享凭证 scope UNVERIFIED，未下单探测、未换凭证。本地 cred_guard/单元草稿可先行，真正拆分需 frank 亲自授权、空仓窗口、保留旧凭证回滚。
4. collector DEGRADED 禁入场：生产先 tick 后标 DEGRADED，BUY 可能已镜像；staging tick 前评估、entries_prohibited 跳过入场、退出照常。建议与 autorecover 健康判定同批。

通用窗口条件：frank 逐项批准、空仓券商现查、无未完成单现查（本轮未查券商，不宣称当前无）、非盘中避夜盘、部署前备份+哈希比对、四版 true 复核、参数不变核对、回滚触发预写、mock→空仓对账→心跳观察→首信号回报验证序、cell 替换（原因 UNVERIFIED）窗口内发生须重核。逐项影响/回滚/验证/授权见 ROUND45_P0_PREDEPLOYMENT_REVIEW_20261231.md。

## 4. 生产实际状态

- V2 Paper 活系统运行中（见第 0 节冲突），空仓 processed=12，未部署 staging 修复、未重启、未换凭证、未改参数/账本。
- 四版本 V3.6/V3.6.1/V3.6.2/V3.7A 未受影响，entries_disabled 保持，资金/订单/数据库未动。
- CELL/VM 易失 overlay 替换原因仍 UNVERIFIED，不猜测。

## 5. Paper 实际验证与费用口径

Paper 实际费用 $0.00/笔已证实（12 笔 charge_detail=0，流水=股数×价无扣减），与 Live $4.20/往返压力测试彻底分离；实盘费率 UNVERIFIED，$4.20 不得称实盘实际，Paper 零费用不得推断 Live 零费用。历史 6 往返逐笔原算法：信号价 ±0.05% 不利滑点假设成本地价、每边扣 $2.10。重算四版本并列、原始保留不覆盖账本：

- A 账本原值（滑点价-4.20）合计 -$407.64
- B Paper 费用口径（滑点价-0）-$382.44
- C 券商实际（券商价-0）+$78.42
- D Live 压力（券商价-4.20）+$53.22

纯费用差 B-A=+$25.20（6×4.20）；价格口径差 C-B=+$460.86，主因 0.05% 滑点假设约 $461.63，不能把 C-A 的 +$486.06 全算费用差。账本一致性：迁移差 -$854.99 + V2U -$407.64 = realized -$1,262.62 精确吻合。C 为正不证明盈利（6 笔含 2 手动，期望仍负）。详见 NVDA_FEE_BASIS_DIFFERENCE_REPORT_20261231.md。fee_mode=paper 切换需独立批准，历史不追溯，本轮未改生产费用配置。

## 6. 异机备份实际状态

A+C 方案已确认，不重新询问。staging 11 项演练全过（SQLite 一致性快照、gpg AES256 一次性测试口令已销毁、明文扫描拦截、SHA256、损坏/错口令/截断/重复/中断、隔离恢复 12 表一致），脚本可复用。发现上传前必须先处理：外部 Manifest 超出最小集（含 content_hash/tar_sha256_inside/file_count，snapshot_id 内嵌 content_hash 前 12 位），首次上传前须删字段、id 改时间+随机串并复测；online 快照模式未实测，首次正式备份只能用已实测 copy-verify；上传/保留清理/告警代码尚不存在；--passphrase-file 仅限演练，正式一律交互输入。

六项验收 A–F 全部未过，整体备份 NOT PASS：A 私有仓 nvda-private-backup 未建（创建与账户授权由 frank 完成，本轮未建仓未改权限）；B 正式口令未设（只能 frank 设置保管，绝不提供给 Muse/代码/日志/公开仓）；C 首次密文三件套未上传（只允许加密文件+SHA256+最小 Manifest）；D 回下载 SHA256 未核；E 真异机恢复未做（仅本机隔离演练）；F 定期备份未授权启用（计划：每交易日收盘后 1 次、保留 30 份、失败告警、月隔离演练+季真异机演练，未授权不接生产定时）。两个设计点待 frank 拍板：无人值守与口令保管冲突（推荐定时提醒+手动输口令起步）、git 历史 blob 增长（建议 Release 资产可真删除）。详见 NVDA_BACKUP_AC_NEXT_STAGE_PLAN_20261231.md。

## 7. 等待 Frank 人工授权的事项

1. V2 口径冲突：维持 Paper 运行还是回 blocked。
2. P0 第 1/2/4 项生产部署逐项批准 + 部署窗口 + 解冻权限（空仓、无未完成、非盘中、逐项验证、失败回滚）。
3. OAuth 分角色拆分：是否新建分角色授权 + 独立用户（frank 亲自授权，不下单探测 scope）。
4. fee_mode=paper 生产切换（独立批准，历史不追溯）。
5. A+C：本人建 Private 仓 nvda-private-backup 并确认 private 后回告；本人设正式口令双份保管；决定上传授权方式（最小权限 Token 存安全存储 vs 手动上传）；决定定期备份两设计点；就绪后授权 Manifest 最小化+复测→首次加密上传（frank 在场输口令）→回下载哈希→真异机验收→再授权定期启用。
6. N6 锚定方案、N7 真实样本验证仍 OPEN，不顺带启动；未经确认不公开发布个人授权信息、不启动永久公开见证。
7. P8 100 条人工盲标、ChatGPT 盲标转发仍待 frank。

## 8. 下一轮

Round46 处理 ae25903 P3×2 + 标签迭代结构化/残余接受；holdout/P8/滑点自然等待；普通开发、测试、修复、独立审计继续自动推进。生产部署、账户授权、正式口令、私有仓操作等 frank 亲自处理时暂停联系。
