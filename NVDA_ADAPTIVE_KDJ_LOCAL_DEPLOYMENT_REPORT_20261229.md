# 十二层本地电脑部署与跨环境迁移 — 首轮报告（2026-12-29）

结论：部署准备完成，**未实际迁移、不连券商、不发单**；策略仍
NOT DEPLOYABLE，本任务不改变信号净化/Holdout/滑点研究优先级。
等 frank 买到电脑后按实际硬件生成正式安装方案。

## 架构（已核实的前提）
研究代码纯 Python 标准库（无 numpy/pandas/nautilus 实际导入；
requirements.lock 的 uvloop 不支持 Windows 且未被导入，本地不装）。
云端与个人电脑跑同一 git 代码，状态集中在一个数据家
`ADAPTIVE_KDJ_HOME`（config/data/db/logs/backups 分离），迁移 =
git clone + 恢复一个 SHA256 校验的备份 zip。

## 本轮交付
- `deployment/` 包：layout（Linux XDG / Windows LOCALAPPDATA / macOS
  默认家 + env 覆盖，禁用词与过宽路径拒绝）、backup（zip+manifest
  SHA256、SQLite 在线快照、符号链接拒绝、暂存换入恢复、force 清陈旧
  WAL、holdout 只读快照随包）、envcheck（Python/时区/可写/磁盘）、
  fingerprint（钉死输入 CSV 的 KDJ+MACD 输出哈希，CRLF 规范化）、
  CLI `python -m deployment check|init|backup|verify|restore|fingerprint|rotate`。
- `deploy/`：install.sh/start.sh（Linux 首选）、install.ps1/start.ps1
  （原生 Windows，失败即报错不假报成功）、systemd user service+timer
  （Persistent 补跑=重启恢复、每日备份 timer）、logrotate.conf、
  register-windows-task.ps1（每小时 check+holdout+rotate、每日备份，
  StartWhenAvailable 补跑）。
- 版本锁定：`.python-version` 3.13；`requirements-base.txt` 跨平台钉版
  （pytest + Windows tzdata）；`.gitattributes` 固定 LF。
- `database/store.py` 护栏：新增 ADAPTIVE_KDJ_HOME 与平台默认家白名单，
  禁用词检查仍优先（防误操作，非防恶意 env，边界已披露）。
- 手册 `docs/LOCAL_DEPLOYMENT_MIGRATION.md`：双环境架构、Linux 部署、
  Windows 评估（WSL2 推荐 > 原生 > Docker 不推荐）、备份恢复、云端→
  本地迁移 7 步、一致性验收、风险清单（双写分叉/时区/断电/杀毒同步/
  版本漂移/硬件未知）。代码与数据不许只存临时磁盘已写入手册。

## 实测证据
- 全量回归 **272 passed**（259 + 新增部署测试 13）。
- 指纹（云端实测并钉入测试）：input_sha256（CRLF 规范化）
  `ed6cf5cb96c6fc38ac56785cec494b47a84f818983439d17f36c57259e905d1f`，
  fingerprint
  `5000f05afffda7c5c3dbd8c5a88b7f2ca4b9754866f4e27e72dd5c573c883120`
  （390 根，金叉 104/死叉 103）。本地装完比对此值。
- 模拟迁移冒烟：init→backup（自校验）→异目录 restore→check ok，
  配置文件逐字恢复。
- 独立审计：无 P0，7 项 P1 已同日修复（Layout 零校验、restore 非原子/
  陈旧 WAL、manifest format/重复条目、symlink 外泄与 dest 覆盖、
  holdout 不在备份内、Windows 脚本吞失败、默认家与护栏不兼容/SQLite
  URI），P2 中指纹 CRLF 与钉值已修；剩余披露：哈希防损坏不防整体伪造
  （无签名）、备份无自动保留清理（prune 函数已备、未默认启用）、
  Windows 原生路径未在真 Windows 实测（NOT VERIFIED）、流水线状态
  尚未全迁入数据家（holdout 仍写仓库，靠快照+手动拷回）。

## 下一步（不阻塞现有研究）
买电脑后：按硬件定 Linux/WSL2/原生 Windows → clone 同 commit →
install → restore 备份 → 指纹+全量测试验收 → 单活切换 timer，
云端停用并记录。普通工程项由每小时流水线顺带维护。
