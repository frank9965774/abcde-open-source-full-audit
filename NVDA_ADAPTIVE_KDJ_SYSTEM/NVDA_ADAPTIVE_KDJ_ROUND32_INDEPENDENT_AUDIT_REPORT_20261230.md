# NVDA Adaptive KDJ 第32轮独立审计报告（2026-12-30，北京时间）

审计对象：开发提交 `abc6f76`（ENG round32），基线
`a58d17b`（round31 独立审计 PASS，779 passed，manifest
`2cd1cd63…`）。审计员与开发隔离，只审不改开发代码
（仅写本报告/队列/日报条目）；全部结论来自审计员
自写探针在隔离 worktree（修复前 `@a58d17b`、修复后
`@abc6f76`）实际运行，不采信开发自报。三脏文件
（M NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt、??
NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md、??
docs/label_replacement_record.md）原状未改未提交。
隔离：不连券商不下单不付费不部署，不碰 V2/V3.6
四正式/supervisor/systemd/正式 DB；holdout 不看
表现不调参、fetch 未跑；P8 HUMAN_LABEL 未代填。
NOT DEPLOYABLE，真实环境五项 NOT VERIFIED。

## 结论（五状态）

- 第32轮范围：**PASS**。round31 披露类 P3
  （exclusive/lock 无写后 entry 校验）CLOSED，
  atomic/no_replace 发布后校验同步补齐；Regime
  Recognition Engine 六类/UNKNOWN 保护/流式滞回
  实测成立；AI 标注 100 分布与独立性复算一致；
  研究 603 信号/24-30 格净负独立复算一致。
  无新 P0/P1/P2。
- CODE_SECURITY：PASS（第32轮范围；残余 P3 见下）。
- STRATEGY_VALIDATION：PARTIAL，有效性 NOT VERIFIED
  （样本内研究、holdout 1/13 未评估、滑点双池
  n=0 INSUFFICIENT_DATA、P8 0/100）。
- REAL_ENVIRONMENT：NOT VERIFIED（五项未执行）。
- DEPLOYMENT：FAIL / **NOT DEPLOYABLE**。
- P8_HUMAN_LABELING：BLOCKED_HUMAN 0/100
  （AI_LABEL 非人工真值，不得同批训练后称独立验证）。

新 P3（披露类，均不构成权限边界突破，待后续轮次）：
1. `SingleInstanceLock.acquire()` 内 heartbeat 校验
   失败时抛 ValueError 但 `acquired=True`、fh 未关
   （审计探针实测）；已知调用方只捕获 AlreadyRunning，
   故进程级 fail-closed 退出、fd 由 OS 回收；但进程内
   捕获后复用该 lock 对象是隐患，建议 acquire 失败
   清理 acquired/fh。
2. `classify_window(None/42)` 抛 TypeError，与文档
   「非法数据一律 UNKNOWN」不完全一致（dict/str 输入
   返回 UNKNOWN）；RecognitionConfig 未校验，
   `window_bars=0` 时 `list[-0:]` 取全部 bar、
   `confirm_bars=0` 立即切换。研究模块、调用方契约
   前提，定级 P3。
3. `regime/recognition.py`、round32 研究代码与测试
   不在 manifest 48 内（manifest 为 evaluator 传递
   闭包口径）；其 SHA 仅记在研究结果 JSON，AI 标注
   可复现性未被 manifest 锚定，后续改引擎不会触发
   drift。建议后续把 recognition.py 纳入冻结或在
   标注工件中钉引擎 SHA（结果 JSON 已钉，标注 JSON
   未钉引擎文件 SHA、仅记 config）。
4. 研究口径未披露项：603 信号中 53 个距收盘不足
   30 根、未来窗被截断（超时按末根 close），报告
   未点名；信号重叠（581/603 与前一信号间隔
   <30 根）已披露无去重。`candidate_best_in_sample`
   在全负类别（DOWNTREND 最好格精确值 -0.00002%、
   报告记 -0.000）仍命名 candidate，易误读。
5. 流式引擎不校验时间戳/陈旧/重复/形成中 bar，
   「只用已收盘 bar」是调用方契约而非引擎强制；
   confidence 易饱和 1.0（文档已声明非概率）。

