# Round80 Nonce 威胁模型（开发侧设计分析，2027-01-02 北京时间）

对象：experiments/round61/chunked_tests.py 结构化记录
机制——_run_once 为识别出的 pytest 子进程生成
secrets.token_hex(16) nonce，经环境变量
NVDA_STRUCTURED_NONCE / NVDA_STRUCTURED_RECORD_PATH
传给 structured_pytest_plugin，plugin 在
pytest_sessionfinish 写 JSON 记录（schema/nonce/
exitstatus/testscollected/counts），父进程
validate_structured_record_evidence 校验 nonce 与
计数恒等式后才采信 counts。stdout 永不权威。

## nonce 能证明什么 / 不能证明什么

能证明（在下述威胁 1 下）：记录由持有本次运行
nonce 的一方写入，且 counts/exitstatus/testscollected
满足 Round79 状态机恒等式、与子进程真实 exit_code
一致；旧记录/其他运行记录/无 nonce 的 stdout 伪造
（echo 999 passed、改名 exe、shell 包装）不能冒充。
这是完整性/新鲜度绑定：记录与本次子进程运行绑定。

不能证明：测试真的执行了、断言真的跑了、counts
语义真实。nonce 是对称秘密且明文存在于子进程
环境与记录文件路径可达范围内；任何能读 env 或
记录路径的代码都能写出恒等式自洽的伪造记录。
完整性不是真实性（honesty）证明：它防的是
"外部/陈旧/无意"伪造，不防"进程内主动"伪造。
不得把 structured_ok 宣传成"测试诚实性已证明"。

## 四类威胁

### 1. 普通进程内代码（可信测试代码，无恶意）
测试代码不读 env、不写记录路径，只正常运行。
nonce 绑定 + 恒等式 + exit_code 一致性足以采信
counts；stdout 伪造行、summary 注入、atexit 打印
均不能改判。残余：测试自身 os._exit/信号终止时
记录缺失或 exitstatus 不符，fail-closed
（structured_invalid/unknown/oom_killed），不误判
passed。这是内部固定路径的实际运行模型。

### 2. 恶意进程内代码（测试代码主动伪造）
测试代码读 os.environ 的 nonce 与记录路径，
atexit 或 sessionfinish 后覆写记录（Round79 审计
实测：passed=999/collected=999 被采信判 passed，
仅 stdout_disagreement=True 为信号；伪造
exitstatus 与真实失败 exit_code 不符时被
exitstatus_mismatch 拦下）。nonce 对此类威胁
零防护：秘密与被测代码同进程同权限。缓解只能靠
进程隔离（见下），加长 nonce/换编码/加校验和
均无效（攻击者可重算一切对称校验）。

### 3. 能访问 env 与临时文件的同机其他进程
记录在 tempfile.mkdtemp 目录（默认 0700）下，
nonce 只经子进程 env 传递。同机同用户进程可读
/proc/<pid>/environ 或猜/扫临时目录后伪造记录；
不同用户受目录权限与 /proc 权限限制。父进程在
子进程退出后立即读记录并 rmtree，窗口为子进程
运行期。nonce 本身不防同用户侧信道；这是本机
同用户信任边界问题，非记录格式问题。

### 4. 能改结构化记录文件（写权限已得手）
一旦能写记录文件且知道 nonce（或能同时改父进程
期望值），一切校验可自洽伪造；不知道 nonce 时
改记录只会触发 nonce_mismatch/nonce_type
fail-closed（Round80 后非 ASCII/空/类型错误亦
具名拒绝不崩溃）。记录文件无签名、无追加日志、
无父进程侧哈希链，事后篡改不可检测——但记录
只在父进程内存中消费一次，不作长期证据存档；
长期证据是父进程写出的 summary JSON 与日志，
其完整性靠仓库提交与 SHA256，不靠 nonce。

## 若要防威胁 2/3：隔离/签名设计分析（本轮不实施）

- 进程隔离：plugin 与被测代码分离——例如父进程
  经 pytest 插件的 hook 收集结果但被测代码在
  独立 worker 中运行、结果经管道回传且 worker
  无 nonce。代价：pytest-xdist 式架构改造、fixture
  语义变化、全量回归重验，属重大改造。
- 非对称签名：plugin 持私钥签名记录、父进程持
  公钥验签，只防威胁 4 的外部篡改；私钥若在
  子进程内，恶意进程内代码可读私钥或调用签名
  接口，仍不防威胁 2。签名密钥放父进程侧签名
  服务则等价于隔离改造。
- 父进程侧独立复核：collect-only 独立计数对账
  （已有 collected_independent）、stdout
  disagreement 信号（已有）、抽样重跑。只能发现
  不一致，不能证明单次 counts 真实。
结论：当前机制定位为"可信测试代码下的完整性
绑定 + fail-closed"，与内部用途匹配；跑不可信
测试代码前必须先做隔离改造并重新预注册/审计。
本轮只做设计分析，不大重构（残余登记第 1 项
ACCEPTED）。

## 状态不变

NO_NEW_DATA_COLLECTED、HOLDOUT=3/13 COUNT_ONLY、
P8=0/100 BLOCKED_HUMAN、REAL_SLIPPAGE_N=0、
STRATEGY_VALIDATION=NOT_VALIDATED、DEPLOYMENT=
NOT_DEPLOYABLE。
