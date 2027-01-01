# NVDA Adaptive KDJ Round60 独立审计报告（2027-01-01 北京时间）

审计对象：开发 commit `d74298a`（基线 `de76c39`，含 Round58
formal supplement `891a2ce`/审计 `9e4e202` PASS conditional）。
审计员与开发方分离，未修改开发代码。系统仍 **NOT DEPLOYABLE**。

## 结论：PASS conditional（无 P0/P1/P2，新 P3×1）

Round59 审计新 P3×1 未具名残余四族确认覆盖/列明；convergence
修复确认有效。新增 P3×1 未具名残余三族（见下，实际闭包干净、
无 claim 影响），留待下一轮开发处置。审计 PASS 不等于可部署、
不等于可跑真实 H1-H4、不证明盈利。

## 四族探针验证（独立自写 59 例 + 刻画 26 例）

- 族1 walrus opcall：别名后用、dict/tuple 容器、BoolOp `and`、
  IfExp else 分支、星号参数、推导式内、嵌套 walrus、walrus 后
  用绑定名、namespace 属性 opcall 均列明 `socket`；装饰器列
  `<non-constant>`；`len` 守卫不误报。参数名 `operator` 遮蔽时
  仍列明（与裸 `operator.call` 一致的保守误报方向，不漏报，
  实际闭包无此拼写，不定级）。
- 族2 嵌套槽位 `box[0].f.g`：别名基对象、append 入容器、
  walrus 中间属性、getattr 链、元组解包、IfExp、四层嵌套、
  推导元素、items 循环取值均列明；缺失嵌套属性、已知属性
  抑制 getattr 默认值、内层作用域遮蔽守卫均不误报。
- 族3 双层 `__getattribute__` 链：方法别名、容器存方法、
  getattr 绑定别名、walrus 链、星号参数、装饰器、builtins
  三层、dict 值存链、嵌套 namespace 上链均列明；`len` 与
  容器实例缺失属性键感知守卫不误报。计算名
  `'__get'+'attribute__'` 未列明，属 docstring 已具名计算名类。
- 族4 星号嵌套推导 + 重绑定：绑定 pairs 变量、if 过滤、
  setcomp、dict items 元组目标、tuple/分支/三次重绑定、
  walrus 星号、append 构建、下标赋值突变均列明（重绑定列
  `<non-constant>`，顺序无关披露成立）；`len` 推导、单绑
  dyn 在第二位、推导目标遮蔽 `im` 守卫不误报。lambda 返回
  walrus opcall 未列明，属已具名函数返回值类。

## 新 P3×1 未具名残余（实际闭包干净，无 claim 影响）

1. 常量名 `setattr()` 调用形：`setattr(ns, 'g', im); ns.g('socket')`
   及容器元素/嵌套属性目标、setattr 后 getattr 取回、
   setattr 存 operator.call 均未列明；而直接属性赋值
   `ns.g = im` 已列明。docstring out-of-scope 行称常量名
   setattr 已覆盖，与实测不符，属未具名残余（非本轮引入，
   本轮探针发现）。
2. 容器存对象属性后下标：`box[0].f['g']('socket')`、
   `box[0].f[0]`、`d['c'].f['g']`、绑定中间属性后下标
   `x = box[0].f; x['g']`、getattr 中间后下标均未列明；
   而 `ns.f['g']`（非容器存）与 `box[0].f.g`（属性后属性）
   均已列明。
3. 星号 dict.values() 解包：`operator.call(*d.values())`、
   字面 dict values、list(values) 星号、values 推导星号
   均未列明；而 for/推导遍历 values 调用、
   `list(d.values())[0]`、星号 list/推导均已列明。

三族均不在实际闭包 14 文件中（闭包重算 dynamic={}），
不影响当前 claim 证据；定级 P3，下一轮覆盖或具名披露。

## convergence 修复验证

- `experiments/round51_oos/evaluator.py` 单文件扫描独立复算
  0.49s 结果 `[]`（开发称 0.38s，同量级）；`corecap/round52.py`
  9.43s 结果 `[]`（开发称 6.56s，负载差异）；峰值 RSS 约
  37MB，无 OOM、无无界增长。
- 自构造 synthetic items 反馈变体 3 例（items 反馈三层、
  zip/enumerate 反馈、嵌套 dictcomp items）均 <0.01s 终止
  结果 `[]`。
- 代码核查：items 条目排除 ANY_ELEM 与 `_synthetic_ids`
  合成 pair；两处克隆点 identity 保持（无替换返回原节点）；
  误报守卫抽查（键感知/遮蔽/已知属性，见上）无语义回归。

## 闭包 / manifest / 隔离

- 实际闭包独立重算：14 文件，`banned=[]`、`dynamic={}`。
- manifest 独立重算：55 文件，`FROZEN_SHA256.json` sha256
  前缀 `f77b7b1c`，逐文件 normalized sha256 drift={}；
  冻结阈值 0.90/300 不变。
- diff（`d74298a`，3 文件）隔离/密钥扫描：无新增 import、
  无 broker/longbridge/systemd/V2 wiring、无密钥、无占位
  假实现（命中仅开发报告自述扫描行）；静态扫描器改动不涉
  未来函数。脏文件 `NVDA_ADAPTIVE_KDJ_SYSTEM_ALL.txt` 与
  3 个未跟踪文件未触碰、未提交。

## 测试（独立复跑）

- 定向 `tests/test_round60.py`：**51 passed in 12.02s**。
- 全量 `.venv/bin/python -m pytest tests validation -q`：
  **1670 passed in 1259.71s exit 0**（单进程独立复跑，
  与开发声明 1670 一致）。

## 状态不变项

holdout 2/13 只计数、未看表现（协调方本轮 fetch：
today_et=20261231 written=[] accumulated=2；审计未查看
OHLC/表现）；P8 BLOCKED_HUMAN 0/100；滑点 REAL/PAPER_DEMO
n=0 INSUFFICIENT_DATA；RF_low RETIRED+FROZEN_FAILED_BASELINE
未动；真实 CLAIM/results 不存在，NO_CLAIM；官方 NYSE 日历
核对仍 NOT VERIFIED（沿历轮）；真实环境检查 NOT VERIFIED；
**NOT DEPLOYABLE**。GitHub Raw 上传由协调方做（Raw pending
coordinator）。
