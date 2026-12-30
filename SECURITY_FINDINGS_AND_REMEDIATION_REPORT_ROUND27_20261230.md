# 安全发现与整改报告（2026-12-30 第27轮，开发方初稿，待独立审计）

范围：第26轮独立审计新 P3 两项（fail-closed）+ 硬链接残余。
开发提交 0248fa1（P3 两项）+ 本续作提交（硬链接）。
NOT DEPLOYABLE；真实环境五项 NOT VERIFIED 未执行；
不连券商、不下单、不部署、不购买、不删历史。
三脏文件（`NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt` 已修改、
`NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md`、
`docs/label_replacement_record.md` 未跟踪）未碰未提交。

## P3-a day_row 不可哈希戳：已修复

修复前复现（基线 5a055ac/b2d9fa4，合成探针）：
`day_row([], "20261230")` / `day_row({}, ...)` 抛
`TypeError: unhashable type`；None/int/bytes/float/tuple
戳修复前已结构化拒绝。修复：early-close 集成员守卫
`dt is not None`，不可哈希戳走结构化拒绝
（complete_counted=False +
invalid_or_noncanonical_day_stamp），不增计数。
全部日期入口（parse_canonical_stamp /
canonical_day_stamp / expected_times / is_complete_day /
complete_days / build_table / holdout_status）对不可哈希
与非 str 戳均不抛未处理异常（测试矩阵覆盖）。
续作补充：`_shape` 非 str/不可哈希分钟标签不抛
TypeError，披露为 incomplete。

## P3-b 无效 UTF-8 日文件：已修复

修复前复现：规范日文件含 0xFF 0xFE 时 build_table 与
sigpurify holdout_status 抛 UnicodeDecodeError
（evaluator 已结构化拒绝）。修复：四面一致结构化拒绝
——文件名+原因披露（fetch skipped reason / sigpurify
days reason / integrity 行 reason / evaluator 跳过），
bars=0、complete=False、SHA 披露或 None，不静默、
不虚增、不推进 >=13 门、不伪装完整。同类：超大 CSV
字段 csv.Error、fetch 重数 time_key 畸形，均结构化
拒绝不崩积累。无效文件不阻挡真实日计数（测试覆盖）。

## 硬链接残余：已实现（前提/残余披露）

修复前复现（HEAD 0248fa1）：同一完整日 inode 硬链接
两个规范日名，build_table/sigpurify 计 2；外部文件
硬链接为规范日名，evaluator 闸门计 1。
修复：st_nlink==1 + O_NOFOLLOW 安全单次读取 +
目录项与打开 inode (dev, ino) 读前/读后一致校验 +
同一 inode 一次扫描不重复计数，四计数面一致
（fetch/sigpurify/integrity/evaluator 按名与
pinned-fd），_migrate_legacy 不洗白硬链接。
修复后：双日名硬链接四面计 0 且披露原因；外部硬链接
计 0；symlink/FIFO/目录拒绝不阻塞；lstat/open 间
替换与读中替换拒绝；正常单链接日四面计 1，真实
holdout 仍 1/13 未误伤。
前提：真实日文件 st_nlink==1（fetch 一次写入）；
硬链接备份（rsync --link-dest 类）将被 fail-closed
拒绝，须换真实副本。
残余（不根治、不声称真实环境验证）：同 UID 读窗口内
ABA 换名、原地改写真实文件，属既有同 UID 信任前提
独立风险；复制同内容不同 inode 由 evaluator
time_key/OHLC/退化校验把关，合成数据残余不变。

## 测试与冻结

+6（round27）+9（hardlink）测试；定向与全量数字见
开发报告。重冻结 47 文件 manifest SHA256
`55440453a540216f2d2b1d8afc308b09f2f750c48093a68d53e8ba5433fb6a64`
drift={}。开发方不自称审计 PASS，待独立审计。
