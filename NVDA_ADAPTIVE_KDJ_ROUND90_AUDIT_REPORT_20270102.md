# Round90 独立审计报告（2027-01-02）

结论：**PASS conditional**。P0=0、P1=0、P2=0；新增 P3=2 OPEN
（AUD90-P3-1 敏感名覆盖不全、AUD90-P3-2 报告 trade 字段未转义）。
SEC89-P2-1 与 SEC89-P3-1（预注册范围）审计确认 CLOSED。
**NOT DEPLOYABLE** 不变。

审计方式披露：独立审计子 Agent 完成基线复现、HEAD 验证与红队后
工具被系统禁用中断；剩余定向/差分/manifest/全量由协调者续跑
真跑补齐（证据 experiments/round90_audit/）。单轮子 Agent 上限 2
个已用满，未再派发。基线 7b12d48，预注册 77cc989（含继承
498f7b3），ENG 8e11502，REPORT cf89e16；链中并发整合/Raw
015a831/a69f6f5 为文档段。生产 diff 仅
autonomous_engine/coding_agent.py + reporting/report.py，均不在
manifest55。

## 1. 基线复现（隔离 worktree 7b12d48，审计自写探针）

- PI-1/PI-2：failure_context 注入原文无定界、无不可信声明进入
  repair prompt，尾部注入越截断保留。SEC89-P2-1a 属实。
- --failure-file：项目外 canary 与 /etc/passwd 均被读、agent 被
  调用、内容进 ctx。SEC89-P2-1b 属实。
- aider 基线含 --yes-always（coding_agent.py 第 94 行）。
- PI-4：报告 script/标题注入原样输出。SEC89-P3-1 属实。

## 2. HEAD 验证与红队

- repair prompt 定界块 + 不可信声明；伪造 exact BEGIN/END 中和
  （各仅 1 个）；小写/空白/CRLF/嵌套/截断切分变体定界完整性
  未破；非 str 输入 str() 化定界正常。真实 Agent 服从性
  **NOT VERIFIED**（未启动外部 Agent，定界不算证明）。
- --failure-file 项目外、/etc/passwd、.ENV、.envrc、id_rsa.pub、
  TOKEN.txt、my.PEM、目录、FIFO、1,000,001 字节、项目内 symlink
  指向外/指向 .env 全部拒绝 rc=1 且 agent 不调用；恰 1,000,000
  字节放行，边界正确。
- aider --yes-always 已从命令构造移除（仅注释残留）；真实 aider
  可用性 NOT VERIFIED。
- 报告 date_label/exit_reason/_fmt str 转义，script/标题注入
  不再原样输出；合法标签不变。
- diff_out_of_scope：越界 execution/x.py 被记录，scope/tests 内
  不报，git 不可用记 None；仅检测不回滚，符合预注册。

## 3. 新增 P3（OPEN，Round91 候选）

- AUD90-P3-1：敏感名守卫仅查文件名 hint，项目内 x.env、env、
  private-key.txt、api_key.txt、apikey.txt、passwd.txt、
  credentials/foo.txt、secret_dir/foo.txt、.git/config、
  x.key.bak 仍 ALLOWED。需密钥已在项目内 + 操作者显式指向，
  不重开 SEC89-P2-1，属纵深缺口。
- AUD90-P3-2：报告 trades 的 entry_idx/entry 等字段未转义，
  entry_idx 换行标题注入、entry script 原样输出。预注册范围
  外残余面。

## 4. 定向/差分/全量（协调者续跑真跑）

- 定向：基线 worktree test_round90_security 19 failed/2 passed
  EXIT=1 → HEAD 40 passed（round90 21 + 继承 round89 19）
  EXIT=0。既有 tests 文件零变更（仅新增两文件），断言变更 0。
- 合法差分：develop 12 层 prompt + 合法报告 + dict 共 14 行
  SHA，基线 vs HEAD 逐行一致（LEGIT_IDENTICAL_14）。
- 全量：单进程 `.venv/bin/python -m pytest tests validation -q`
  3763 passed，1124.84s，EXIT=0（审计侧自跑，不引用开发数）。
- perf240 NOT RERUN 口径接受：生产 diff 不触性能代码。
- manifest55：files=55，manifest SHA f77b7b1c71c0741afe5924c6e
  8567f0ed31e53e38fbf483369d323c1c3e6fc8c；raw 54/55 一致，
  holdout_evaluator.py 自哈希归一化后 drift={}（历轮披露口径）。
- 密钥扫描：生产 diff 仅敏感名 hint 字符串，无 token/密钥值；
  隔离核查 coding_agent/report 无 broker/order 接线。

## 5. 残余状态

- CLOSED（审计确认）：SEC89-P2-1、SEC89-P3-1（预注册范围）。
- OPEN：AUD90-P3-1/2、AUD89-P3-1/2（durable 极端有限输入）、
  Agent OS 沙箱/最小权限、diff 越界自动回滚/阻断、L6 scoring
  与 normalization 待 frank A1/A2、P8 隔离强制执行 A5、数据
  许可 A7。
- ACCEPTED：MI-6/7/8 与历轮 ACCEPTED 组不改写。
- NOT VERIFIED：真实 Agent 注入服从性、真实 aider 可用性、
  真实环境/Windows/OOM、滑点 n=0、P8 人工 0/100
  BLOCKED_HUMAN、holdout 3/13 count-only 未读、异机备份恢复。
- 脏 4 文件 SHA 开工收工一致未碰（aa4d9b8d/922257c4/f1e42cb0/
  e0a81d13）。研究状态不变：KDJ RETIRED_AS_DIRECTION_PREDICTOR、
  RF_low 冻结失败基线、rv20 仅振幅。NOT DEPLOYABLE。