残余 P3 定级核查：开发披露的事后检出非预防、lock
心跳窗口双持锁、父路径 pin 跟随一次、umask 窗口、
ctime 同 tick、replace 无目录 fsync，均与审计探针
一致，定级 P3 恰当，不宣称清零。ABA 换回原 inode
在校验前完成时静默成功（数据完好、目录项为原
inode），属事后检出残余的良性情形。

## 1. HEAD / manifest（独立重算）

HEAD `abc6f76` 与任务一致。`build_manifest()` 重算
与冻结文件逐字相等：48 文件，manifest SHA256
`0d0e9eff435a5641c1aeab9d5e89389aa023f6fefbb1595a
218e815f58aaf555`，drift={}，freeze_round
round32_regime_safe_io_entry_checks；evaluator
EXPECTED_MANIFEST_SHA256、REGISTRY、验收矩阵、
ROUND32_MANIFEST 文件四处同步一致。注：
holdout_evaluator.py 原始 SHA 与 manifest 条目不同
系既有归一化口径（EXPECTED 常量归一化），重算
drift 为空，非漂移。diff 共 25 文件；holdout 相关
仅 evaluator EXPECTED 常量一行；无 systemd/
supervisor/V2/V3.6/DB 文件变更。

## 2. exclusive/lock/atomic entry 校验（自写探针）

修复前 `@a58d17b` 探针 39 项复现静默成功：
exclusive 写中 swap（regular/symlink/hardlink/
FIFO/目录/删除/ABA/加 hardlink 8 变体）、lock 开后
swap（6 变体）、atomic 发布后 swap（6 变体）、
no_replace 发布后 swap（6 变体，静默 True）全部
静默，目录项指向 foreign/不存在，调用方无从知晓；
预植 symlink/dangling/hardlink/FIFO/目录/regular
在 exclusive/lock 均结构化拒绝、victim 字节不变、
无挂起（修复前既有）。

修复后 `@abc6f76` 探针 50 项：上述 swap 变体全部
结构化 ValueError「replaced during operation」，
foreign entry 不被覆盖、victim 字节不变；仅 ABA
换回原 inode 静默（良性，见残余）。
`verify_open_file_entry` 对 regular/symlink/
hardlink/FIFO/目录/删除/加 hardlink 全部拒绝；
SingleInstanceLock heartbeat 在 swap 后结构化报错
（不再静默心跳孤儿 inode）；acquire 期 swap 亦
报错（清理残余见新 P3-1）。正常路径无回归：
exclusive 新建、atomic、no_replace True/False、
lock 打开+心跳校验均正常。双持锁窗口仍存在于
两次心跳之间（swap 本身即造成 foreign lock 可被
第二进程取得，审计探针实测），与开发披露一致。

## 3. Regime Recognition Engine（自写探针 49 项）

六类合成窗全部判对（UPTREND/DOWNTREND/RANGE/
RALLY_FADE/DIP_REBOUND，含 RANGE 分数并存时
margin 门生效）；UNKNOWN 保护：空/19 根/NaN/inf/
bool/str/None 值/负/零/缺键/h<l/h<close/l>close
全部 UNKNOWN conf=0；20 根（min_bars 披露值）可
分类；弱漂移（+0.145%/+0.29%）UNKNOWN 不强行
分类。未来泄漏：窗口前历史不影响结果（只取末
30 根）；传入未来 bar 会进窗——引擎无时间概念，
靠调用方只喂已收盘 bar（新 P3-5）。确定性成立；
300 个伪随机窗标签合法、confidence∈[0,1]，
UNKNOWN 111/300 保守。流式滞回：进入确认 3 根、
RANGE->UPTREND 确认+dwell（第 5 根切换）、直接
反转 UPTREND->DOWNTREND 需 5 根、经 UNKNOWN
宽限 3 根后回落、坏数据立即 UNKNOWN 且重入仍需
确认 3 根、交替候选不翻转、命名转换
UPTREND->RALLY_FADE / DOWNTREND->DIP_REBOUND /
DIP_REBOUND->DOWNTREND / RANGE->UPTREND 均可达。
参数全部在 RecognitionConfig 默认值披露，未见
隐藏设定；引擎无 broker/order/执行接线（代码
扫描仅文档提及）。

## 4. AI 标注 100（独立复算）

