# Round70 开发报告（2027-01-01，待独立审计，不自称审计 PASS）

基线 6392142；预注册 e0eb948（experiments/round70/PREREGISTRATION.md，
代码改动前单独提交）；开发 d01b8b6。范围：处置 Round69 两组新 P3
共 7 项（L1 组 P3-a..d + Formal 组 A-P3-1..3）。隔离：只改本项目
5 个代码文件 + 新增定向测试；不碰 NVDA V2/四版本/formal executor/
supervisor/systemd/正式 DB；不连券商、不下单、不付费。manifest55
冻结文件未改（见 §5）。holdout 3/13 只计数（written=[]，未读内容、
未看表现、未调参）；P8 0/100 BLOCKED_HUMAN；真实滑点 n=0
INSUFFICIENT_DATA NOT VERIFIED；L1/L4/L5/L6/L8/L11 PARTIAL；
**NOT DEPLOYABLE**。不上传 GitHub（协调者负责 Raw）。

## 1. 基线复现（修复前）

定向测试 tests/test_round70.py（62 项）先于修复运行：
`42 failed, 20 passed in 4.55s`，exit 1。失败覆盖全部 7 项：
P3-a feed 畸形 ts 改 state（reconnect/disconnect 各 7 参数化）；
P3-b stale 10**400/-(10**400) OverflowError 崩溃（10**30 基线
已 stale=True 表征通过）；P3-c quality_report([None]/123/"abc"/
dict/[object])、aggregate(123)、detect_gaps(123) 异常类型非
ValueError、on_tick(None/dict/123/str/object) AttributeError；
P3-d aggregate 三根 1e308 产出 inf bar、builder 两笔 1e308
累加 inf、flush 产出 inf bar；A-P3-1 exe 路径/-mpytest/py.test
路径三形式 stdout 伪造 counts/class；A-P3-2 真实 -k 运行
（1 passed 2 deselected）被 structured_invalid 误拒、-k 选空
同理（validator 单元层以 deselect 前总数记录基线已通过，证明
缺陷在 plugin 报告口径：实测 session.testscollected=1 为
deselect 后选中数）；A-P3-3 setup error 与 collection error
counts 被丢弃（teardown error 基线已计数表征通过）。

## 2. 七项修复（文件与方式）

- P3-a `market_data/feed.py`：on_disconnect/on_reconnect 先经
  ReconnectPolicy 校验并记录事件，成功后才改 state。畸形 ts 抛
  ValueError 且 state/attempt/events 全不变、不消费 delay；
  合法断开/重连与无 source 时 NO_SOURCE 语义表征不变。
- P3-b `market_data/interfaces.py` Bar.stale：math.isfinite 包
  OverflowError 捕获，超大 int received_ts 具名 fail-closed
  返回 stale=True、confirmable=False，不崩溃；其余 stale 语义
  不变（bool/字符串/NaN/inf/0/早于 ts 均 stale）。
- P3-c `market_data/bars.py`：新增 _bar_list 物化校验，
  quality_report/aggregate/detect_gaps 非容器（123/None/str/
  bytes/dict）统一 ValueError，quality_report 先经 detect_gaps
  逐元素校验再排序（[None] 不再 AttributeError）；合法
  list/tuple/生成器语义保留并表征。BarBuilder1m.on_tick 非
  Tick 输入计 invalid 返回 []，不合并、不崩溃。
- P3-d `market_data/bars.py`：aggregate 有限 volume 求和溢出
  inf 或 OverflowError（huge int+float 实测）具名 ValueError
  拒绝、不产出 inf volume bar（3×1e307 有限极端仍产出
  3e307）；builder 同分钟累加将溢出时该 tick 计 invalid 拒绝
  （价格不合并、_last_ts 不推进、forming bar 不变，单笔
  1e308 仍接受、后续分钟 tick 正常完成有限 bar）；flush 时
  forming volume 非有限具名 ValueError 不产出、bar 保留
  uncompleted。不饱和截断（不伪造量）。
- A-P3-1 `experiments/round61/chunked_tests.py` _run_once：
  检出 argv[0] basename 为 pytest/py.test（含 .exe）与
  `-mpytest`/`-mpy.test` 形式，既有 exact 参数形式保留
  （覆盖 `-m pytest`）。检出后注入 structured plugin，
  nonce 记录为准：三形式实测 fake atexit summary
  （999 passed）均不可伪造 counts/class，stdout_disagreement
  如实标记。非 pytest 命令路径不变。
