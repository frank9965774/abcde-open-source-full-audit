# Round41 安全整改报告（2026-12-31）

范围：第40轮独立审计新增 P3x2 的整改。开发方自报，
待独立审计，不自称 PASS。隔离不变：不连
Longbridge/券商、不下单、不部署、不改 V2/V3.6/
supervisor/systemd/正式 DB；真实环境五项
NOT VERIFIED 未执行。NOT DEPLOYABLE。

## P3-a 敌意 __bool__/__iter__ 非结构化崩溃 — 已修

修复前探针 20 项 10/20：guard_rows day __bool__ 抛错、
str 子类 stamp/label __iter__/__len__/__eq__ 抛错均
RuntimeError 传播（fail-closed 但非结构化），含第40轮
join 纯化在 day_row 引入的一例。
修复：plain_str() 以 str.__getitem__ 提取 exact plain
str（不运行子类 dunder）用于 parse_canonical_stamp /
canonical_day_stamp / is_complete_day / expected_times /
_shape / day_row / _label_prefix / _record_et_date；
guard_rows 真值判定结构化；volume 与 build_table
fetched 改 None 判断不咨询 __bool__。
修复后探针 20/20，新增 10 个测试锁定。敌意子类
stamp/label 现按字符判定（完整日仍 True），不再崩溃
也不误拒合法子类。

## P3-b 双读 TOCTOU / AttributeError 读作无 ts_ms — 部分关闭

AttributeError 部分已修：_read_ts_ms 区分已定义
ts_ms（实例 dict/类属性/property/__slots__）抛
AttributeError→结构化拒绝，与真正无定义→仍读 None
（真实无 ts bar 行为不变，测试锁定）。
残余如实披露不冒充解决：①双读期间保持一致、之后
才改变返回值的同进程 TOCTOU；②__getattr__-only
定义抛 AttributeError 仍读作无 ts_ms。内容哈希仍守
holdout 内容本体；仓库内真实调用方不产生此类对象；
同进程敌意代码本可绕过程序性守卫，此为既有声明
边界，非本轮新引入。

## 扫描与状态

- diff 无 TODO/FIXME/NotImplemented 占位；无未来函数
  模式（不涉及信号/窗口逻辑）；无凭证模式命中
  （报告/代码不含密钥）；新增 import 无（标准库既有）。
- 三脏文件原状未碰未提交，sha256 前后一致：
  NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt aa4d9b8d…；
  NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb0…；docs/label_replacement_record.md
  e0a81d13…。
- manifest55 重冻结 01684121a13e2e54b7ad8bdea3683c73
  df0d6000fa589b78345fb74127151e1 drift={}，
  freeze_round=round41_hostile_bool_iter_guard，
  registry/matrix/evaluator 同步，旧 SHA 5e273d9e
  在 .py/.json 零残留。
- holdout 1/13 只计数未看未 fetch；滑点双池 n=0
  INSUFFICIENT_DATA；P8 BLOCKED_HUMAN 0/100；
  十二层 PASS 6 / PARTIAL 6 / FAIL 0；NOT DEPLOYABLE。
