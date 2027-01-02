# P8 标注基础设施报告（Round88 并行，2027-01-02 北京时间）

隔离声明：只新增本目录文档/数据文件；未改生产代码、monitoring/health.py、
任何 tests、冻结文件/manifest55；未连 V2/V3.6/券商、未下单；holdout 仅
3/13 count-only，未读内容；未伪造样本/标签；历史文件只读盘点、未覆盖。
人工 P8 仍 **0/100 BLOCKED_HUMAN**；AI 标签与人工真值严格分开。

## 1. 既有 P8 100 样本包只读盘点（本轮实测复算）

| 项 | 实测结果 |
|---|---|
| 样本包 | validation/p8_label_pack.json，SHA256 789ef2f51a330a2bd21422a594430d85315c0b045a77f3023309184a99bb92d9（与 manifest 登记 pack_sha256 一致） |
| manifest | validation/p8_label_pack_manifest.json，SHA256 b3d66d26bae460ce76d6ffc9fe67b1b68bab850807f2acbc44d8f5fe0b778b82；pack_anchor f7ffa96ddc7c1a256e6326017083f66032c61119d2f99a051940ac108e6de631 |
| 完整性 | sample_count=100、shortfall=0、sample_id 唯一 100、每样本 bars=30、human_label 全 null（100/100） |
| 时间范围 | 窗口 2026-12-08 10:01 至 2026-12-28 16:00 ET；源 14 个交易日（12-08..12-28，12-24 提前收盘 210 根、其余 13 日各 390 根，共 5280 根，manifest 记缺根 0） |
| 抽样 | seed=20261229；同日不重叠连续 60 秒间隔 30 根窗口；候选 176（13x13+7）按源比例分层抽 100，呈现顺序固定 seed 打乱；每源样本数 4..8 |
| 来源 | validation/data/nvda_YYYYMMDD_1m.csv x14，源 SHA256 逐个登记于 manifest sources[]；据 validation/P8_LABELING_GUIDE.md：12-10/12-24 为既有快照（源未在项目内记录），其余 12 日由 validation/fetch_yahoo_1m.py 从 Yahoo Finance 公开 chart 接口抓取；Yahoo 量能间歇累计不可靠、volume 置 0，标注勿据量能判断；turnover 留空 |
| 许可 | **NOT VERIFIED**：仓内无 Yahoo 数据再分发/研究使用许可记录，无 12-10/12-24 快照来源记录。不得声称许可已确认；对外分发样本包前须 frank/法务确认（见集中审批清单 A7） |
| 排除源 | docs/label_samples_blind.json（394 派生重叠窗口、含跨日、无源 SHA）已排除，未用作数据源 |
| 模板 | validation/p8_label_template.csv 100 行，SHA256 449abf563bdb90a31165010a972acc91b060f82dd7fd1efb17be5fe10ee57a86，human_label 待填 |
| 人工界面 | validation/P8_LABELING_100.html + P8_LABELING_GUIDE.md + P8_PENDING_HUMAN_CHECKLIST.md 已存在（历史工件，未改） |

## 2. AI 标签现状（两套历史，均非人工真值）