- A-P3-2 `experiments/round61/structured_pytest_plugin.py`：
  testscollected 改报 deselect 前总数（session.testscollected
  + deselected，字段语义已在预注册与代码注释明示）；validator
  恒等式 outcomes == testscollected - deselected 不变。真实
  -k 运行 counts={passed:1, deselected:2} structured_ok；
  deselected>collected、outcomes>selected、partial 伪造仍
  structured_invalid 拒绝。
- A-P3-3 `chunked_tests.py` validate_structured_record 统一
  error 会计（outcomes 不含 error，selected=collected-
  deselected）：exit1 须 failed/error 至少一项且
  selected<=outcomes+error（setup error 由 error 补足 outcome
  缺口，teardown error outcomes==selected 亦可，error=0 时
  须 outcomes==selected），否则 partial_exit1 拒绝；
  exit2（collection 中断，实测 testscollected 可为 0 或含未
  运行选中数）error>0 时如实保留 counts，class=
  ordinary_failure；exit5（无选中）outcomes=error=selected=0
  时保留 counts（如 deselected 如实计数），class=
  nonzero_exit；exit0 新增 selected>0 更严项（空选中 exit0
  拒绝，pytest 实测无选中为 exit5）；exit3/4 与 error=0 的
  exit2 仍 incomplete_exitstatus 拒绝。真实 setup/teardown/
  collection error 三运行均 counts={passed:1,errors:1} 或
  {errors:1}、structured_ok、ordinary_failure。三类 error
  与空选中永不判 passed（fail-closed 未放宽 passed 门）。

## 3. 测试原始结果

- 定向：tests/test_round70.py 62 passed in 4.50s，exit 0
  （基线 42 failed/20 passed）。
- 相关回归：round70+round69+round69_formal+market_data_l1+
  interfaces+round48_corecap+round62_formal+round63+round64+
  round64_integration+round65+round68_formal_supplement
  共 458 passed in 26.98s，exit 0。
- 全量（历轮口径 tests+validation，单进程，nohup 后台+日志
  experiments/round70/full_test.log，2027-01-01 15:54:21 UTC
  起）：`2292 passed in 1158.92s (0:19:18)`，real 19m19.739s，
  EXIT=0。基线 collect 2230 + 新增 62 = 2292 对齐。无中断，
  失败自修 0 轮。

## 4. 既有断言变更清单

既有断言零变更（未改任何既有测试文件）。预注册披露的语义变更
4 项：(1) plugin testscollected 字段语义改为 deselect 前总数；
(2) validator 对合法 -k/setup-error/collection-error/-k 选空由
structured_invalid 改为如实计数（class 仅合法 exit0 选中为
passed，error 为 ordinary_failure、空选中为 nonzero_exit）；
(3) exit0 空选中更严拒绝；(4) builder 累加溢出 tick 计 invalid
拒绝。历史 JSON/probe 未改写。

## 5. manifest / 密钥 / 脏文件

manifest55 独立复算 frozen_manifest_sha256()=
f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
与 EXPECTED 一致，_drift()={}。本轮改动 5 文件均不在冻结清单
（清单内 market_data 仅 __init__.py/normalization.py，未改）。
密钥扫描 git diff 6392142..HEAD：token/password/secret/
api-key/private-key/credential/bearer 新增行零命中（唯一
`.env` 子串命中为既有上下文行 os.environ，假阳性）；无密钥、
无 .env 文件、无凭证写入。原 3 个脏文件（ALL.txt 修改 +
ROUND41_REAUDIT/BOOTSTRAP_EVIDENCE/label_replacement_record
未跟踪）未碰未提交，sha256 与预注册记录逐一一致。

## 6. 未验证 / 残余（NOT VERIFIED）

预注册墙钟 NOT VERIFIED（提交图序可证）；真实滑点 n=0、P8
0/100、holdout 3/13 只计数未读；L1/L4/L5/L6/L8/L11 PARTIAL；
structured 记录残余不变（进程内恶意测试代码发现 nonce/path
可伪造记录，属记录完整性非测试诚实性证明）；exit2 接受
error>0 记录时 outcomes 可小于 selected（collection 中断
语义），counts 如实但不证明 selected 全部执行，unit 仍判
ordinary_failure 并重试；volume 极端量值下 float 精度损失
（1e308+1 不变）为既有 float 语义，未处置。NOT DEPLOYABLE，
待独立审计，不自称 PASS。
