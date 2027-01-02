# Round78 独立审计报告（2027-01-02 北京时间）

审计对象：AUD77-P3-1（Round77 审计报告 §4，探针
h1-h9/h11/h13-h17/h22 共 16 项）。基线 18cd068，
预注册 50a03a0，ENG 771c628，开发报告 177f150
（HEAD）。审计方与开发方独立，逐项亲自核实，不
信任开发自报。只在本项目内审计：未接入/修改/
依赖 NVDA V2、四版本、formal executor、supervisor、
systemd、正式 DB；不连券商、不下单、不真钱、不
付费。normalization.py 在冻结 manifest55 内未触碰，
残余只披露待协调者决定，不计入本轮强制项。审计
未修改任何开发代码/测试（只读 + 本报告与队列/
状态/日报追加）。holdout 3/13 count-only，未查看
holdout 表现/OHLC 统计。

结论：**PASS conditional**（无 P0/P1/P2；AUD77-P3-1
十二项真处置；hunt 新 P3x1 组 AUD78-P3-1 留下轮）。
不自称整系统通过：holdout 3/13 count-only 未读未
调参、P8 0/100 BLOCKED_HUMAN、滑点 n=0
INSUFFICIENT_DATA NOT VERIFIED、L1/L4/L5/L6/L8/L11
PARTIAL、**NOT DEPLOYABLE**、normalization 冻结
残余待协调者。Raw 待协调者上传（审计未上传）。

## 1. diff 全文核实（18cd068..771c628）

- 只改 market_data/bars.py、market_data/interfaces.py
  并新增 tests/test_round78.py（预注册 50a03a0 只提交
  该测试文件，ENG 两文件 +442/-191）；既有 tests/
  零变更（git diff 排除新文件为空，审计独立核实）。
- 无占位/假实现/未来函数：真实类型校验
  issubclass(type(x),T)、int/float/str/list/tuple/dict
  钉死操作、object.__getattribute__ 字段快照 +
  object.__setattr__ 写回、基类 Order.transition 显式
  调用、_lock 精确类型身份比较、静态错误消息、校验
  在状态变更前、失败状态不变可重试。diff 新增行
  TODO/FIXME/placeholder/NotImplemented 命中 0，
  datetime/time/random/未来函数命中 0。
- 语义收紧披露与实际行为逐项对（审计探针复现）：
  completed 非 list 完成型 on_tick/flush 失效关闭且
  ticks/_last_ts/forming 不变（f3/f4）；generator
  语义保留披露属实（f9）；cancel/fills 在锁内执行
  披露属实（f48/f49 线程阻塞实测）；双簿分歧不
  heal 失效关闭（f22-f26，其中 _orders 缺失时
  cancel 先报 OrderNotFoundError，同为失效关闭，
  审计补记）；簿中任一非 str id 或 id/key 不一致
  失效关闭、其他订单字段跳过（f47 及开发
  characterization）；fills() 非 str order_id 失效
  关闭含 fills(他 id)（f34）。均属实，无未披露
  放宽，预注册清单与实际实现一致。

## 2. 十二项逐项核实（审计自写探针 /tmp，不进仓）

探针 80 项：修复面 f1-f49（48 项）、正常 n1-n8、
hunt h1-h24。基线 worktree@18cd068 同一探针
**14/80**（修复面 2/48、正常 8/8、hunt 4/24）→
修复后 **62/80**（修复面 **48/48**、正常 **8/8**、
hunt 6/24，18 项失败全归新 P3 AUD78-P3-1）。
探针预期核实：h1/h5 初查为真实 RuntimeError
（property 数据描述符/ setter，非探针错误），
不降级；其余 hunt 失败逐项核实为真实残余（见 §4），
无探针预期错误需修正。

(a) bars：
1. completed EvilList：on_tick 完成/flush 敌意
   append 计数 0、bar 确实记录（f1/f2）；非 list
   ValueError、状态不变可重试（f3/f4）。
2. aggregate/detect_gaps/quality EvilList/EvilTuple
   容器：敌意 __iter__/__len__/__getitem__ 计数 0、
   结果正确（f5-f8）；generator 保留（f9）。
3. Tick/OHLCV 敌意 getter（__getattribute__）：合法
   tick 正常合并、非法计 invalid 不抛 RuntimeError
   （f10/f11）；OHLCV aggregate 合法通过/非法
   ValueError（f12/f13）。

(b) interfaces：
4. transition 覆写 no-op：cancel/全额/部分成交状态
   真实转换、覆写计数 0（f14-f16）。
5. _lock 敌意上下文：submit/add_fill/cancel/fills
   均 ValueError、敌意代码不运行、状态不变可重试
   （f17-f20）；非锁对象拒绝（f21）；RLock 接受
   （n8）；cancel/fills 确在锁内（f48/f49）。
6. 双簿分歧：by_client-only/orders-only/不同对象/
   prev.id 篡改 submit 失效关闭可重试（f22-f24/f46）；
   add_fill/cancel 分歧失效关闭（f25/f26）。
7. 重复 fill id 非 Fill 条目：ValueError 不原样
   返回、状态不变可重试（f27）；prev 篡改 price
   拒绝（f28）；正常重复返回 prev（n6）。
8. 既有 fill price/qty/id/ts 篡改：逐项拒绝可重试、
   filled_qty 不变（f29-f32）；子类字段提交点写回
   精确类型（f33）；他单 id/key 不一致失效关闭
   （f47）。
