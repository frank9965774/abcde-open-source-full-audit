# Round32 安全整改报告（2026-12-30，开发方，待独立审计）

对象：Round31 独立审计披露类 P3——write_new_file_exclusive 与 lock
文件无写后 entry identity 校验，final-name ABA 静默（同 uid 前提，
预存残余）。本轮独立探测全部写面：exclusive / lock / atomic /
no_replace / append（已有）/ in-place（已有）/ read（已有）。

## 修复前复现（探针，临时目录）
- exclusive：写期间 entry 被 rename+foreign 占位 -> 静默成功，
  调用方以为 data 在目标名下，实际 foreign。
- lock：open 后 entry 被 swap -> 静默返回已 unlink inode 的 fd，
  flock 锁在孤儿 inode 上，目标名可再建新 lock（双持锁风险）。
- atomic/no_replace：发布后 entry swap -> 静默成功/True，
  目标名指向 foreign inode。

## 修复（deployment/safe_io.py、deployment/reliability.py）
- write_new_file_exclusive：写+close 后 _entry_still_names 校验
  创建 inode；swap -> 结构化 ValueError，foreign entry 不覆盖。
- open_lock_file_no_follow：返回前校验 entry 仍指向打开 inode，
  失败关 fd 结构化拒绝。新增 verify_open_file_entry(path, fh)，
  SingleInstanceLock.heartbeat 写+fsync 后复验，swap 在下一次
  心跳结构化报错，不再静默心跳孤儿 inode。
- atomic_write_bytes：replace 后校验发布 entry = tmp inode。
- atomic_write_bytes_no_replace：link+unlink tmp 后校验 entry
  为所写单链 inode，swap -> 结构化拒绝（不再静默 True）。

## 修复后探针（validation/test_round32_regime_safe_io.py）
exclusive/lock-open/lock-verify/atomic/no_replace 五面 swap 均
结构化拒绝、foreign 字节不变、正常路径无回归；+10 测试含
Regime/AI 标注/研究工件完整性。全量回归见开发报告。

## 残余 P3（如实披露，不宣称清零）
1. 校验是事后检测非预防：swap 落在最终校验之后仍可能
   （同 uid 可 rename 目录项前提不变）。
2. lock 持锁期间 swap 只能在下一次 heartbeat 检出；两次心跳
   之间双持锁窗口存在（窗口=心跳间隔）。
3. 父路径 pin 时跟随一次（操作者选择）、umask 读取窗口、
   ctime 同 tick、replace 无目录 fsync——Round31 披露残余不变。
4. 真实环境时序 NOT VERIFIED。

NOT DEPLOYABLE；真实环境五项 NOT VERIFIED；holdout 1/13 未看；
滑点 n=0；P8 0/100。
