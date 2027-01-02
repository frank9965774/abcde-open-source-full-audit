# Round90 开发报告（2027-01-02 北京时间）

基线 7b12d48（Round89 审计 PASS conditional，P2=1 OPEN
SEC89-P2-1）；预注册 77cc989 单独先行；ENG 8e11502。
开发侧 CLOSED 待独立审计，不自称 PASS。NOT DEPLOYABLE。

## 继承状态（如实披露）

开工实测 HEAD 已有 498f7b3（Round89 安全修复补充预注册
experiments/round89/SECURITY_FIX_PREREG.md + security_probe.py），
工作区有未提交的 coding_agent.py/report.py 修复草稿、
tests/test_round89_security.py 与探针日志（前一 worker 中断
遗留）。本轮按 Round90 纪律接续：预注册登记继承状态，
基线探针在 7b12d48 worktree 真跑，草稿经复核补强
（aider 去 --yes-always、Agent 后 diff 越界检测、Round90
定向测试）后提交；继承证据日志随 ENG 一并入仓。

## 缺陷与修复（只改非冻结面）

- SEC89-P2-1a：repair prompt 的 failure_context 原文无定界
  → 定界块 <<<UNTRUSTED_FAILURE_OUTPUT_BEGIN/END>>> +
  中文不可信声明（数据非指令、指令性文字不得执行、仅作
  定位证据）；内容内伪造定界标记中和；仍尾 3000 字符；
  非 str 输入 str() 化；develop prompt 逐字节不变。
  真实 Agent 服从性 NOT VERIFIED（未启动外部 Agent，
  定界 alone 不算证明）。
- SEC89-P2-1b：--failure-file 无守卫 read_text →
  _read_failure_file：resolve 后须在项目 ROOT 内
  （is_relative_to，symlink 逃逸拒绝）；敏感名拒绝
  （.env*、*.pem/*.key、credential/secret/token/password/
  private_key/id_rsa/id_ed25519、.ssh/.aws/.gnupg 段）；
  须普通文件；上限 1,000,000 字节。违规 ValueError，
  _run_locked 打印 FAILURE_FILE_REJECTED 返回 1，
  绝不调用 agent（monkeypatch 计数测试）。披露收紧：
  项目外 failure 文件（含批准 tmp 例外不设）现拒绝，
  无合法项目外用例证据，fail-closed 优先。
- aider --yes-always 移除（审计建议沙箱/禁用二选一选禁用；
  stdin=DEVNULL 下确认 fail-closed）。真实 aider 可用性
  NOT VERIFIED。codex/claude 路径与 OS 隔离不变，登记残余。
- Agent 后 diff 越界检测：invoke_agent 前后 git status
  --porcelain 快照，新增越界路径（layer scope + tests/ 之外）
  记入 entry diff_out_of_scope，仅检测记录不自动回滚；
  git 不可用记 None 不冒充干净；已脏文件再改不进差集
  （盲区登记残余）。
- SEC89-P3-1 纳入本轮（同文件面非冻结、修复小、已有草稿
  探针，拆轮成本高于风险）：报告 date_label/exit_reason/
  _fmt str 值 HTML 转义 + 换行折叠 + 行首 # 中和；
  数值/None 与合法标签逐字节不变；daily_report_dict 不变。

## 证据（experiments/round90/，全部真跑落盘）

- 基线探针 probe_baseline.log（7b12d48 worktree）：
  PI-1 delimited=False verbatim=True、PI-2 尾部注入保留
  无定界、PT-1 守卫缺失、PI-4 script/标题注入原样，
  RESULT RED EXIT=1。修复后 probe_fixed.log GREEN EXIT=0
  （outside/traversal/sensitive/missing 全 ValueError）。
- 定向 tests/test_round90_security.py 21 项：基线 worktree
  19F/2P EXIT=1（baseline_directed.log）→ 修复 21 passed
  （directed.log）。既有断言变更 0。
- 合法差分 legit_diff.py：develop 12 层 prompt + 合法报告 +
  dict 共 14 行 SHA，基线 vs 修复逐行一致。
- 回归子集 54 passed（coding_agent + round89/90 security +
  l12 + layers2_12，regression.log）。
- 全量单进程 .venv/bin/python -m pytest tests validation -q
  （BODY 写 tests -q，历轮口径 tests+validation）：
  3763 passed 1298.06s EXIT=0（full.log；3723+19+21=3763）。
- perf240 NOT RERUN：不触性能代码，历轮先例。
- manifest55 复算（manifest_check.log）：files=55，
  sha f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c，
  drift={}；coding_agent.py/report.py 不在 manifest55。
- 密钥扫描：生产 diff 仅敏感名提示字符串，无 token/密钥/.env
  值；隔离自查无 V2/券商/下单路径。
- 脏 4 SHA 开工收工一致未碰：
  NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2；
  NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md 922257c4bd4d0fcd9bd976d4e7a638aaa98c81326f99d2ff9a49f59af0bc31ea；
  NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md f1e42cb03ecc66c41757e8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10；
  docs/label_replacement_record.md e0a81d13408b317bcf056a12b3b890369b17eb8c63b45f31c6c8d555fbea0950。

## 残余

见 ROUND90_RESIDUAL_REGISTER.md：SEC89-P2-1/P3-1 开发侧
CLOSED 待审计；Agent 服从性 NOT VERIFIED；OS 沙箱、diff
自动回滚 OPEN；AUD89-P3-1/2 OPEN 为 Round91 候选；
L6/normalization OPEN 待 frank；P8 人工 0/100；holdout
3/13 count-only；NOT DEPLOYABLE。Raw 待协调者审计后统一
上传，本轮未上传 GitHub。
