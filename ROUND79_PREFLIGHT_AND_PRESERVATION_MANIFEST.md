# Round79 Preflight 与 Preservation Manifest（2027-01-02 北京时间）

## 起始状态

- 主工作区 ~/workspace/NVDA_ADAPTIVE_KDJ_SYSTEM，
  分支 autonomous-12layer-20261229，HEAD
  d1c5d682e3b0613b97c422198eb7ccbfc80d569f（Round78 Raw
  回填；与任务所述上轮核验 HEAD 一致，开工重新记录）。
- 开发分支 round79-test-runner-hardening-20270102，
  worktree ~/workspace/NVDA_ADAPTIVE_KDJ_R79，自上述
  HEAD 新建；未 reset/rebase/force，未回退 Round72-78。
- worktree 新鲜检出因 .gitattributes（*.csv eol=lf）与
  仓库内 CRLF blob 不一致出现 22 个 CSV 显示 modified
  （docs/label_trial_100_integrity_audit.csv、
  docs/manual_label_trial_10/manual_labels_10.csv、
  validation/data/nvda_2026*.csv x14、
  validation/data_extra/nvda_2026*.csv x6）；非本轮
  修改，绝不 stage/commit/清理，只显式 add 本轮文件。

## 主工作区 dirty/untracked（原样保留，SHA256 开工记录）

- M NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt
  aa4d9b8dc4d7af2597d8750291793a2c796379b96573ec4a2dd7d6b2092710d2
- ?? NVDA_ADAPTIVE_KDJ_ROUND41_REAUDIT_REPORT_20261231.md
  922257c4bd4d0fcd9bd976d4e7a638aaa98c81326f99d2ff9a49f59af0bc31ea
- ?? NVDA_AUTONOMOUS_BOOTSTRAP_EVIDENCE_AUDIT.md
  f1e42cb03ecc66c41757e8149e1f1ced34fd5560bf8ce1b0f7b17a5536799b10
- ?? docs/label_replacement_record.md
  e0a81d13408b317bcf056a12b3b890369b17eb8c63b45f31c6c8d555fbea0950

收尾须复算一致。ALL.txt/.venv/密钥永不提交。

## Round72-78 提交与审计报告清单

每轮 prereg/ENG/REPORT/AUDIT/Raw 回填五提交（Round72
bdd0225/f58f9dd/bb58355/6e32465/bc920d8；73
a806f64/a7e44e0/fb940a8/42be44d/8f52ddf；74
8eb66f9/31a04eb/9bf1e5a/04019db/18d3a13；75
e4bb786/a7faf84/c8b375a/1e471c0/89230c4；76
2cba1d6/0bf2ced/c438419/30d3ff2/e8ec28b；77
0d581c6/2459f7a/601eecc/c49d89b/18cd068；78
50a03a0/771c628/177f150/44fe02e/d1c5d68）。
报告 NVDA_ADAPTIVE_KDJ_ROUND{72..78}_{DEVELOPMENT,AUDIT}
_REPORT_20270102.md 均在主线。每轮审计 PASS conditional、
新 P3 下轮处置；Round78 新 P3x1 AUD78-P3-1 未在本轮
任务范围（本轮处置 Round71 超集残余），登记残余。

## manifest55

frozen_manifest_sha256()=
f77b7b1c71c0741afe5924c6e8567f0ed31e53e38fbf483369d323c1c3e6fc8c
= EXPECTED_MANIFEST_SHA256，_drift()={}（开工复算）。
normalization.py 在冻结清单内未触碰、不重冻结。

## Round72-78 已修复与当前 HEAD 映射（本轮相关）

| 事项 | 修复轮 | 当前 HEAD 状态 | 本轮 |
|---|---|---|---|
| feed falsy source READY/reason 非字符串 | 71 | 已修复 | 探针复核 |
| forming volume/ticks MAX_TICKS | 71 | 已修复 | 探针复核 |
| _cur 非 OHLCV 具名 ValueError | 72 | 已修复 | 探针复核 |
| pytest 多段版本别名/bytes argv0 | 72 | 已修复 | 探针复核 |
| argv 快照钉死/EvilStr/PathLike TOCTOU | 73 | 已修复 | 探针复核 |
| bars/interfaces 邻近入口与篡改 | 73-78 | 已修复 | 不动 |
| -m pytest.__main__/-mpytest.__main__ | — | 未识别（stdout 路径） | 修复 A |
| env/shell 包装、任意改名 exe stdout 伪造 | — | stdout 计入 counts 判 passed | 修复 A |
| _run_once([]) IndexError、None/类型错误 | — | 意外异常 | 修复 A |
| error 无上界、exit1 掩盖、exit2 无恒等式 | — | structured_ok 放行 | 修复 B |
| skipped-only exit0 判 passed | — | structured_ok+passed | 修复 B |
| exit4/exit3 counts 丢弃 | — | counts={} 无证据字段 | 修复 B |

基线探针实测（2027-01-02，当前 HEAD）：skipped-only/
xfailed-only exit0、error=999 exit1、exit2 passed=50
保留、echo/sh/env 伪造 999 passed 计入并判 passed、
_run_once([]) IndexError、None/123/字符串命令意外
异常、-m pytest.__main__ 走 stdout_non_pytest。
真实 pytest 语义探针：setup+teardown 双 error、多
fixture teardown 合并 1 条、collection exit2
accounted=0、usage exit4 无记录、零选中 exit5。
