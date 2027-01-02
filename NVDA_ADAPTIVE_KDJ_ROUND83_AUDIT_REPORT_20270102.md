# Round83 独立审计报告（2027-01-02 北京时间）

审计结论：**PASS conditional**。无 P0/P1/P2；新 P3
一具名 AUD83-P3-1（见下），条件为该 P3 与既有
OPEN/ACCEPTED/NOT VERIFIED 残余逐项登记、不宣称
关闭，研究状态 NOT DEPLOYABLE 不变。基线 1b8f2b7 →
预注册 6715894 → ENG 6cdd9f5 → 报告 3115d95，
分支 autonomous-12layer-20261229。审计在独立
worktree（/tmp/r83audit 检出 3115d95、/tmp/r83base
检出 6715894）只读复核，主工作区仅追加本报告与
register/queue/status/daily 审计条目，未 git commit、
未上传 GitHub（待协调者）。

最高隔离：只限本项目，未接 V2/四版本/formal
executor/supervisor/systemd/正式 DB，未连券商、
未下单、未付费、未改权限；holdout 3/13 count-only
未读内容；normalization.py 冻结 manifest55 未触碰。
研究状态不变：NO_NEW_DATA_COLLECTED、HOLDOUT=3/13
COUNT_ONLY、P8=0/100 BLOCKED_HUMAN、
REAL_SLIPPAGE_N=0、KDJ 金叉
RETIRED_AS_DIRECTION_PREDICTOR、RF_LOW=
FROZEN_FAILED_BASELINE、RV20=RESEARCH_FEATURE_ONLY、
STRATEGY_VALIDATION=NOT_VALIDATED、
**DEPLOYMENT=NOT_DEPLOYABLE**。工程修复不证明策略
有效，不宣称盈利；历史 FAIL 不删改。

## 1. diff 范围与实现复核

git diff 1b8f2b7..3115d95 共 9 文件、782 增 6 删，
仅含预注册 experiments/round83/PREREGISTRATION.md、
market_data/bars.py、market_data/interfaces.py、
tests/test_round83.py、开发报告、ROUND83_RESIDUAL_
REGISTER.md、queue/status/daily 追加，与任务范围
一致。代码 diff 仅：bars 新增 _field_getattribute
助手 + _TICK_FIELDS + Tick/OHLCV __getattribute__
（Tick eq/repr/hash 复用 _TICK_FIELDS，语义不变）；
interfaces 新增同名助手 + Bar/Order/Fill
__getattribute__。无占位/假实现/TODO/FIXME/
NotImplemented，无未来函数（无数据/时间逻辑改动），
add_fill 与 normalization.py 未被 diff 触碰（hunk
清单核实）。机制与预注册一致：字段名从实例
__dict__ 快照读（pinned dict.__getitem__、EvilDict
覆盖不运行），缺失/无 __dict__ 抛 AttributeError
fail-closed；非字段名走 object.__getattribute__
原路径；敌意 str 子类属性名先 exact-str 快照，
非 str 名走 object 路径抛 TypeError。

语义变更披露属实完整：(i) 字段名外部访问恒返回
__dict__ 值、子类同名 property/类属性（良性哨兵
亦然）被遮蔽——探针实测；(ii) Bar 字段实 11 个，
预注册"十二字段"为笔误，开发报告已更正、复用既有
_BAR_FIELDS 未扩大范围；(iii) 子类 __getattr__ 在
字段缺失时伪造值的新残余，代码注释 + 2 个钉住
测试 + register ACCEPTED 披露属实（探针复现：
字段存在计数 0、缺失伪造 999.0 进 astuple）。

## 2. 独立探针（审计自写，worktree 内运行未提交）

口径：CORE=预注册契约应满足项；HUNT=主动猎新
问题项，HUNT"通过"含已披露残余被实测确认
（残余成立即记确认，不冒充关闭）。

- CORE 34/34：五类敌意全字段 property 子类
  astuple/asdict 计数 0 逐值正确、正常实例逐值、
  外部字段访问遮蔽、缺失字段 AttributeError/
  hasattr False/getattr 默认/astuple-asdict
  fail-closed、EvilDict 计数 0、deepcopy/pickle
  往返（各 5 类 =30），加 OHLCV end_ms、Bar stale
  非字段不变、Tick frozen FrozenInstanceError、
  extra 属性/非字段 property/__class__/__dict__。
- HUNT 22 项：确认成立的已披露残余——子类
  __getattr__ 缺字段伪造、__getattribute__ 覆盖
  运行、子类新增 dataclass 字段（OHLCV 子类
  extra）astuple 敌意 property 运行计数 1、
  monkey-patch 基类 __getattribute__、__class__
  赋值（OHLCV；Tick frozen 下赋值被
  FrozenInstanceError 挡）、asdict deepcopy 敌意
  字段值、astuple 嵌套 dataclass 敌意 property、
  子类 __dict__ property 时字段/astuple 仍绕过
  计数 0 但外部 s.__dict__/vars() 运行敌意代码
  （非字段外部访问 ACCEPTED，无回归）。
  正常语义确认——敌意 str 子类属性名计数 0
  （bars+interfaces）、非 str 名 TypeError、
  dataclasses.replace/fields/is_dataclass 敌意
  子类计数 0 且值正确（Tick+Order）、hasattr
  非字段 RuntimeError 传播（标准语义）、slots
  子类、非 dict __dict__ 赋值被 TypeError 挡、
  copy.copy、vars/dir、eq/repr/hash 无递归、
  良性 property 遮蔽、缺失字段异常 args=('price',)
  无 cause 泄漏、敌意子类 deepcopy/copy/eq/hash/
  repr 计数 0。性能抽查：200k 次字段访问 0.149s
  （约 746ns/次），无递归/病理放大；正式性能门
  240 未重跑、属性访问性能影响仍 NOT VERIFIED
  （与 register 第 12 项一致）。
