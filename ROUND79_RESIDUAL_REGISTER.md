# Round79 Residual Register（开发侧，2027-01-02 北京时间）

开发侧登记，非审计结论；P 级为开发侧自评供审计复核，
不得自评独立 PASS。审计报告与 formal supplement 由
审计方/后续完成：NVDA_ADAPTIVE_KDJ_ROUND79_AUDIT_REPORT
_20270102.md 尚未产生（占位说明，不得伪造），其 Raw
待审计后补传。

## 本轮处置（Round71 超集残余）

- A 命令识别：-m pytest.__main__/-mpytest.__main__ 已
  识别注入；env 包装真实 pytest 可结构化；shell 包装/
  任意改名 exe/echo 伪造 stdout 永不权威 fail-closed；
  空/None/类型错误具名 InvalidTestCommandError。
- B 状态机：error 上界恒等式、exit1 gap、exit2 身份、
  skipped/xfailed-only 非 passed、exit3/4 证据保留、
  exit5/非法码/超时/信号/记录损坏重复 fail-closed。
- C feed、D bar/ticks：Round71/72 已修复，探针复核
  通过，未重复改代码。

## 未修复残余（披露）

1. P3 进程内测试代码发现 nonce/path 可伪造结构化记录
   （完整性非诚实性，Round69 起披露）。
2. P3 shell -c 包装内合法 pytest 无法注入 plugin，
   fail-closed 误拒（structured_invalid）；内部固定
   路径 [PY,-m,pytest] 不受影响。
3. P3 合法 --continue-on-collection-errors 额外
   collection error 可超 exit1 error 上界 => incomplete
   证据保留；内部路径不使用该 flag。
4. P3 AUD78-P3-1（property data-descriptor 敌意
   getter/setter 等，Round78 审计新 P3x1）不在本轮任务
   范围，未处置，待后续轮次/协调者排期。
5. P3 normalization.py 同类 isinstance 残余在冻结
   manifest55 内，未触碰未重冻结，待协调者决定。
6. 未验证：Windows 真实路径执行（仅 POSIX 字面反斜杠
   文件名探针，Round72）；exit3 真实 internal error
   记录（构造记录验证状态机，真实触发 NOT VERIFIED）；
   OOM 真实 SIGKILL（分类逻辑探针，真实 OOM NOT
   VERIFIED）。

## 状态不变

NO_NEW_DATA_COLLECTED、HOLDOUT=3/13 COUNT_ONLY、
P8=0/100 BLOCKED_HUMAN、REAL_SLIPPAGE_N=0、KDJ 金叉
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_ONLY、
STRATEGY_VALIDATION=NOT_VALIDATED、
DEPLOYMENT=NOT_DEPLOYABLE。工程可靠性修复不证明策略
有效，不宣称可部署。
