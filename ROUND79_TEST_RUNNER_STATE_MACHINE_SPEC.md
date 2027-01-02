# Round79 Test Runner 状态机规格（预注册冻结，2027-01-02）

对象：experiments/round61/chunked_tests.py 的
_run_once / validate_structured_record(+evidence) /
classify_failure / _summary，以及
structured_pytest_plugin.py 记录格式（schema
round69_structured_pytest_record_v1 不变）。

## 权威来源

- counts（权威计数）只来自 nonce 绑定结构化记录且通过
  下述恒等式；stdout summary 永不权威，只作
  stdout_counts 证据与 disagreement 披露。
- 未识别为 pytest 的命令（含任意改名 exe、env/shell
  包装、echo）：counts={}，exit0 => failure_class=
  unverified_stdout（永不 passed），非 0 按
  oom/timeout/nonzero 分类；stdout 证据保留。
- 识别为 pytest 但记录缺失/损坏/重复键/尾随数据/
  nonce 不符/schema 不符/类型非法 => structured_invalid，
  counts={}，证据（raw sha256/字节数/可解析 counts 及
  trusted 标记）保留在 structured_evidence。
- 超时/信号终止（-9/137 OOM、其他负码、非法正码）：
  永不 passed；即使记录可信，权威 counts={}，可信证据
  保留在 structured_evidence（trusted=true）。

## 计数口径

collected = testscollected（预 deselection 总数，plugin
已加回 deselected）；selected = collected - deselected；
accounted（outcomes）= passed+failed+skipped+xfailed+
xpassed；error 单列（setup error 无 outcome、teardown
error 有 outcome、单 item 最多 setup+teardown 2 条
error 报告，多 fixture teardown 合并为 1 条
ExceptionGroup——2027-01-02 真实 pytest 探针实测）；
gap = selected - accounted（无 outcome 的 selected 数）。

## 恒等式（机器可验证，不满足 fail-closed）

通用：deselected<=collected；accounted<=selected；
全部计数为非负真 int（bool 拒绝）；exitstatus 与进程
exit code 一致（超时/信号除外，见上）。

- exit0：failed=0 且 error=0 且 selected>0 且
  accounted=selected 且 passed+xpassed>=1。
  skipped/xfailed-only、零选中 exit0 =>
  structured_invalid:no_passed_exit0 / partial_exit0，
  证据保留，永不 passed。
- exit1：failed+error>0 且 gap<=error<=gap+selected。
  （gap 个 setup-error item 各至少 1 条 error；teardown
  error 至多 selected 条。error 无上界/掩盖未执行由此
  拒绝；--continue-on-collection-errors 的额外
  collection error 可能超界 => incomplete，证据保留，
  内部固定路径不使用该 flag，披露。）
  class=ordinary_failure。
- exit2（collection 中断）：error>=1 且 accounted=0 且
  deselected=0。selected 为中断时已收集数、总选中数
  未知，状态 collection_incomplete，class=
  ordinary_failure，counts 作为失败证据保留；
  accounted>0 的 exit2（passed 保留无可信 outcomes）
  => structured_invalid，证据保留不可信。
- exit3（internal）/exit4（usage）：incomplete，
  永不 passed，记录 counts 证据保留（trusted 按
  nonce/schema），权威 counts={}。无记录（如 usage
  error 在 plugin 前）=> structured_invalid，stdout
  证据保留。
- exit5（零选中）：accounted=error=selected=0 且
  deselected=collected；class=nonzero_exit，永不 passed。
- 其他 exitstatus（>5/负）：structured_invalid。
- classify_failure(exit0, stdout) 无结构化 counts 时
  返回 unverified_stdout；exit0 且 counts 为
  skipped-only/零 passed 返回 incomplete；exit0 且
  counts 含 failed/errors 返回 ordinary_failure。

## _summary 对账

accounted_same_units 对有可信 evidence 的单位用
selected（outcomes+gap），否则用 outcomes（不含 error，
避免 teardown error 双计）；failure_classes 动态包含
全部出现的 class（含 incomplete/unverified_stdout），
unexecuted/incomplete 单位含新 class。total_* 只汇总
权威 counts。

## 残余边界（披露，不宣称彻底解决）

进程内测试代码若发现 nonce/path 可伪造记录（完整性
非诚实性，Round69 已披露）；shell 包装内 pytest 无法
注入 plugin => fail-closed 误拒；合法 --continue-on-
collection-errors 超界 => incomplete。NOT DEPLOYABLE。
