# 集中审批清单（供 frank 一次性审批，Round88 并行）

未批准前维持现状：冻结不解、holdout 不解封、P8 人工 0/100、
NOT DEPLOYABLE。每项可单独批/否/缓。

- A1 normalization 解冻四项（承 Round84/85）：(1) 解冻 manifest55 中
  market_data/normalization.py 一项并重生成 manifest 新总 SHA；
  (2) 硬化口径与 bars/interfaces 同标准或仅高风险子项（接受域收紧
  逐项披露）；(3) 同轮更新钉住 EXPECTED_MANIFEST_SHA256 的历史测试
  断言（逐处说明）；(4) 独立审计范围=drift 单项+其余 54 文件逐字节
  未变+holdout 未读证明。
- A2 L6 scoring 解冻：是否同 A1 路径解冻 signal_engine/scoring.py
  （及 engine.py 是否同轮）修畸形输入 fail-open；或维持 OPEN 接受
  P3 残余。建议与 A1 分轮，避免 manifest 变更归因不清；若合并须
  明示 drift 两项。
- A3 P8 人工标注：frank 本人标满 100（validation/P8_LABELING_100.html）
  或先转发 ChatGPT 五批盲包取第三套独立标签；AI 标签不替代人工。
- A4 新一轮正式 AI 标注启动：当前阻塞未清（见 P8_INFRA_REPORT 第 4 节），
  建议暂缓；若批准须先预注册模型/提示词/阈值并落地访问隔离强制执行。
- A5 标签访问隔离落地：批准单独轮次实现文件权限+append-only 审计
  日志+解封流程并独立审计（当前仅设计）。
- A6 holdout：维持 3/13 count-only；解封/推进采集须另行书面授权+
  预注册评估方案，本清单不默认批准。
- A7 数据许可确认：Yahoo 抓取 12 日+既有快照 2 日的来源/许可记录
  补齐或确认仅限本机研究不外发。
- A8 真实滑点采集：维持 n=0 登记；任何真实/Paper 滑点数据接入须
  单独授权与来源核验，不模拟假证据。
