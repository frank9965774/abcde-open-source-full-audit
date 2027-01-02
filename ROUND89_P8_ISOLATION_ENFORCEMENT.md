# P8 标签访问隔离强制执行设计（未落地，未审批不正式标注）

状态不变：人工 P8 **0/100 BLOCKED_HUMAN**；未审批不启动新一轮正式
AI 标注（审批 A3/A4/A5 未批）；holdout 3/13 count-only 未读内容；
AI 标签与人工真值严格分开，61/100、kappa 0.5222 仅为两套 AI/脚本
标签间一致性，不得宣称 regime 准确率。

证据来源：ROUND88_P8_INFRA_REPORT.md（f31c743fc496b491）、
experiments/p8_infra_round88/ACCESS_ISOLATION_AND_AUDIT_LOG.md
（6c71a2ff509618eb）、LABELING_SPEC.md（79527e9b7b7e5e5f）、
label_record.schema.json（2753a89c40888b42）、REVIEW_WORKFLOW.md
（a05488ef9405bb22）、CENTRAL_APPROVAL_LIST.md A3-A7
（40297722e23dd3e5）、ROUND88_L1_L12_LEDGER.md LED-L4-01
（3ad799c720f7e8fb）。均为只读核查。

## 1. 样本管理证据 SHA 清单（本轮只读复算）

复算命令：`sha256sum` + Python 只读解析 pack/manifest/template
（未改文件，EXIT=0）。结果与 Round88 报告登记逐项一致：

| 项 | SHA256 | 复算结果 |
|---|---|---|
| validation/p8_label_pack.json | 789ef2f51a330a2bd21422a594430d85315c0b045a77f3023309184a99bb92d9 | samples=100、sample_id 唯一 100、每样本 bars=30、human_label 全 null 100/100 |
| validation/p8_label_pack_manifest.json | b3d66d26bae460ce76d6ffc9fe67b1b68bab850807f2acbc44d8f5fe0b778b82 | sample_count=100、shortfall=0、sources=14 |
| validation/p8_label_template.csv | 449abf563bdb90a31165010a972acc91b060f82dd7fd1efb17be5fe10ee57a86 | 100 行、human_label 已填 0 |
| experiments/round32_regime/ai_labels_100.json | 601e3ca9d00e36246e75359e614f2828344d4e20a1b2742cd603db012848881c | 历史 AI 标签，未覆盖 |
| experiments/round33_claude_labels/claude_labels_100.json | ff21fa8b203c2f6d711d67a592810621b17de532e9a3fa4c054fc1ad07213bfb | 历史盲标，未覆盖 |
| experiments/round33_claude_labels/cross_validation.json | 24ea14a3b1186f378a564f6f186a2804fa6a451d110226932f86afe724b9d01d | agree 61、kappa 0.5222（非人工真值） |

manifest sources[] 14 个源文件 SHA 前缀本轮逐个读出登记于探针输出
（90632854…、65bd593d…、a7b8d57d…、8114627b…、6e3d9fbe…、
add96f03…、d5a42f61…、552b31ab…、782eb65b…、a3e896e4…、
8d220a11…、a22e9bac…、4b6aeb9a…、ee6717a0…）；源 CSV 本体本轮
未逐个重哈希（以 manifest 登记为准，标注为未复算项，不冒充）。
窗口 2026-12-08 至 12-28 ET、seed=20261229、量能 12/14 源日为 0
不可靠（Round88 报告口径，本轮未推翻）。

## 2. 数据许可核实状态：NOT VERIFIED（如实）

- 12 日 Yahoo Finance 公开 chart 接口抓取 + 2 日既有快照
  （12-10/12-24，源未在项目内记录）：仓内无再分发/研究使用许可
  记录，无快照来源记录。
- 结论：**许可 NOT VERIFIED**。对外分发样本包、跨模型批量发送
  （含转发 ChatGPT 盲包的合规面）前须 frank/法务确认（审批 A7）；
  在此之前仅限本机研究、不外发、不声称许可已确认。
- 本轮未做任何外部许可查询，不以"公开接口"推定许可。

## 3. 强制隔离设计（审批 A5 落地时实现，现仅设计）

### 权限模型（三区+角色）
| 区 | 内容 | 开发/调参 Agent | 评估流程 | frank/人工 |
|---|---|---|---|---|
| 开发区 | OHLC 窗口（无标签）、规范/schema/模板 | 读 | 读 | 读 |
| 标签区 | human/ai 标签、验证集标签 | **禁止读**（OS 权限拒绝） | 预注册锁定后只读、只出聚合指标 | 读写（标注） |
| holdout 区 | 3/13 count-only 内容与标签 | 禁止读/禁止 fetch 推进 | 解封审批后限定评估 | 授权解封 |

- 实现手段：独立低权用户/组 + 目录 ACL（标签区 2770 现状仅为
  同组可写、root 运行下无实际隔离，本轮 stat 实测 validation/
  与 validation/holdout/ 均为 2770 root——**不构成强制隔离**）；
  调参进程以无标签区权限的用户运行；评估进程单独用户、限时授权。
- 标签只追加新版本、禁止覆盖历史，每版 SHA 登记；AI 标签禁止写入
  HUMAN 命名空间（schema 已分 human/ai，强制校验在写入工具层）；
  标签值 allowlist 校验（六类 regime），注入串拒绝（红队 PI-4
  证明 allowlist 机制可行，标注流程内强制执行 NOT VERIFIED）。

### 审计日志（append-only 哈希链）
字段承 Round88 设计：ts_beijing、actor、action
（READ_LABEL/WRITE_LABEL/UNSEAL_REQUEST/UNSEAL_APPROVED/EVAL_RUN）、
target_path、target_sha256、purpose、authorization_ref、
prev_log_sha256、log_sha256。日志文件 O_APPEND|O_NOFOLLOW、
单链接校验（可复用 deployment/safe_io 既有口径）、定期异机备份；
日志本身只追加，篡改可由哈希链检出。

### 防调参读取
- 调参/选模型/选阈值以验证集或 holdout 标签为依据即违规，
  该轮结果作废并登记（Round88 规则延续）。
- 技术面：调参进程无标签区读权限（权限拒绝即证据）、评估只输出
  聚合指标不回吐逐样本标签、评估次数与时点预注册登记防
  "反复评估即调参"。
- 解封流程：frank 书面授权+预注册评估方案+独立审计在场登记，
  三者缺一不解封；解封范围最小化（指定文件/时窗/用途）。

## 4. 正式标注启动门（全部满足才启动，现不满足）

1. 人工真值路径先行：frank 标满 100（A3）或转发 ChatGPT 五批
   盲包取第三套独立标签（现 PENDING、无结果、未伪造）。
2. 数据许可确认（A7）或明确仅本机研究边界。
3. 本文档隔离强制执行落地+独立审计验证（A5）。
4. 新标注模型/提示词/阈值预注册冻结并登记 SHA（A4），
   禁看结果后调阈值重标。
5. 量能字段口径限定（价格形态字段）或补可靠量能源，
   不得以 0 量能推断 KDJ/量能子字段。

结论：基础设施与设计已交付，强制执行**未落地**；未审批不正式标注，
人工 0/100 不变，NOT DEPLOYABLE 不变。