| 套 | 位置 | 方法 | 分布 | SHA256 |
|---|---|---|---|---|
| Round32 AI_LABEL | experiments/round32_regime/ai_labels_100.json/.csv，报告 ROUND32_AI_LABEL_REPORT_20261230.md | regime/recognition.py classify_window（参数先于标注冻结披露，未用 100 样本调参；引擎 SHA 登记于文件内） | UP9/DOWN8/RANGE21/RALLY_FADE21/DIP14/UNKNOWN27 | json 601e3ca9d00e36246e75359e614f2828344d4e20a1b2742cd603db012848881c |
| Round33 Muse 自主盲标 100 条 | experiments/round33_claude_labels/claude_labels_100.json/.csv + labeling_script.py（在 manifest55 extra_frozen 内） | OLS 斜率/R2+半窗均值+峰谷回吐，独立于 recognition.py；盲标时未读 AI 标签/未来/holdout，落盘后才对比 | UP13/DOWN7/RANGE18/RALLY_FADE30/DIP16/UNKNOWN16 | json ff21fa8b203c2f6d711d67a592810621b17de532e9a3fa4c054fc1ad07213bfb |
| 交叉一致 | experiments/round33_claude_labels/cross_validation.json | 盲标落盘后对比 | agree 61/100=0.61，Cohen kappa=0.5222；分歧最大 UNKNOWN->RANGE 6、RANGE->DIP_REBOUND 5 | 24ea14a3b1186f378a564f6f186a2804fa6a451d110226932f86afe724b9d01d |
| ChatGPT 盲标 | experiments/round32_regime/chatgpt_batch_1..5_of_5.txt（每批 20，只含 UID+OHLC+六类定义，不含 AI_LABEL） | 待 frank 转发 | **PENDING，无结果，未伪造** | index 见 chatgpt_batch_index.json |

口径：61/100 与 kappa 0.522 是两套 AI/脚本标签间一致性，**不是**与人工
真值的一致率；不得用于宣称 regime 分类准确率，不得同批训练后宣称独立验证。

## 3. 本轮交付的基础设施（本目录）

- LABELING_SPEC.md：固定标注规范+标签字典（六类 regime + 趋势/震荡/突破/
  假突破/KDJ 行为/信号质量子字段字典）。
- label_record.schema.json：记录 schema（样本ID/原始SHA256/时间戳/市场
  状态/子字段/理由/置信度/不确定性/模型版本/提示词版本/标注时间/
  NEEDS_REVIEW 分歧标记，human/ai 命名空间隔离）。
- REVIEW_WORKFLOW.md：独立 AI 复核流程（盲标->落盘哈希->解盲对比->
  分歧 NEEDS_REVIEW->人工裁决；复核者不得看首标）。
- REPORT_TEMPLATES.md：质量/覆盖/一致/分歧报告模板。
- ACCESS_ISOLATION_AND_AUDIT_LOG.md：标签访问隔离与审计日志设计
  （holdout/验证集标签不供开发优化调参读取，未授权不解封；访问日志字段、
  解封审批、哈希链）。
- L1_L12_LEDGER.md：PARTIAL/NOT VERIFIED 完整台账。
- CENTRAL_APPROVAL_LIST.md：供 frank 一次性审批的集中清单。
- SLIPPAGE_REGISTRY.md：策略验证离线登记（真实滑点 n=0）。

## 4. 是否满足正式 AI 标注启动条件：**不满足，不启动**

已满足：样本包完整可复算、两套历史 AI 标签已保存（位置见上表）、
本轮规范/schema/复核/隔离设计已交付。
阻塞（任一未清不启动新一轮正式 AI 标注）：
1. 人工真值 0/100：新 AI 标注无法校准，且与既有两套重复、锚定风险高；
   优先路径是 frank 人工标 100 或转发 ChatGPT 五批盲包取第三套独立标签。
2. 数据许可 NOT VERIFIED（Yahoo 抓取+2 日快照源未记录），对外/跨模型
   分发前须确认。
3. 访问隔离目前仅设计文档，无强制执行机制（文件权限/解封流程未落地、
   未经审计）；在隔离可验证前，验证集标签不得供调参读取。
4. 新标注的模型版本/提示词版本/阈值未预注册冻结；启动前须先预注册
   并登记 SHA，禁止看结果后调阈值重标。
5. 量能字段对 12/14 源日为 0（不可靠），含 KDJ/量能子字段的标注口径
   须先在规范中限定为价格形态字段或补可靠量能源——不得用 0 量能推断。
结论：只交付基础设施+阻塞清单；不强行标注、不补造样本。原始标签位置：
Round32/33 两套见第 2 节表，历史不覆盖。
