# Round77 独立审计报告（2027-01-02 北京时间）

审计对象：AUD76-P3-1 八项（Round76 审计报告 §4）。
基线 e8ec28b，预注册 0d581c6，ENG 2459f7a，开发
报告 601eecc。审计方与开发方独立，逐项亲自核实，
不信任开发自报。只在本项目内审计：未接入/修改/
依赖 NVDA V2、四版本、formal executor、supervisor、
systemd、正式 DB；不连券商、不下单、不真钱、不
付费。normalization.py 在冻结 manifest55 内未触碰，
残余只披露待协调者决定，不计入本轮强制项。审计
未修改任何代码/测试（只读 + 本报告）。

结论：**PASS conditional**（无 P0/P1/P2；AUD76-P3-1
八项真处置；hunt 新 P3x1 组 AUD77-P3-1 留下轮）。
不自称整系统通过：holdout 3/13 count-only 未读未
调参、P8 0/100 BLOCKED_HUMAN、滑点 n=0
INSUFFICIENT_DATA NOT VERIFIED、L1/L4/L5/L6/L8/L11
PARTIAL、**NOT DEPLOYABLE**、normalization 冻结
残余待协调者。Raw 待协调者上传（审计未上传）。

## 1. diff 全文核实（e8ec28b..2459f7a）

- 只改 market_data/bars.py、market_data/interfaces.py
  并新增 tests/test_round77.py（3 文件，+1016/-34）；
  既有 tests/ 零变更（git diff 排除新文件为空，
  审计独立核实）。预注册 0d581c6 只提交该测试文件。
- 无占位/假实现/未来函数：基类 validate 显式调用、
  issubclass(type(x),T) 真实类型、int.__int__/
  float.__float__/str/list.append/dict.__contains__/
  __getitem__/__setitem__/values 钉死、str 精确快照、
  静态错误消息、校验在状态变更前、失败可重试。
- 语义收紧披露与实际行为逐项对（审计探针复现）：
  簿中非 str order_id 失效关闭（f18）、簿中非 Fill
  条目失效关闭（f27，fills() 同样失效关闭 h12，
  开发披露以 add_fill 语境表述，fills() 一致收紧
  审计补记）、cancel 非 dict 簿 ValueError（f25）、
  簿中 prev 非真实 Order ValueError（f26/f20 cancel
  路径同）、duck 拒绝 ValueError 非 TypeError
  （f20-f22）。均属实，无未披露放宽。补记一处实现
  细节：既有 fill 匹配由 order.id 改为 fill.order_id
  精确比较（订单按 fill.order_id 查簿，二者在簿
  一致时等价；order.id 构造后篡改见 h17 新 P3）。

## 2. 八项逐项核实（审计自写探针 /tmp，不进仓）

探针 60 项：修复面 f1-f28、正常 n1-n8、hunt h1-h24。
基线 worktree@e8ec28b 同一探针 **17/60**（修复面
5/28、正常 8/8、hunt 4/24）→ 修复后 **44/60**
（修复面 **28/28**、正常 **8/8**、hunt 8/24，
16 项失败全归新 P3 AUD77-P3-1）。探针预期修正
注明：h10 原预期"既有 fill order_id 篡改至其他
str 应拒绝"，核实后属开发已披露的 other-order
str skip（与他单 fill 不可区分），改为
characterization（末笔 fee 2.10、f1 fee 被排除
属披露限制），不算缺陷、不掩盖真缺陷；h14/h15
初版用 property 子类构造期即 AttributeError
（探针错误），改 __getattribute__ 敌意子类后
真实复现（见新 P3）。

(a) bars：
1. Tick/OHLCV 子类 validate 覆写：on_tick/
   aggregate/detect_gaps/quality/forming（flush +
   下一分钟 tick）六入口负价均拒绝、子类覆写
   计数 0、状态不变（f1-f7）；构造后篡改负价
   同拒（f2）；合法子类正常合并/聚合（n1/n2）。
2. events EvilList：on_reconnect/on_disconnect
   敌意 append 计数 0、事件确实记录（f8/f9）；
   非 list ValueError、attempt 不变可重试（f10）。
3. duplicate 双计数器：任一非法两者都不 bump
   （f11/f12），修复后重试两者一起 bump；同价
   duplicate 只 bump duplicate_ts 披露属实（n6）。

(b) interfaces：
4. 同 order.id 异 client：ValueError、先入订单
   保留、incoming client 可复用（f13）；prev
   client 篡改 EvilStr 仍判冲突（f14）；同 client
   幂等不变（n3）。
