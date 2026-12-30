# 第38轮独立审计报告（2026-12-31，北京时间）

审计对象：开发提交 8369e53（iterable-container holdout
guard hardening）+ 队列 backfill 9bd35bf，基线 bc2bfa7
（第37轮独立审计 PASS）。审计员独立执行，未采信开发方
自报数字；探针全部自写，未只跑开发方测试。

## 结论：PASS（第38轮范围）

无 P0/P1/P2。新增 P3 两项（见下，均为 fail-closed /
既有设计限制，非本轮引入的放行缺陷）。NOT DEPLOYABLE
不变；本结论不超出第38轮改动范围，不证明策略盈利，
不解除任何闸门。

## 修复前复现（临时 worktree @bc2bfa7，自写探针 113 项）

- 内容哈希绕过真实存在：list/tuple bars 被内容哈希
  拒绝，但 generator/iterator/自定义一次性 iterable/
  map/filter/enumerate/zip 形态的同一 holdout 内容
  全部 PASS 未拒绝（8 种容器形态）；guard_days /
  guard_day_bars 传入 generator bars 同样绕过；
  guard_bars 因先 list() 不受影响。畸形 OHLCV 经
  generator 传入亦全部静默 PASS（哈希为空迭代器）。
- is_complete_day 畸形 rows 崩溃：int/str/dict 容器、
  缺 time_et、str/None/list 行、generator 畸形行、
  bytes、set 行均 KeyError/TypeError，而非 False。
- day_row：generator on_disk_times len(iterator)
  TypeError；int/bool/float 标签容器 TypeError；
  str/bytes 标签被逐字当伪标签（actual_bars=5），
  dict 标签 actual_bars=1。
与开发报告声称一致，缺陷真实、非虚构。

## 修复后攻击（HEAD 9bd35bf，同一探针 113 项 + 补充 7 项）

- 容器等价成立：list/tuple/generator/iterator/自定义
  iterable/map/filter/enumerate/zip/set/frozenset/
  dict-values/dict-keys 形态的 holdout 内容全部被
  内容哈希 ValueError 拒绝；guard_days/guard_day_bars/
  guard_bars 的 generator bars 与外层 generator 均
  拒绝；非匹配哈希 generator 正常放行，空/None 不误拒。
- 畸形 bars 结构化拒绝：int/float/str/bytes/dict/bool
  容器、嵌套 list、None/str/int/dict/tuple bar、
  bytearray 均 ValueError（malformed container 或
  malformed OHLCV），无崩溃、无静默放行。
- OHLCV 边界：open=None/非数值字符串/list/complex/
  缺字段结构化拒绝；open="1.0"、open=True、volume="10"
  等可数值化形态哈希与真值一致而被内容哈希拒绝
  （不构成绕过）；缺 ts_ms 时内容哈希仍拒绝；
  ts_ms 字符串/bool/NaN/0/负数/盘后时间戳均拒绝；
  改标日期（label 盘前、ts 盘后）拒绝。
- is_complete_day：全部畸形 rows 返回 False 不崩溃；
  generator/tuple 真实行与 list 等价 True；重复
  time_et 不误计完整。
- day_row：generator/tuple 标签与 list 等价计数
  complete_counted=True；int/str/bytes/dict/bool/float
  标签容器 actual_bars=0、incomplete、不计数；
  int/嵌套/None 标签不误计；set 标签 complete=False
  （顺序敏感，fail-closed 少计不误计）；畸形 stamp
  类型返回 False。
- 恶意 bar 属性（open 首次读真值、后续变值）仍被
  内容哈希拒绝（物化后只哈希一次）。

## 新增 P3（披露，留待后续轮次）

