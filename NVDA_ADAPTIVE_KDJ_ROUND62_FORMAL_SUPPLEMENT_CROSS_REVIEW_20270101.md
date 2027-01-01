# Round62 formal supplement 第二交叉复核（2027-01-01）

与独立审计报告同任务第二部分，单独结论。对象：formal
supplement eec5552（prereg 6113272，base 82ec793）对主区审计
d0727b5（82ec793 的 PASS conditional、新 P3x3、全量 1718
passed 957.82s 单进程）的交叉核对。NOT DEPLOYABLE；holdout
2/13 只计数未读；P8 0/100；滑点 n=0 NOT VERIFIED；RF_low/
KDJ 冻结不变。

## 交叉结论

**主审计 PASS conditional 对其原范围（82ec793）不被推翻；
但其 perf 判据结论已被 formal supplement 取代且新判据
FAIL，本补充整体 NOT PASS（P2 见审计报告）。** 两份结论
不矛盾：主审计按当时预注册 median-of-3+判据环境口径放行，
frank 正式命令明确拒绝该口径，补充按 every-run<5.0s
复测后 load4 3/10 超限 max5.584s——这是判据变严后的
新事实，不是主审计算错。不得把主审计 PASS conditional
或补充的其余项通过写成 formal supplement 完全 PASS。

## 主审计新 P3x3 在补充中的处置核对

- 主 P3-a 动态导入残余四式（setattr 存 operator.call 后
  getattr 取回、getattr(builtins,'setattr')、tuple 键
  box[0].f[('g',)]、*getattr(d,'values')()）：补充 diff
  未触 corecap/闭包扫描，**未处置、仍开放**，closure9
  9/9 只证明现有闭包干净，不覆盖四式。继承 P3。
- 主 P3-b perf 判据机读完备性：**部分处置**。补充已改
  every-run 绑定、classify_process（shell launcher 不误判、
  grep/vim 子串假阳性消除）、PID+cmdline+class before/after
  快照、load3/load4/concurrent 实测（主审计时 NOT VERIFIED
  的三条件已有逐次证据）。残余：loadavg 仍只采样不设门
  （idle 快照 loadavg 3.25+6 monitor）、env/timeout/uv 前缀
  真实 pytest 假阴性、concurrent 自启 pytest 无 CPU 活跃
  证明。且新判据下 load4 FAIL，主审计「idle PASS、load
  NOT VERIFIED」已被「load4 FAIL」取代。
- 主 P3-c 预注册墙钟 + p_floor 舍入：**未变**。6113272
  图序在代码前、墙钟仍 NOT VERIFIED；p_floor 0.001 存储
  与精确 0.0009995 差 5e-7、靠 k/B 恢复，补充报告再次
  明示。继承 P3。

## 数值交叉一致性

- 主审计零影响结论（r58 be18dbb8/r61 4dc5793f 估计/CI
  不变）与补充字段级 diff 一致：补充后仅新增字段，
  无估计/CI/p 变更（新 sha 1b0d99d5/b88a056d）。
- 主审计 Holm 手算（P1 0.015992、H-C 0.017991）未被
  补充改动；rv20 F2 与 P1/H-C 同数据重复已标注，
  F1 跨日失败（0.2474 CI 覆盖 0 Holm0.305847）与主审计
  「rv20 振幅旧20探索非OOS无候选」一致，无新候选产生。
- collect 口径：主审计全量收集 1718（82ec793），补充
  collect-only 1732（+14 formal），节点唯一性审计复算
  一致；但 1718 全量通过不覆盖 eec5552 新代码，补充
  全量/chunked 未跑（directed 498 声称、审计复跑
  formal+r62 共 49 passed），不得引用主审计全量为补充背书。
- manifest55 f77b7b1c drift={}、holdout 2/13、4 个
  CRLF-dirty CSV hash、CLAIM/results 不存在、隔离/密钥
  干净：两边一致，补充未触碰。

## 定级（交叉视角）

无新增 P0/P1。P2 x1 同审计报告（load4 绑定判据未达标，
阻断 formal 关闭）。P3：主 P3-a 四式与主 P3-c 继承开放；
主 P3-b 部分处置后残余并入审计报告 P3-1/P3-3；其余
P3-2/P3-4/P3-5 同审计报告。下一步：load4 every-run<5.0s
新证据或 frank 改判据后复审 P2；动态残余四式覆盖或
docstring 明示 out-of-scope；eec5552 后继代码全量或
chunked（真对账）补跑。NOT DEPLOYABLE，Raw 由主协调。
