# 第38轮开发报告（2026-12-31，北京时间）

基线：HEAD bc2bfa7（第37轮独立审计 PASS，开发
add1b2a+f78eda2，904 tests，manifest55 SHA
e8401cb01655b6950856d96f04c50a40a759e8e946480f7cc6ef829acb30609a，
drift={}，无新增 P3）。开工前核 git log/status：HEAD 与
基线一致、无并发推进；三脏文件原状
（NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt M、
NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md ??、
docs/label_replacement_record.md ??），本轮未动未提交，
SHA256 aa4d9b8d…/f1e42cb0…/e0a81d13… 与既往一致。
开发方自报，待独立审计，不自称 PASS。NOT DEPLOYABLE
不变。

## holdout 积累（先跑，只计数不看表现）

`.venv/bin/python -m validation.fetch_holdout` 实跑 exit0：
today_et=20261230，written_new_days=[]，
holdout_days_accumulated=1（1/13），
manifest_publish_status=PUBLISHED。skipped：20261228
390 bars cutoff/incomplete/current-day、20261229 390 bars
already accumulated not overwritten、20261230 390 bars
cutoff/incomplete/current-day。20261230 虽已取到完整
390 bars，但它是当前 ET 日，is_complete_day 要求
day < today_et，当日不积累（防盘中/未结算日误计），
下一 ET 日 fetch 时才计入，预期成为第 2 个完整日。
这是既有设计、非缺陷，未改口径、未插值、未凑数。
未看策略表现、未调参、未计算任何 holdout 表现。

## 本轮任务：可迭代容器边界审查（探针先行）

fetch 未暴露计数缺陷。按任务第 3 项审查
fetch_holdout/holdout_guard/holdout_integrity 未覆盖
边界，先写探针证明问题真实存在（基线 bc2bfa7 实测）：

1. **内容哈希守卫可被 generator 绕过（真实缺陷）**：
   holdout_guard._check_bars 先用 ts 扫描迭代 bars，
   再 _bars_content_hash(bars)；bars 为 generator 时
   第一次迭代即耗尽，哈希为空迭代器哈希，改标日期
   （ts 改到 cutoff 前）的 holdout 内容经
   guard_days/guard_day_bars 传入 generator 时不被
   拒绝（探针：list bars refused OK，generator bars
   NOT refused BYPASS，guard_days generator 同样
   BYPASS）。guard_bars 因先 list() 不受影响。
2. fetch_holdout.is_complete_day 畸形 rows 崩溃：
   缺 time_et 的 dict 行 KeyError、非 dict 行/None 行
   TypeError，而非结构化返回 False。
3. holdout_integrity.day_row 畸形标签容器崩溃：
   on_disk_times 为 generator 时 len(iterator)
   TypeError；fetched_times 为 int 时迭代 TypeError。

## 修复（fail-closed，与 round26/27 畸形输入硬化同类）

1. validation/holdout_guard.py _check_bars：bars 先
   物化一次（list/tuple/generator 等价）；None 按空；
   str/bytes/dict 容器与不可迭代容器结构化 _refuse；
   OHLCV 字段缺失/非数值导致哈希失败时结构化拒绝
   （malformed OHLCV），不再崩溃。ts 检查与内容哈希
   现在看同一份物化列表。
2. validation/fetch_holdout.py is_complete_day：rows
   先物化（generator 真实行与 list 等价计数）；不可
   迭代容器、缺 time_et、非 mapping 行一律返回
   False，不崩溃、不误计完整。
3. validation/holdout_integrity.py day_row：新增
   _as_label_list，on_disk/fetched 标签先物化；
   generator 标签与 list 等价计数；不可迭代或
   str/bytes/dict 容器按空标签处理（incomplete、
   不计数、actual_bars=0 披露），不崩溃、不逐字
   伪标签。

修复后探针复跑：generator/guard_days 均 refused OK，
畸形 rows 全部 False，day_row generator 正常计数、
fetched int 结构化处理。

## 新增测试（+10，validation/test_round38_iterable_bars_guard.py）

generator/list/tuple 内容哈希拒绝、guard_days/
guard_day_bars/guard_bars generator 拒绝、非匹配哈希
generator 放行、畸形 bars 容器拒绝、畸形 OHLCV 拒绝、
is_complete_day 畸形 rows False、generator rows 等价、
day_row generator/tuple 等价计数、畸形标签容器结构化。
定向连同 round37 存根、round25/26/27、holdout
evaluator 测试 48 passed（重冻结前 evaluator 4 项因
冻结文件 drift 失败，重冻结后全过，属预期流程）。

## 全量回归

`.venv/bin/python -m pytest tests validation -q`（与
既往同一口径 tests+validation）全量实跑：**914 passed
in 664.11s，exit0**（904+10 新增）。一次通过，无失败
修复轮。

## 重冻结（fetch_holdout/holdout_guard 在冻结55内）

fetch_holdout.py、holdout_guard.py、holdout_integrity.py、
freeze_manifest.py（freeze_round 改
round38_iterable_bars_guard）变更触发重冻结：55 文件，
manifest SHA256
ce78ff46d95cba365803ef29992285b206bf071d71bced2738e18d02f92cb4c9
（取代 e8401cb0…），evaluator EXPECTED_MANIFEST_SHA256
同步后复跑 freeze SHA 不变，_drift()={} 实测。
experiments/REGISTRY.md、docs/L1_L12_ACCEPTANCE_MATRIX.md
追加第38轮条目同步新 manifest。新增测试文件不在冻结
清单，清单仍 55。

## 独立自审（本轮 diff）

- 占位/假实现：无新增 TODO/FIXME/NotImplemented/
  placeholder（diff 扫描零命中）。
- 未来函数：不涉及信号/窗口逻辑；不看 holdout 表现，
  守卫只加强拒绝方向。
- 隔离：无 V2/四版本/formal executor/supervisor/
  systemd/正式 DB 接线；不连券商、不下单、不付费；
  改动仅 holdout 三文件容器硬化 + 冻结同步 + 文档。
- 密钥：diff 与本报告扫描凭证模式零命中（diff 中仅
  既有函数参数名 token 出现在上下文行）；无任何
  token 写入文件/日志/提交。上传用 custom.github
  连接器凭证代理（dynamic_credentials surrogate），
  报告先做密钥扫描再上传。
- 残余：guard 仍为程序性守卫，导入私有名的本地代码
  不被阻止（既有披露不变）；day_bars/days 条目本身
  畸形（非 dict/不可解包）仍可能崩溃，属 fail-closed
  方向、本轮未扩大范围，待独立审计判断。真实环境
  时序 NOT VERIFIED。待独立审计确认，不自称 PASS。

## 状态口径（不变）

holdout 1/13 只计数未看表现、未评估（20261230 当日
不积累，下一 ET 日预期 2/13）；滑点 REAL/PAPER_DEMO
双池 n=0，INSUFFICIENT_DATA；P8 BLOCKED_HUMAN，人工
标签 0/100；ChatGPT 盲标待 frank 转发，未编造；真实
环境五项 NOT VERIFIED；十二层 PASS 6 / PARTIAL 6 /
FAIL 0 不变；NOT DEPLOYABLE。