5. 新 fill ts/fee 篡改：ts 负值/EvilFloat fee
   负值拒绝、状态不变可重试、ts 精确 int 存
   （f15/f16/h24）；合法 fee 提交点覆盖不变（n4）。
6. 既有 fill slippage/order_id 篡改：slippage
   负值、order_id 非 str 均失效关闭、修复重试
   总 fee 仍 2.10 无多计（f17/f18）；EvilStr
   order_id 精确写回（f19）；other-order str
   skip 披露属实（f28/h10 修正后）。
7. duck/spoof：duck Order/Fill、__class__ 伪装
   均 ValueError、client 不消费可重试（f20-f22）；
   Order/Fill 子类允许（n5）。
8. 内部 dict EvilDict：_by_client/_orders/_fills
   敌意方法计数 0、操作确实记录（f23/f24/h19）；
   非 dict 簿 ValueError（f25）；prev 非 Order、
   非 Fill 条目失效关闭（f26/f27/h20）。

## 3. 测试复跑（原始数字，单进程）

- 定向 tests/test_round77.py：基线 worktree@e8ec28b
  + 本轮测试文件 **80 failed / 19 passed in 2.40s**
  → 当前 HEAD **99 passed in 0.15s**。与开发自报
  一致。
- 回归子集（round77-69 + market_data_l1 +
  interfaces + 62_formal + 63 + 64 + 64_integration
  + 65 + 68_formal_supplement + 69_formal +
  validation/test_audit_fixes）：**1016 passed in
  33.21s，EXIT=0**（与开发同口径一致；耗时差为
  与全量并发）。
- 全量（补开发未跑的 validation）：
  `.venv/bin/python -m pytest tests validation -q`
  → **2855 passed in 890.64s (0:14:50)**，单进程
  （与探针/回归并发，开发 tests-only 2245 +
  validation 610 = 2855 与预期一致）。无失败，
  无需区分本轮引入/既有。

## 4. 新发现分级（下轮处置）

P0/P1/P2：无。

新 P3x1 组 AUD77-P3-1（下轮处置；均为进程内敌意
子类/构造后篡改/内部不可达面，与既往口径一致，
探针 h1-h9/h11/h13-h17/h22 共 16 项）：

- (a) bars 邻近面：BarBuilder1m.completed 篡改
  EvilList 时 on_tick 完成/flush 敌意 append 运行
  且 bar 未记录（h1/h2，events 同类残余）；
  aggregate 输入 EvilList 容器 __iter__ 敌意运行
  （h13）；Tick 子类 __getattribute__ 敌意 getter
  使 on_tick 抛 RuntimeError 而非计 invalid
  （h14）。
- (b) interfaces 邻近面：Order 子类 transition
  覆写 no-op 使 cancel 不生效、add_fill 后状态
  不转 FILLED（h3/h4，validate 覆写同类）；
  _lock 篡改敌意上下文管理器运行（h5）；双簿
  分歧（_by_client 有、_orders 无）幂等返回
  prev 但 _orders 仍缺（h6）；add_fill 重复
  fill id 命中非 Fill 条目原样返回（h7）；
  既有 fill price/qty/id/ts_utc_ms 篡改负值/
  非 str 下次 add_fill 未重校验（h8/h9/h22）；
  fills() 既有 fill order_id 非 str 静默排除
  而非失效关闭（h11，与 add_fill 不一致）；
  Order 子类 __getattribute__ 敌意 getter 使
  submit 抛 RuntimeError（h15）；SafetyGate.check
  duck order（mode=PAPER 属性）放行（h16）；
  order.id 构造后篡改 add_fill 不归一/不拒绝
  （h17）。
- normalization.py 同类 isinstance 残余仍在冻结
  manifest55 内，本轮未动、未重冻结，披露属实；
  处置待协调者决定（解冻/重冻结），不计入
  AUD77-P3-1 强制项，协调者决定前不得自行触碰。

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
  一致：ALL.txt aa4d9b8d…、ROUND41_REAUDIT
  922257c4…、BOOTSTRAP_EVIDENCE f1e42cb0…、
  label_replacement e0a81d13…（完整值与开发
  报告 §4 一致）。git status 无意外改动。
- 未验证 NOT VERIFIED：预注册/报告墙钟、真实
  Windows 环境、真实滑点 n=0、P8 0/100
  BLOCKED_HUMAN、holdout 3/13 只计数未读；
  单日/回测不证明盈利。**NOT DEPLOYABLE**，
  Raw 待协调者上传。
