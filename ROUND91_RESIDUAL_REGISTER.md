# Round91 残余 Register（2027-01-02，开发侧草案待独立审计）

- AUD89-P3-1（int qty/limit_price>2^63-1 SQLite
  OverflowError 穿透）：开发侧 CLOSED 待独立审计
  （claim 前 ValueError、不毒化、子类 int 真值判定、
  2^63-1 与 float 不变），不自称 PASS。
- AUD89-P3-2（极端 fee/slip 落 inf/负价）：开发侧 CLOSED
  待独立审计（ctor slip>=10000 拒绝不建 DB；submit 前
  fill_price>0 有限、fee 中间量上界有限、滑点金额有限；
  limit 滑点金额为 0 不误拒；continuation 同覆盖）。
  收紧披露：fee 中间量/continuation qty 上界为保守口径，
  极端组合由落 inf 改为拒绝，正常参数不变。
- AUD90-P3-1（敏感名守卫仅查文件名）：开发侧 CLOSED
  待独立审计（每段判定+env/密钥扩展名任意位置；
  tokenizer_failure.txt 等含 hint 子串合法名误拒为既有
  口径，如实披露）。
- AUD90-P3-2（报告 trades 字段未转义）：开发侧 CLOSED
  待独立审计（全字段转义，数值/None 原样，合法行逐字
  不变，差分证明）。
- 真实 Agent 对定界/不可信声明与 failure 文件守卫的
  服从性：NOT VERIFIED（未启动外部 Agent）。
- Agent OS 级沙箱/最小权限：OPEN，未实施，需单独设计。
- diff 越界自动回滚/阻断提交：OPEN（仅检测记录；
  已脏文件再改的检测盲区保留登记）。
- L6 scoring / normalization 冻结面：OPEN 待 frank 解冻
  （A1/A2），本轮零修改，manifest55 drift={}（原始
  54/55，holdout_evaluator 自哈希归一化口径）。
- P8 人工 0/100 BLOCKED_HUMAN，A1-A8 未推进；holdout
  3/13 count-only 未读内容；滑点 n=0。
- MI-6/7/8 与历轮 ACCEPTED 组：原文保留，不改写。
- perf240：NOT RERUN（不触性能代码，历轮先例）。
- NOT DEPLOYABLE；研究状态不变（KDJ 金叉方向预测已退役、
  RF_low 冻结失败基线、rv20 仅振幅研究）。

## 独立审计更新（2027-01-03，PASS conditional）

- AUD89-P3-1 / AUD89-P3-2 / AUD90-P3-1 / AUD90-P3-2：
  审计确认 CLOSED（基线 worktree 定向 12F/6P EXIT=1 ->
  HEAD 18 passed；合法差分 18 行一致；红队探针基线/HEAD
  复跑与留存逐字一致）。P0/P1/P2=0。
- 上一轮中断审计 full_attempt2 157 failed 根因：/tmp
  512M tmpfs 被并发全量填满 ENOSPC（200 处 Errno 28），
  非真实回归；原始日志保留不删。
- AUD91-P3-1 OPEN：slippage_bps int 子类 LyingInt(20000)
  绕 ctor 守卫建 DB（submit fill_price<=0 兜底，无负价
  落库）。Round92 候选。
- AUD91-P3-2 OPEN：敏感名残余缺口（.netrc/.npmrc/
  .pypirc/authorized_keys/wallet.dat/seed/mnemonic/
  keystore.json/x.env 尾随空格与点/x.ENV.bak/auth/
  bearer/id_dsa/pwd/key/private/cert/aws/git/ssh 段/
  env.txt/prod.env.txt 等 ALLOWED；hardlink 同 inode
  未查）。Round92 候选。
- AUD91-P3-3 OPEN：报告 trades 数值子类 __format__
  注入六字段全中（字符串字段已转义）。Round92 候选。
- OS 沙箱 / diff 自动回滚 / L6 scoring / normalization：
  OPEN 不变；Agent 服从性 NOT VERIFIED；holdout 3/13
  count-only；P8 0/100；NOT DEPLOYABLE。
