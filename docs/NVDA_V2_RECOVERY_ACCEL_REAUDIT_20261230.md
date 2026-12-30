# NVDA V2 STAGING 独立复审（reaudit12，2026-12-30）

对象：`~/workspace/NVDA_V2_R01_R06_STAGING` HEAD `c7f645b`
（P2 修复 `c92981b` + 撤单适配器 `ae3762f` + N7 Mock `9afdf9c` 合并）。
方法：隔离 worktree（detached `c7f645b`）全量重跑 + 审计方自写探针
攻击三组 P2 新变体、撤单适配器竞态/异常、N7 Mock 证据标注。
未下单、未撤单、未解除 BLOCKED、未连券商（撤单/N7 全部 Mock/离线）。

## 结论先行

- **全量重跑：1217 passed**（105.08s，隔离 worktree，pytest 9.2.0）。
  与三提交自报数对齐：1052 + 119 + 46 = 1217。
- **P0：0。P1：0（本轮未发现）。P2：3 组新残余（见下）。P3：若干。**
- **N6 仍 OPEN（真实异机见证未部署）；N7 仍 OPEN（多项 UNVERIFIED）。**
- **未达最终 Paper 启动确认条件。** 仅 N6 未部署一项即不达标
  （既定规则：全部 blocker 过独立审计后才提交最终授权）；叠加本轮
  3 组 P2、N7 UNVERIFIED、撤单错误码 UNVERIFIED、共享 Paper 账户
  快照消解前置条件未满足。不得启动、不得自放行、blocked 保持。

## 1. 三组 P2 修复的攻击结果

探针规模：anchor 约 70 个源码变体、redact 约 90 个形状、
撤单 7 个竞态/异常场景，均为审计方自写、非仓库既有测试复述。

### 1.1 已确认修好（探针被挡/闩锁）

- 条件拼写合并：kwargs 形式 `getattr(object=,name=computed)`、
  列表下标选 alias、try/except、for 循环、walrus、match、
  dict 值条件、format bound-method 条件 alias、vars/dir/eval/globals
  条件 alias、`type(MOD).__getattribute__` 计算名、delattr 计算名、
  setattr kwargs、`object.__getattribute__` 计算名/条件 alias、
  常量切片名与计算名条件合并、两不同常量条件合并、
  methodcaller/attrgetter 计算名、`__builtins__` dict 取 getattr、
  `MOD.__dict__` 条件/boolop 计算键、单元素容器取 alias、
  `format`/`format_map` 字段访问、`import builtins` 计算名、
  `import __main__`、resource/syslog/rlcompleter —— 均
  unfingerprintable（不能声明真实见证）。
- 常量名访问仍内容绑定并闩锁：f-string 直访 `MOD.OBJ.url`、
  `getattr(MOD,'OBJ',None)` 条件式、deepcopy(MOD) 后改
  `obj.url` 均触发 `BLOCK_WITNESS_IDENTITY`；`ast.literal_eval`
  纯函数可指纹属良性。
- redact：NBSP/EM 空格/全角空格/窄 NBSP/VT/FF/LS/PS/NEL 分隔、
  反斜杠分隔、变体选择符/tag 字符/组合符/PUA 邻近形状、
  camelCase/点分/连字符键、Hawk/AWS4/NTLM/Negotiate/Token/ApiKey
  scheme、Cookie/Set-Cookie、X-Api-Key、PEM PRIVATE KEY 块、
  URL fragment access_token、export/curl 形状、`\u0074oken`、
  `%74oken`/`%2574oken`/`&#116;oken`/`token%3D` 双重编码、
  oauth_token/signature、引号包裹值、XML 元素文本 —— 均已脱敏。
  良性样本（status/qty/symbol/price）未误伤。

### 1.2 P2-A：anchor 仍有逃逸拼写与未枚举模块

以下均可指纹、端点可被声明为真实见证（`simulated_witness=False`
且 verify 通过），与 reaudit11 三组 P2 同级：