9. fills() 非 str order_id：fills()/fills(他 id)
   均 ValueError 不静默排除（f34）；非 str 参数
   OrderNotFoundError 且敌意 hash/eq 不运行（f35）；
   未知 str []、None 全部不变（n7）。
10. Order/Fill 敌意 getter：submit+全额成交、Fill
    add_fill、既有 fill 下次 add 均正常（f43-f45）。
11. SafetyGate duck/spoof：返回 False、spoof
    __class__ property 计数 0（f37/f38）；敌意 getter
    真实 Order PAPER 放行（f39）；篡改 mode False
    （n8）。
12. order.id 篡改：add_fill/cancel 拒绝可重试
    （f40/f41）；EvilStr id 归一精确 str（f42）。

## 3. 测试复跑（原始数字，单进程）

- 定向 tests/test_round78.py：基线 worktree@18cd068
  + 本轮测试文件 **96 failed / 15 passed in 2.23s**
  → 当前 HEAD **111 passed in 0.16s**。与开发自报
  一致。
- 回归子集（round78-69 + market_data_l1 +
  interfaces + 62_formal + 63 + 64 + 64_integration
  + 65 + 68_formal_supplement + 69_formal +
  validation/test_audit_fixes）：**1127 passed in
  32.09s，EXIT=0**（与开发同口径一致；耗时差为与
  全量并发）。
- 全量（补开发未跑的 validation）：
  `.venv/bin/python -m pytest tests validation -q`
  → **2966 passed in 885.70s (0:14:45)，EXIT=0**，
  单进程（开发 tests-only 2356 + validation 610
  = 2966，与历史 2855 + 本轮 111 一致）。跑前跑后
  HEAD 均为 177f150，未变。无失败，无需区分本轮
  引入/既有。

## 4. 新发现分级（下轮处置）

P0/P1/P2：无。

新 P3x1 组 AUD78-P3-1（下轮处置；均为进程内敌意
子类/构造后篡改/内部不可达面，与既往口径一致，
探针 h1-h18 共 18 项）：

- (a) property 数据描述符敌意 getter/setter：
  object.__getattribute__/__setattr__ 仍调用类上
  property——Tick price property 使 on_tick 抛
  RuntimeError 且 invalid 未计数（h1）；OHLCV close
  property aggregate RuntimeError（h2）；Order mode
  property SafetyGate RuntimeError 而非 False（h3）；
  Fill price property add_fill RuntimeError（h4）；
  Order qty property setter submit RuntimeError
  （h5，状态未入簿）。
- (b) 内部对象敌意 getter/私有 helper 覆写：
  SimExecution 子类 __getattribute__ 拦截 _orders
  （h6）、BarBuilder1m 子类拦截 completed（h7）、
  ReconnectPolicy 子类拦截 events（h8）均
  RuntimeError 而非失效关闭；SimExecution 子类覆写
  _check_lock no-op 后 EvilLock 被运行（h17）；
  Order 子类 __setattr__ 敌意使构造 RuntimeError
  （h18）。
- (c) fills()/重复 fill 邻近面：fills() 既有 fill
  price 篡改负值（h9）、id/key 不一致（h10）、
  ts/fee 篡改（h11）仍静默返回（add_fill 已重校验，
  fills() 只查 order_id）；重复 fill id 的 prev
  order_id 篡改至不存在 str 仍原样返回（h12）。
- (d) 其他邻近面：interfaces Bar 构造后篡改
  open/symbol confirmable 仍 True（h13）、Bar 敌意
  getter stale RuntimeError（h14）；quality_report
  builder_stats EvilDict 原样返回（h15）；
  builder.completed 预置 junk 条目 flush 不校验
  （h16）。
- normalization.py 同类 isinstance 残余仍在冻结
  manifest55 内，本轮未动、未重冻结，披露属实；
  处置待协调者决定（解冻/重冻结），不计入
  AUD78-P3-1 强制项，协调者决定前不得自行触碰。

## 5. manifest / 密钥 / 隔离 / 脏文件 / 口径

- manifest55 独立复算：frozen_manifest_sha256()=
  f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
  = EXPECTED_MANIFEST_SHA256，_drift()={}。改动
  文件与冻结清单交集为空（normalization.py 在
  清单内且未动）。
- 密钥扫描本轮 diff：token/secret/password/
  api-key/private-key 命中 0。隔离扫描：无券商/
  下单/systemd/supervisor/formal executor/V2
  接入新增；无 TODO/FIXME/placeholder 新增
  （interfaces.py 既有 LongbridgeAdapter
  NotImplementedError 为历史预留、非本轮新增，
  不连接不读凭证）。
- 脏文件 4 个未碰未提交，sha256 审计前后逐一
  一致：NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt
  aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2；
  NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
  922257c4bd4d0fcd9bd976d4e7a638aaa98c81326f99d2ff9a49f59af0bc31ea；
  NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb03ecc66c41757e8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10；
  docs/label_replacement_record.md
  e0a81d13408b317bcf056a12b3b890369b17eb8c63b45f31c6c8d555fbea0950。
  git status 无意外改动。
- 未验证 NOT VERIFIED：预注册/报告墙钟、真实
  Windows 环境、真实滑点 n=0、P8 0/100
  BLOCKED_HUMAN、holdout 3/13 只计数未读；
  单日/回测不证明盈利。**NOT DEPLOYABLE**，
  Raw 待协调者上传。