- 新发现 AUD83-P3-1（P3，非 P0/P1/P2）：敌意
  元类 __mro__ property 在字段访问时运行并抛
  RuntimeError（Tick/Bar 实测计数 1，astuple 同）。
  根源为既有 _instance_dict 的 type(obj).__mro__
  （基线 1b8f2b7 已存在，内部 eq/validate 路径
  早已暴露）；本轮 __getattribute__ 使每次外部
  字段访问/astuple 也经此路径，暴露面扩大
  （改动前 object.__getattribute__ 字段访问计数 0
  成功）。fail-closed 不产生错误值、需敌意子类
  自带元类，故定 P3。修复方向（下轮候选）：
  pinned type.__dict__["__mro__"].__get__(cls)
  取 MRO（探针验证计数 0），两处 _instance_dict
  同改并加钉住测试。本轮不要求回滚，登记
  register 审计段。

## 3. 定向基线复现

独立 worktree 检出预注册 6715894 + 从 6cdd9f5 取
tests/test_round83.py 运行：**25 failed / 38 passed
EXIT=1**，与开发报告基线一致。3115d95 定向：
**63 passed in 0.12s EXIT=0**。

## 4. 全量复跑与 manifest

审计 worktree 内全量 .venv/bin/python -m pytest
tests -q（主项目 .venv 绝对路径，-p no:cacheprovider）：
**2803 passed in 288.67s EXIT=0**（墙钟 4m49.208s），
与开发侧 2803 passed 284.73s 一致（tests 口径；
Round82 的 3350 为 tests+validation 口径不可直接
比较，开发报告披露属实）。

manifest55 独立复算（方法：读 validation/
FROZEN_SHA256.json，逐文件 SHA256，evaluator
自身按既有口径把 EXPECTED_MANIFEST_SHA256 常量
归一化为 64 个 0 后比对）：55 文件，manifest
SHA256 f77b7b1c71c0741afe5924c6e8567f0ed31e53e38f
bf483369d323c1c3e6fc8c，**drift={}**。
normalization.py 不在 diff 内，未触碰未重冻结。

## 5. 隔离与密钥扫描

diff 全文 grep token/password/secret/api key/V2/
formal/systemd/supervisor/broker/longbridge/券商/
下单：命中仅为预注册/开发报告中的隔离声明文字
（"未接 V2/…未连券商、未下单"及扫描方法自述），
代码与测试文件零命中；凭证形态扫描
（sk-/ghp_/github_pat_/AKIA/BEGIN 私钥头）零命中。
无密钥写入，无 V2/formal executor/systemd/
supervisor/券商下单接入。

脏文件 4 个 SHA256 审计前后一致、未提交未删除：
ALL.txt aa4d9b8dc4d7af2597d8750291793a2c796379b9
6573ec4a2dd7d6b2092710d2、ROUND41_REAUDIT
922257c4bd4d0fcd9bd976d4e7a638aaa98c81326f99d2ff9
a49f59af0bc31ea、BOOTSTRAP f1e42cb03ecc66c41757e
8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10、
label_replacement e0a81d13408b317bcf056a12b3b8903
69b17eb8c63b45f31c6c8d555fbea0950。

## 6. 残余逐项复核

register 标记属实：(1) astuple/asdict 敌意
property CLOSED（开发侧）经审计探针+基线复现+
全量确认，审计后可视为关闭（边界残余分列）；
(2) add_fill skip OPEN（diff 未触碰属实，Round84
候选）；(3) 外部属性 ACCEPTED 收窄属实，子情形
(i) __getattribute__ 覆盖、(ii) __getattr__ 缺
字段伪造、(iii) 新增字段、(iv) monkey-patch/
__class__、(v) 字段值 deepcopy/嵌套递归——
register 原标 (iii)(iv)(v) 未实测 NOT VERIFIED，
审计探针已逐项实测确认残余成立（仍 ACCEPTED，
非关闭）；(vi) 非字段语义不变属实。另审计新增
AUD83-P3-1 敌意元类 __mro__（见第 2 节）。
(4) 丢弃 tick completed ACCEPTED、(6) nonce/
shell 等 ACCEPTED：本轮 diff 未触碰，标记沿用
属实（审计未重验其内部细节，不冒充新验证）。
(5) normalization OPEN 待协调者属实。
(7)-(11) AUD79M 18 项/Windows/exit3/OOM/86400
NOT VERIFIED 属实，未写 PASS。(12) 性能影响
NOT VERIFIED 属实（审计仅抽查无病理，未度量
性能门）。

## 7. 结论

**PASS conditional**：无 P0/P1/P2。条件：新 P3
AUD83-P3-1 登记下轮候选处置；add_fill skip、
normalization 继续 OPEN；ACCEPTED/NOT VERIFIED
逐项保留不宣称关闭；holdout 3/13 count-only、
P8 0/100、滑点 n=0、NOT DEPLOYABLE 不变；
Raw 待协调者统一上传回填。审计 worktree 已清理。