1. **default-arg held alias**：
   `def t(rec, g=getattr): return g(MOD, ''.join(['OB','J'])).url`
   计算名动态访问经默认参数持有 alias 逃逸。此前 held alias
   （global/closure）已判，`__defaults__` 里的危险 builtin 未判。
2. **未枚举 registry/全局状态模块**（本地 import 与 from-import
   两种拼写均逃逸）：
   - `argparse.ArgumentParser().parse_args()` —— 读 `sys.argv`
     （held parser 实例反而被判 unfingerprintable，本地 import
     拼写不一致）；
   - `fileinput.input().filename()` / `fileinput.filename()` ——
     argv/文件全局状态；
   - `readline.get_history_item(1)` / `read_history_file` ——
     进程历史 registry（条件 alias 拼写亦逃逸）；
   - `code.InteractiveInterpreter().runsource` —— eval/exec 亲缘；
   - `copyreg.dispatch_table` —— pickle dispatch registry；
   - `termios.tcgetattr(0)` —— 终端状态；
   - `email.utils.formatdate(localtime=True)` —— 本地时区状态
     （`time.localtime` 已禁，此亲缘未禁）；
   - `glob.glob/iglob`（含条件 alias）—— 文件系统枚举；
     与已允许的 `os.listdir` 操作原语口径不一致，至少需明确
     归类并统一；
   - `contextlib.redirect_stdout` —— 全局 stdout 替换类引用。

修复原则（与既有白名单式一致）：默认参数/kwonly 默认值中的
危险 alias 按 held alias 判；上述模块纳入 restricted 表
（argparse/fileinput/readline/code/copyreg/termios deny-all 或
白名单，email.utils 限纯函数，glob 与 os.listdir 口径统一）。

### 1.3 P2-B：redact 不可见分隔符长尾 + 裸凭证形状

- 分隔符长尾仍漏：U+115F（Hangul filler）、U+2800（Braille
  blank）、U+FFFC（object replacement）、U+3164、U+FFA0、
  U+2065（未赋值）、中点 U+00B7 / U+2022 / U+2219。
  `token<上述字符>SECRET` 明文保留。reaudit11 原则是「不可见
  字符是分隔符不是删除」，实现仍是枚举式，长尾未收敛为
  类别式（如 Unicode 类别 Cf/Zl/Zp/未赋值/空白类一律分隔）。
- 裸凭证形状无键名上下文时明文保留：JWT
  （`eyJ...eyJ....SECRET`）、`ghp_`、`sk-`、`AKIA`、`xoxb-`、
  `glpat-`、`AIza` 前缀、`ssh-rsa SECRET`。证据存储中若此类
  出现在非 remark 字段将原样落盘。
- P3 附带：`t0ken=`（数字 leet 键名）未脱敏；真实券商键名
  不会出现此形，仅记录。

### 1.4 P2-C：撤单适配器竞态/异常分类两处

Mock transport 实测（未发真实撤单）：

1. **poison check-then-act 竞态**：发送 A 通过 Paper 身份校验、
   阻塞在订单详情读；发送 B 见非 Paper 身份置 poison 并被拒；
   A 释放后仍发出 DELETE 并得 `CANCEL_ACKED`。poison/限流闩
   只在 send 入口查一次，DELETE 发出前不复查。账户通道中途
   变化（凭证切换）时，已在途发送不受 poison 约束。
   修复：DELETE 前在锁内复查 poison/rate_limited。
2. **issued DELETE 的 `CancelNotSentError` 被原样上抛**：
   transport 在 DELETE 已交出后抛 `CancelNotSentError`，
   `_call` 无条件 re-raise（不看 `issued`），与模块 docstring
   「issued 时任何 transport 失败都是 unconfirmed」矛盾。
   上层据此把行回 PENDING（provably-not-sent），存在同 id
   重发、重复 DELETE 路径，破坏 not-sent 不变量。
   现行真实 transport 工厂不抛此类型，故为潜伏洞；修复为
   仅 `issued=False` 时 re-raise，issued 时归 BrokerTimeout。

