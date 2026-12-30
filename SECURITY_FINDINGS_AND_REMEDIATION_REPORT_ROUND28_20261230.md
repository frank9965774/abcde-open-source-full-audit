# 安全发现与整改报告（2026-12-30 第28轮，开发方初稿，待独立审计）

范围：第27轮续作独立审计（2b3a7c8 PASS）新 P3
（holdout_guard 内容哈希 FIFO 挂死，fail-closed 预存）
+ 同类 by-name 读取扫描。NOT DEPLOYABLE；真实环境五项
NOT VERIFIED 未执行；不连券商、不下单、不部署、不购买、
不删历史。三脏文件（`NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt`
已修改、`NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md`、
`docs/label_replacement_record.md` 未跟踪）未碰未提交。

## P3 holdout_guard FIFO 挂死：已修复

修复前复现（临时目录，timeout 探针）：规范日名
`nvda_20261229_1m.csv` 植入 FIFO，
`_holdout_content_hashes()` 按名 `read_text` 无限阻塞
（timeout 5 exit 124），guarded 入口随之挂死；symlink/
硬链接日文件被跟随入哈希集。修复：
`safe_read_regular_file` 安全单次读取（lstat 普通文件、
`O_NOFOLLOW|O_NONBLOCK`、fstat 普通+`st_nlink==1`+
目录项 inode 身份读前/读后一致），FIFO/目录/symlink/
硬链接结构化拒绝不挂死不跟随；正常单链接日哈希不变，
BOM 日仍入哈希集（guard 严于计数面）；缓存键加入
(dev, ino)，同尺寸同 mtime 换 inode 强制重读。
修复后探针：FIFO 立即返回空集，normal/BOM 计入 1，
symlink/硬链接/目录 0。

## 同类扫描修复

fetch 先前 manifest 按名读 + 三处 tmp 写入
（`_write_tmp_no_follow`）、multiday.load_day、实验
provenance glob 哈希五处、p4_p10 隔离扫描、
fetch_yahoo quality/cross_source/write_days 悬空
symlink、slippage load_jsonl、evaluator by-name E23
单次读同字节哈希、p8 pack/labels/源 CSV 读取——
植入 FIFO/symlink/硬链接均结构化拒绝或 fail-loud，
不挂死、不跟随、不覆写 victim。详见开发报告同类扫描节。

## 披露残留（未改）

操作者显式命名路径（load_history_csv、fingerprint、
coding_agent failure_file）、状态/配置固定路径
（soak/engine state、identity、authoritative config）、
backup/logrotate 分类后按名读换名竞态、evaluator
未钉住 claim/result 按名读、仓库代码自读、同 UID
ABA/原地改写、缓存同 inode 原地改写恢复 mtime——
同 UID 信任前提内披露，真实时序 NOT VERIFIED。

## 冻结与测试

重冻结 47 manifest
`71e36ad4e333aacd0a17f8dc7776a1d97f8020b70934c3d35610dce38ba21dc2`
drift={}（取代 55440453）。+10 测试
test_security_round28。全量 tests+validation
691 passed（654.07s，exit 0，基线 681+10）。holdout 1/13 未看
表现，滑点 n=0 INSUFFICIENT_DATA，P8 BLOCKED_HUMAN
0/100，NOT DEPLOYABLE，待独立审计不自称 PASS。