分布复算一致：UPTREND 9 / DOWNTREND 8 / RANGE 21 /
RALLY_FADE 21 / DIP_REBOUND 14 / UNKNOWN 27。
审计员逐样本只取自身 30 根 OHLC 重跑
classify_window，100/100 标签/置信度/特征/分数
与 ai_labels_100.json 逐字一致；CSV 与 JSON 一致、
HUMAN_LABEL 全空。原 pack SHA256
789ef2f51a330a2bd21422a594430d85315c0b045a77f30233
09184a99bb92d9、pack_anchor f7ffa96ddc7c1a256e6326
017083f66032c61119d2f99a051940ac108e6de631 未改
（diff 未触 pack/模板 CSV）；模板 CSV SHA
73bed88d…；双门实测 validate ok、
validate-labels BLOCKED_HUMAN labeled=0/100 exit2。
独立工件 SHA：ai_labels_100.json c790529d…、
ai_labels_100.csv f7cece6f…。标注代码只读样本
bars 的 OHLC（pack 内 features/human_label 未用作
输入，human_label 全 null 有 assert）；无未来/
收益/预测字段被读。ChatGPT 五批：每批 20 UID、
OHLC 块与 pack 逐根一致（4 位小数）、无 AI_LABEL
（六类词仅出现在指令头各 1 次、UNKNOWN 2 次）、
UID 全集=pack 100 且 index 映射完整顺序一致；
未声称已获 ChatGPT 结果。红线披露（非人工真值、
禁同批训练称独立验证）在报告与工件 warning 中
均明示。

## 5. 研究复算（独立实现交叉核对）

审计员自写 KDJ(9,3,3)+金叉+regime 分组复算：
20 天开发数据（data 14 + data_extra 6，无重叠日、
无 holdout 文件，数据 SHA 全部核对一致）、603
信号与 signals.json 逐条（day/bar_idx/regime/
fake）完全一致；分组 U72/D39/R136/RF72/DR91/
UNK193、假金叉率 48.6/46.2/50.7/48.6/51.6/44.0%
一致（总体 47.9%）。30 格净期望由 signals.json
逐格重算与结果 JSON 一致：精确值 24 负 / 6 正 /
0 零，正格仅 UPTREND TP0.4/0.6、RALLY_FADE
TP0.3/0.4/0.6、UNKNOWN TP0.6 宽 TP 样本内选择；
DOWNTREND 最好格精确 -0.00002%（报告 -0.000
属实）。费用口径：往返 0.0454% = 手续费 0.0054%
（$4.20/$78,000=0.00538% 取整）+ 假设滑点
0.02%/边，net=gross-0.0454 全信号成立；滑点双池
n=0 INSUFFICIENT_DATA、假设非实测已披露。样本内
偏差、信号未去重、UNKNOWN 非可交易类、禁投入
交易均已披露；未披露截断窗 53/603（新 P3-4）。
结论「自适应应对有效性未验证」成立，不宣称盈利。

## 6. 隔离 / 密钥 / 占位扫描

diff 新增行扫描：无 api_key/secret/password/
token/私钥/Longbridge/下单代码（仅文档「no
broker, no orders」一句）；无 TODO/FIXME/占位/
NotImplemented/mock 冒充。recognition.py 与研究
代码无执行接线；研究只读 validation/data +
data_extra。holdout fetch 未跑、未看表现；滑点
n=0；P8 0/100。三脏文件原状。

## 7. 全量测试（隔离 worktree 独立复跑）

`@abc6f76` 隔离 worktree 全量
`pytest tests validation -q`：**789 passed in 1238.23s，exit 0**（与并发审计
同机复跑 CPU 竞争致时长高于开发自报 680.95s，
开发数字分开记录不采信；基线 779+10 一致）。

## 下一轮计划

1. 修新 P3-1 acquire 失败清理；P3-2 输入/config
   校验（None/非序列 -> UNKNOWN、window/confirm
   下限）；评估 recognition.py 纳入 manifest 冻结
   或标注工件钉引擎 SHA（P3-3）。
2. 研究口径补披露截断窗计数；样本外验证设计
   （新开发日、预注册阈值、信号去重/持仓约束），
   禁用 holdout 调参。
3. frank 转发 ChatGPT 五批盲标，回收后只算与
   AI_LABEL 一致率；P8 HUMAN_LABEL 继续等 frank
   本人，BLOCKED_HUMAN 不阻塞其他项。
4. 滑点双池继续积累（n=0）；holdout 积累至
   >=13 完整日后按预注册一次性评估；真实环境
   五项维持 NOT VERIFIED。NOT DEPLOYABLE。