- P3-a 内容哈希顺序敏感：同一 holdout bars 逆序
  （reversed iterator / [::-1]）哈希不匹配而放行，
  修复前亦然，属既有设计限制（精确副本哈希；
  真实 ts 仍被 ts 检查拦截，须同时改标 ts 并重排
  才绕过，程序性守卫既有披露不变）。建议后续轮次
  评估顺序无关哈希（OHLCV 元组排序后哈希，文件侧
  与守卫侧同函数同步变更并重冻结）。
- P3-b 条目级畸形仍非结构化崩溃（开发报告已披露，
  审计复核确认，全部 fail-closed 不放行）：
  guard_days 非 dict/None 条目 AttributeError、外层
  None TypeError；guard_day_bars 条目解包 ValueError
  （非拒绝文案）、外层 None TypeError；guard_bars(123)
  TypeError（list() 在 _check_bars 前）；中途抛错的
  iterable RuntimeError 传播（_check_bars /
  is_complete_day / day_row 均然）。另观察：OHLCV
  NaN/Inf 且哈希不匹配时放行（守卫不校验 OHLCV
  有限性，下游校验不在本轮范围）；holdout_hashes
  为空时畸形 OHLCV 不拒绝（无已积累 holdout 可
  保护时无内容可漏，口径合理）。

## 全量回归（隔离 worktree @9bd35bf）

口径说明：任务 body 写 tests -q，沿用历轮口径
tests+validation 并在此注明。
`.venv/bin/python -m pytest tests validation -q`
实跑：**914 passed in 659.09s，exit0**（914=904+10 新增，与开发声称一致）。开发方自报 914 passed
664.11s 单独计，不与审计复跑混算。

## manifest 与同步（独立重算，不导入项目代码算哈希）

55 文件，manifest 文件 SHA256
ce78ff46d95cba365803ef29992285b206bf071d71bced2738e18d02f92cb4c9
与开发声称一致；逐文件重算（evaluator 常量归一化）
drift={}；freeze_round=round38_iterable_bars_guard。
evaluator EXPECTED_MANIFEST_SHA256、experiments/
REGISTRY.md、docs/L1_L12_ACCEPTANCE_MATRIX.md 均同步
新 SHA；旧 SHA e8401cb0 在 .py/.json 中零残留
（仅历史 .md 条目提及，属正常留痕）。

## diff 扫描

8369e53 全 diff：占位/假实现模式（TODO/FIXME/
NotImplemented/placeholder）仅命中开发报告自身
散文行，代码零新增；密钥模式（api_key/secret/
password/bearer/ghp_/sk-）零命中；隔离关键词
（formal executor/supervisor/systemd/券商/下单）
仅命中报告散文，代码无 V2/四版本/formal executor/
supervisor/systemd/正式 DB 接线，不连券商、不下单、
不付费。未来函数：不涉及信号/窗口，守卫只加强
拒绝方向。+10 测试文件真实存在且断言实质
（非空转），与探针结论互证。

## 状态口径（只读核对，未 fetch、未看表现）

holdout 1/13（主 Agent 已实跑 fetch：today_et=
20261230 written=[] accumulated=1，ET 当日不积累，
审计未再 fetch、未看 OHLC 表现、未调参）；滑点
REAL/PAPER_DEMO 双池 n=0 INSUFFICIENT_DATA；P8
BLOCKED_HUMAN 人工标签 0/100；真实环境五项
NOT VERIFIED；十二层 PASS 6 / PARTIAL 6 / FAIL 0
不变；三脏文件（NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt、
NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md、docs/
label_replacement_record.md）SHA256 与既往一致
aa4d9b8d…/f1e42cb0…/e0a81d13…，未动未提交。
NOT DEPLOYABLE。

## 上传说明

custom.github/bin/upload.py 为早期 ABCDE ZIP 上传
脚本（无 --help，执行即尝试建仓/发版，均 422 已
存在、无实际变更）；本报告按历轮惯例用同一
dynamic_credentials surrogate 经 GitHub contents
API 上传 frank9965774/abcde-open-source-full-audit，
token 未写入任何文件/日志；Raw 核实结果见队列
backfill 条目。
