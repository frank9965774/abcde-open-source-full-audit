# LogRotatePolicy 参数校验硬化报告（2026-12-30，ENG-CLOSEOUT 长期可靠性线）

范围：仅 `deployment/logrotate.py` + `tests/test_logrotate.py`。与主聊天并发的
Round21 零重叠；未触碰禁区文件（validation/*、experiments/REGISTRY.md、
docs/L1_L12_ACCEPTANCE_MATRIX.md、AUTONOMOUS_*、DAILY_REPORT_20261230.md、
NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt 及既有 untracked 脏文件）。未 git commit、
未跑全量 pytest（并发 Round21 改动会污染结果），主 Agent 稍后统一提交。
隔离：未碰 NVDA V2/四版本/formal executor/supervisor/systemd/正式 DB，
不连券商、不下单、不付费、不调策略参数；holdout 0/13 未查看，滑点 n=0，
P8 BLOCKED_HUMAN 0/100，系统仍 NOT DEPLOYABLE。本报告不自称审计 PASS。

## 探针实证（修复前实际运行，非照抄线索）

构造探针 + 功能探针（临时目录真实 `rotate_log_dir`）结果：

| 候选 | 实际后果（实证） | 修/不修 |
|---|---|---|
| `max_age_days=nan`（唯一触发） | 构造通过；10 年旧日志不轮转（年龄比较恒 False，静默永不轮转） | 修 |
| `max_age_days=inf`（唯一触发） | 构造通过且永不轮转，绕过"至少一个触发器"不变量（None 才是文档化关闭开关） | 修 |
| `max_age_days=-inf` | 已被 `<=0` 拒绝 | 已覆盖 |
| `max_age_days=True` / `archive_max_age_days` 同类 | bool 当 1 天静默生效 | 修 |
| `max_age_days=10**400` | 构造通过、永不轮转 | 修 |
| `archive_max_age_days=nan` | 构造通过；10 年旧归档永不过期 | 修 |
| `archive_max_age_days=inf` | 等价于 None（永不过期），无额外危害；但与 None 语义重复，统一拒绝非有限值 | 修（统一规则） |
| `archive_max_age_days=10**400` | `_prune` 中 `now - days*86400` 抛 OverflowError（轮转后迟发崩溃） | 修 |
| `max_bytes=nan/inf`（唯一触发） | 构造通过、永不轮转，绕过触发器不变量 | 修 |
| `max_bytes=True` | 1 字节触发，1 字节日志即被轮转 | 修 |
| `max_bytes=50.0/50.5` | 50.5 时 50 字节日志不轮转，阈值语义静默偏离标注的 int | 修（int 字段只收 int） |
| `keep_count=True` | 静默当 1，实测删至只剩 1 个归档 | 修 |
| `keep_count=2.0/1.5/nan` | 构造通过；`_prune` 切片抛 TypeError，且发生在轮转已执行之后（报告丢失、状态已变） | 修 |
| `max_total_bytes=nan` | **最严重**：`total <= nan` 恒 False，实测删光未受保护归档，且 `over_total_cap=False` 不报警 | 修 |
| `max_total_bytes=inf/True/10.5` | inf 等价 None；True 当 1 字节上限；10.5 上限语义偏离 int 标注 | 修（统一规则） |
| `compress="false"` | 真值字符串，实测照样 gzip 压缩，与字面意图相反 | 修 |
| `compress=0/1/None` | 按真值静默生效 | 修（只收 bool） |
| 字符串数值（如 `max_bytes="100"`） | 构造期即抛 TypeError（非迟发），但与现有 ValueError 风格不一致 | 修（统一 ValueError） |
| 巨大 int 的 `max_bytes/keep_count/max_total_bytes`（如 10**400） | 比较/切片均正常，无崩溃，只是显式极大阈值 | **不修**（无实际危害，拒绝会改变合法显式值语义） |

调用方核查（grep 全仓）：`deployment/__main__.py` CLI 用 argparse
`type=int/type=float`（注意 `type=float` 接受 `"nan"/"inf"` 字符串，故 CLI
`--max-age-days nan` 原本可达此缺陷）、`compress=not args.no_compress`
为 bool；测试均传 int/float/bool/None。无调用方传 Decimal/Fraction/
numpy 类型，故 int 字段只收 int、天数字段收 int/float 不破坏现有调用方。

## 改动

`deployment/logrotate.py`：新增 `import math`；`LogRotatePolicy.__post_init__`
改为构造期 fail-closed 校验（注释说明 NaN/inf/bool/float 危害）：
- int 字段（max_bytes/keep_count/max_total_bytes）：必须为 int 且非 bool
  （可选字段允许 None），>=1；
- 天数字段（max_age_days/archive_max_age_days）：int/float 且非 bool 或
  None，必须有限——按 `float(value)*86400` 的有限性判定，镜像 cutoff
  算术，超大 int 在构造期拒绝而非 `_prune` 中 OverflowError；>0；
- compress：必须为 bool；
- 全部抛 ValueError，与现有风格一致。合法参数行为、轮转/保留/恢复语义不变。

`tests/test_logrotate.py`：追加 29 例参数化拒绝测试 + 合法边界测试
（默认值、max_bytes=1、keep_count=1、max_age_days=0.5/7、None 关闭项，
并实测边界策略真实轮转与保留）。

## 定向测试原始结果

```
.venv/bin/python -m pytest tests/test_logrotate.py -q
........................................................                 [100%]
56 passed in 0.83s
```
（real 1.360s；修复前该文件 26 例，新增 30 例。）未跑全量：并发 Round21
正在改 validation 等文件，全量结果会被污染，待主 Agent 统一提交时跑。

## 密钥/隔离自查

grep 本次改动两文件 `token|secret|password|api_key|longbridge|broker|order`：
仅命中既有测试名 `test_recover_multiple_orphans_chronological_order` 与注释
"newest-first" 中的子串，无密钥、无 V2/券商引用。

## 残余 NOT VERIFIED（既有披露不变）

- 持旧 fd 的写入者继续写已改名 inode（标准 rename 轮转限制）；
- 原生 Windows 语义（hardlink/rename）未测；
- 断电耐久性仅 best-effort（目录 fsync）；
- holdout 0/13 未查看、滑点 n=0、P8 BLOCKED_HUMAN 0/100、NOT DEPLOYABLE。

---

## 独立审计结论（2026-12-30，审计子Agent，只读+自写探针）

PASS（仅限 logrotate 策略校验范围），无 P0/P1/P2，2 项 P3 备注：
CLI 未捕获 ValueError 以 traceback 退出（既有风格，fail-closed 且
轮转前拦截）；compress=np.bool_ 拒绝文案 "got bool" 易误读。
旧版对照实证：max_total_bytes=nan 删光未受保护归档且
over_total_cap=False 不报警；max_age_days=nan/inf 永不轮转；
keep_count=1.5 轮转已执行后 _prune 切片迟发 TypeError；
compress="false" 照样 gzip。修复后 34 例非法值全部构造期
ValueError；合法边界可构造；旧/新 6 场景等价对照全 True；
Decimal/Fraction/numpy 标量等绕过尝试均 fail-closed 且不误伤
现有调用方（CLI argparse type=float 接受 "nan"/"inf" 现被构造
校验挡住）。定向复跑 tests/test_logrotate.py 56 passed in 0.58s；
全量 tests/ 318 passed in 38.18s（主Agent实跑，含本轮新增30；
validation 全量因并发 Round21 未在本轮重跑，不冒充）。
残余 NOT VERIFIED：持旧 fd 写入者、Windows 原生、断电耐久性。
holdout 0/13 未查看、滑点 n=0、P8 BLOCKED_HUMAN 0/100、
NOT DEPLOYABLE 维持。本 PASS 不构成部署授权。