其余撤单探针通过：详情 executed>qty / 全成仍开放状态均
definite reject 且不发 DELETE；403 归 definite reject+poison
（错误码语义 UNVERIFIED，既有残余，见 §3）；200/code0 即使
message 含 error 仍 ACK（code 为权威，与信封约定一致）。

P3（撤单）：`_budget_s` 为实例共享可变状态，并发不同预算
发送互相钳制 timeout（现行 dispatch 钉死同一预算，影响限于
直调适配器）；`cancel_timeout_s=inf` 被接受、注入时钟返回
NaN 时 timeout 以 NaN 交 transport（dispatch 路径预算钉死
有限值）；transport 重入 send 可致两次 DELETE（违反
transport 不回调契约，适配器自身无在途守卫）。

## 2. N7 Mock 不冒充实测 —— 核查通过

- `tests/test_n7_unverified_mock_scenarios.py` 头部明确标注
  SYNTHETIC/Mock、非实测、不得引作关闭 N7；46 测试全过。
- `docs/N7_VERIFICATION_B_20261230.md` 结论 N7 STILL OPEN，
  逐项 UNVERIFIED 清单与可执行验证方案齐全；分页参考算法
  明确未接线适配器（`has_more=true` 在适配器仍 fail-closed）。
- 未发现 Mock 结果被写成实测结论之处。N7 仍 OPEN 项：
  partial 成交形状/均价/拆笔、pending 类在途行、ExpiredStatus
  形状、非零费用字段、has_more=true 分页语义、client_order_id
  去重、限流桶/429 形状、today/history 日界、最大查询窗口
  （365 天已证、更长 UNVERIFIED）、attach/multi-leg/条件单。

## 3. N6 / 撤单残余（仍 OPEN，不许当已关闭）

- **N6**：GitHub FF-only + Rekor 双锚仅设计稿
  （`docs/N6_GITHUB_REKOR_DUAL_ANCHOR_DESIGN.md`），真实异机
  见证未部署、未注册、未写入；`SimulatedOffhostEndpoint`
  恒 `OK_SIMULATED_ONLY`。整机回滚仍不可检出。
- 撤单：错误码表（已成交/已撤/太迟）UNVERIFIED、ack 语义
  UNVERIFIED、WaitToCancel 重复 DELETE 响应 UNVERIFIED、
  attached/条件单未建模、限流桶配额 UNVERIFIED、共享 Paper
  账户下 UNKNOWN 快照消解可能长期冻结（专用账户或手动单
  建模为接线前置）。适配器默认 disabled、真实 transport
  工厂未被测试调用，接线须审计通过 + frank 明确授权。

## 4. 是否达最终 Paper 启动确认条件

**否。** 缺口清单（任一未关即不达标）：

1. N6 真实异机见证未部署（+ 故障注入 + 独立审计）。
2. 本轮 P2-A/P2-B/P2-C 未修复、未复审。
3. N7 UNVERIFIED 清单未关闭（至少 partial/pending/Expired/
   去重/限流需实测或 frank 明确接受风险并记录）。
4. 撤单错误码/ack 语义未实测；共享账户快照消解前置未满足。
5. 最终授权本身：以上全关后由 frank 提交最终 Paper 启动
   授权，审计方不代行。

在此之前：blocked 保持、不下单、不撤单、不启动
Executor/Runner、不连真实账户。本报告不构成任何授权。

## 附：探针与证据

- 隔离 worktree：detached HEAD `c7f645b`，全量 1217 passed。
- 自写探针（审计方临时文件，未提交仓库）：anchor 变体、
  redact 形状、撤单竞态三组；失败项即 §1.2/§1.3/§1.4 所列，
  其余通过项见 §1.1。良性可指纹项（f-string 直访、常量名
  getattr、ast.literal_eval、deepcopy）经改值闩锁验证，
  不计缺陷。
- 远端核查：GitHub `frank9965774/abcde-open-source-full-audit`
  为公开仓、默认分支 main，上传前目标文件不存在（404）；
  本报告经 contents API 上传（未用 upload.py），Raw 链接
  无登录实测见交付消息。
