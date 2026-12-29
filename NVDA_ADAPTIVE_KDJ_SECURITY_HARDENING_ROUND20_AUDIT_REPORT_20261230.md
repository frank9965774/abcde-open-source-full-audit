# Round20 独立审计报告（2026-12-30 北京时间）

结论：PASS（仅限 round20 P3 范围：父文件措辞 + holdout 输入 pinned 读取）。
HEAD 34d9783，只读审计，未编辑代码，未触碰 V2/四版本/formal executor/
supervisor/systemd/正式DB，不连券商、不下单、不真钱、不付费。
holdout 实跑积累 0/13（2026-12-28/29 美股日 cutoff/incomplete 正确拒绝），
未查看 holdout 表现；滑点两池 n=0 INSUFFICIENT_DATA；P8 BLOCKED_HUMAN 0/100。
结论不变：NOT DEPLOYABLE，不构成部署/实盘授权。

## 独立探针 14/14（/tmp 合成数据，自有逻辑）
1. 父组件普通文件：NOT_READY、tmp_cleanup ok、无 claim、父文件未改、
   无 fd 泄漏、幂等；爆炸桩证明未 pin 时不读输入。
2. 路径本身普通文件：BLOCKED_STALE_TMP_CLEANUP、sweep ok=False、无 claim
   （措辞区分两子情形属实）。
3. symlink 日文件：BLOCKED_SYMLINKED_INPUT，claim 未烧（删 symlink 后
   正常 INCONCLUSIVE_FINAL），victim 字节不变。
4. symlink E23：BLOCKED_E23_INPUT，无 claim。
5. FIFO 日文件：BLOCKED_INPUT_READ（fstat 非普通文件），不挂起、无 claim。
6. sweep 后目录换 symlink 指向 victim：输入仍来自 pinned inode，
   victim 零变化，claim 落原目录。
7. complete_days 后日文件换 symlink：BLOCKED_SYMLINKED_INPUT，无 claim。
8. complete_days 后内容变更：BLOCKED_INPUT_CHANGED，无 claim。
9. pinned complete_days 每文件单次读，SHA=解析字节 SHA256；
   by-name 历史语义仅直调路径保留。
10. E23 pinned SHA=解析字节 SHA256；require_pinned 未 pin 拒绝 by-name。
11. load_day_bytes/load_jsonl_bytes 与 by-path 等价（SHA/390 bars/解析）。
12. 措辞与残留披露字符串核实：`or no result can exist` 保留，repo
    by-name 读/unpinned result 读/lock swap/硬链接/best-effort/device
    NOT VERIFIED 均明示未修，旧不精确表述消失。
13. Freeze manifest 独立重算（内存）：47 files，SHA
    b0119a22ff83bb0b032ce3399f4e35b9467cea5459dcdfdfb2d65b0ad24b6e10
    = EXPECTED_MANIFEST_SHA256，drift={}。
14. _read_bytes_at 直接拒绝 FIFO 与 symlink（O_NOFOLLOW+fstat）。

## 测试与 diff
- 定向 round20+19+18：32 passed in 103.48s（审计方复跑）。
- 全量 575 passed 为开发方记录（801.27s），审计方未独立复跑，如实标注。
- diff 13 files：代码集中 holdout_evaluator pinned 输入读+措辞、
  multiday/slippage bytes 解析器（等价）、freeze 轮次字符串。
- 密钥/占位/隔离扫描：新增行无 secret/token/password、无
  TODO/NotImplemented/placeholder、无 broker/order/systemd/DB 引用；
  无未来函数（纯 IO 路径，不涉信号逻辑）。

## 新残留
无新 P0/P1/P2。非阻塞观察（已披露类别）：complete_days by-name 直调
历史语义保留；holdout 目录内硬链接输入只读读入并记 SHA（无 victim
写入）；BLOCKED_INPUT_UNPINNED 在 evaluator 路径不可达（纵深防御）。
真实竞态时序/Windows/VM/断电 NOT VERIFIED。
