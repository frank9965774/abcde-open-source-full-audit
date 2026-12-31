# Round50 开发报告（预注册 OOS 假设冻结 + 锁定评估器）

日期：2026-12-31。基线 HEAD e693ca5（Round49 独立审计 PASS，
仅第49轮范围）。本轮真实编码：新增 `corecap/round50_oos.py`
锁定评估器与 `tests/test_round50_oos.py`（11 项）。
**结论先行：本轮只冻结假设与评估门禁，未运行任何真实评估
（holdout 2/13，只计数）；预注册不是证据，不宣称盈利；
待独立审计，不自称 PASS。NOT DEPLOYABLE。**

## 1. 预注册先行证据（关闭 Round49 审计 P3-a）

- `experiments/round50_oos/PREREGISTRATION.md` 先单独一个
  commit 提交：`640f79a`（只含该文件，141 行），文件
  SHA256 `75823c907c732de6b7436b21925ba8b5b46e8b3ca68c86
  f078167a4da887c958`。
- 评估器代码与测试在本报告所在的后续 commit 才写入，
  git 历史顺序可核验"预注册先于代码、先于任何运行"。
- 评估器内嵌上述 SHA256，运行前校验，不符结构化拒绝。

## 2. 假设与判定标准摘要（全文以预注册为准）

- 背景披露：Round49 同数据发现（A-G 双切分全负期望；
  sep>5.5799 训练 Q3 档训练 -27.55/验证 -17.05 美元/笔；
  RALLY_FADE 双切分唯一正期望 98 笔 +2.39、29 笔 +3.63）
  属假设生成，含多重比较选择偏差，不是证据。
- H1 唯一主假设：A 基线排除 sep>5.5799 的金叉信号
  （sep=K-D 金叉根，逐字沿用 round49 实现；sep 恰等于
  5.5799 保留）后，holdout 期望>0 且优于 A 基线。
- H2 次要（仅描述性）：RALLY_FADE-only 期望>0。
  H3 次要（仅描述性）：H1∩H2。H2/H3 不作部署依据、
  不改变主判定。
- 过滤作用于信号级、模拟之前（与 Round49 交易级事后
  分组的差异已在预注册明示，冻结后不改）。
- 判定写死：H1 与 A 各 >=100 笔否则 INSUFFICIENT；
  成功=H1 期望>0 且>H1 优于 A 且 PF>1（PF null 且
  期望>0 视为满足）；否则 H1_NOT_SUPPORTED，失败即
  放弃不回头调参。H2/H3 n<30 标
  INSUFFICIENT_DESCRIPTIVE。
- 评估条件：holdout >=13 个完整交易日（>=380 根/日）
  后一次性评估按日期排序的前 13 个完整日；日期全部
  >20261228；评估前禁止查看/中途评估；结果文件已
  存在拒绝覆写。成本主口径费用 4.20 美元往返+滑点
  2bp/边，0/5bp 敏感性只报告不改变判定。

## 3. 评估器门禁设计（corecap/round50_oos.py）

- 复用 Round49 因果特征/交易模拟，不复制改口径：
  `evidence.day_signals`（KDJ 9,3,3 已收盘、预热 35 根、
  金叉根 streaming Regime 标签）、
  `round49.enrich_signals`（sep）、
  `round49.regime_series_fast`、`evidence._simulate`
  （次根开盘、TP+0.30%/SL-0.25% 同根先止损、死叉出场、
  最长 60 根、日末平仓、名义 20000 美元、费用 4.20+
  滑点/边）。未抽取改写既有函数，行为不变。
- 真实评估入口 `evaluate()` 门禁全部在元数据层先行：
  预注册哈希、显式确认 token、结果文件不存在、
  日期>20261228/无重复/严格递增、完整日>=13；任一
  不满足返回结构化 REFUSED（含 reasons），不读取、
  不计算 holdout 表现，不写文件。成功时只评估前 13
  个完整日，结果以 O_EXCL 写入（拒绝覆写）。
- 与既有 `validation/holdout_evaluator.py` E1-E20
  one-shot claim 完全独立：不 import、不调用、不写其
  claim/result 路径，不互相消耗一次性机会。
- 本轮绝不真实运行评估（2/13）；测试全部合成数据，
  未读取真实 holdout 日文件内容。holdout 新增
  20261230 只计数（主协调 fetch，
  NOT_EVALUATED_ACCUMULATION_ONLY），未看价格/表现。

## 4. Round49 审计 P3-b / P3-c 披露（不改写历史报告）

- P3-b：Round49 弱金叉率/MFE/MAE 分母为有 fwd15 数据
  的信号数而非全部信号（如 F 训练弱率 58.82%=10/17
  而非 /18），数值正确，分母口径在此明示。
- P3-c：Round49 成本矩阵为固定 exit_raw 的线性恒等式
  （net = gross - fee - bps*per_bp），真实滑点会移动
  TP/SL 触发价；results note 已披露线性假设，此处
  再明示。另开发报告 L4 一处措辞方向与数字相反
  （数字无误），以审计报告为准。

## 5. 测试与 manifest

- 定向：`tests/test_round50_oos.py` 11 passed（预注册
  哈希一致、篡改拒绝、<13 天/不完整日拒绝、含
  <=20261228 拒绝、无确认拒绝、结果已存在拒绝、
  sep 边界恰等于阈值保留、H1/H2/H3 分组与期望/PF、
  合成 13 日评估费用滑点计入且 0bp>2bp>5bp、只取
  前 13 完整日、隔离导入无 broker/longbridge/socket/
  requests、无 holdout_evaluator 引用）。
- 全量：`tests validation -q` 全量 1117 passed in 678.78s，exit 0（短 TMPDIR=/tmp/r50t）
- manifest55：`validation/FROZEN_SHA256.json` SHA
  f77b7b1c…，官方 `_drift()` 复算 drift={}，冻结文件
  未改。四脏文件（ALL.txt、ROUND41_REAUDIT、
  BOOTSTRAP_EVIDENCE_AUDIT、docs/label_replacement_
  record.md）未碰未提交。

## 6. 状态

holdout 2/13 只计数未评估；P8 人工标签 0/100
BLOCKED_HUMAN；真实滑点 n=0；真实环境五项
NOT VERIFIED；策略期望未证明，NOT DEPLOYABLE。
本报告待独立审计，不自称 PASS。GitHub 上传由主协调
负责，本轮未上传、未打 tag。
