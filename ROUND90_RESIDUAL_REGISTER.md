# Round90 残余 Register（2027-01-02，开发侧草案待独立审计）

- SEC89-P2-1 prompt 注入链：开发侧 CLOSED 待独立审计
  （定界+不可信声明、--failure-file 项目内路径守卫
  fail-closed、aider 去 --yes-always、Agent 后 diff 越界
  检测记录），不自称 PASS。
- SEC89-P3-1 报告 Markdown/HTML 注入：本轮纳入，开发侧
  CLOSED 待独立审计（转义+换行折叠+行首 # 中和）。
- 真实 Agent 对定界/不可信声明的服从性：NOT VERIFIED
  （未启动外部 Agent；定界 alone 不算证明）。
- Agent OS 级沙箱/最小权限（codex workspace-write、
  claude -p、进程无 OS 隔离）：OPEN，未实施，需单独设计。
- diff 越界自动回滚/阻断提交：OPEN（本轮仅检测记录；
  已脏文件被再次修改不进 after-before 差集，检测盲区
  如实登记）。
- AUD89-P3-1（qty/limit int>2^63-1 SQLite OverflowError）、
  AUD89-P3-2（极端 fee/slip inf/负价落库）：OPEN，
  Round91 候选，本轮未碰。
- L6 scoring / normalization 冻结面：OPEN 待 frank 解冻
  （A1/A2），本轮零修改，manifest55 drift={}。
- P8 人工 0/100 BLOCKED_HUMAN，A1-A8 未推进；holdout
  3/13 count-only 未读内容；滑点 n=0。
- MI-6/7/8 与历轮 ACCEPTED 组：原文保留，不改写。
- perf240：NOT RERUN（不触性能代码，历轮先例）。
- NOT DEPLOYABLE；研究状态不变（KDJ 金叉方向预测已退役、
  RF_low 冻结失败基线、rv20 仅振幅研究）。
