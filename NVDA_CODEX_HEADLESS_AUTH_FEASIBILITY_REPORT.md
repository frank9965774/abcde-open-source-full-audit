# NVDA Codex Headless Auth Feasibility Report

日期：2026-12-29。只读调查，未触发手机号验证，未复制 cookie，未输出 auth.json/凭证，未创建 API Key，未改正式四版本。

## 官方方案（OpenAI 官方认证文档）
来源：https://learn.chatgpt.com/docs/environments/dev-box 及官方 auth 文档镜像。
1. 首选 device code：`codex login --device-auth`（已实测，卡在账号手机号验证）。
2. Fallback A 本地登录复制 auth cache：本地浏览器机 `codex login` 后复制 `~/.codex/auth.json` 到无头机同路径；官方明确当密码保护，不提交/不贴聊天；OS 凭证库存储时可能无文件可复制；一文件一机，token 刷新轮换，共享副本会互相失效。
3. Fallback B SSH 转发 localhost callback：本地 `ssh -L 127.0.0.1:1455:localhost:1455 <remote>`，在该 SSH 会话内远程运行 `codex login`，本地浏览器打开打印地址，callback 经 SSH 回远程 CLI，远程无需公网监听。

## 本 VM 实测
- codex-cli 0.164.0-alpha.9，login status: Not logged in，支持 --device-auth/--with-api-key/--with-access-token。
- VM 只有 ssh 客户端（/usr/bin/ssh），无 sshd 进程、无入站 SSH 服务；网卡仅 loopback + 198.19.0.2/30 私有链路，无公网入站地址。
- 结论：frank 本地电脑无法直接 `ssh -L 1455:... user@VM`，1455 转发前提（可 SSH 登录远程机）当前不成立。需先有 Tailscale/反向隧道等入站通道（属基础设施变更，需批准，未执行）。

## 手机号验证关键判断
两种 fallback 都是同一 ChatGPT OAuth 登录，只是 callback 传输方式不同。手机号验证是账号侧要求，换传输方式不保证绕过；本地电脑登录同样可能触发。不得声称可解决，未经批准不再触发验证尝试。

## auth cache 迁移评估
- 前提：frank 有本地电脑能完成官方 `codex login` 且不卡手机号；当前只有 iPhone 已知，本地电脑可用性 NOT VERIFIED。
- 传输：无入站 SSH，scp 直达 VM 不通；经聊天/Git/普通文件传 auth.json 明文凭证禁止。
- 安全：auth.json 含 access/refresh token，当密码；VM/cell 替换持久化与泄漏风险需单独方案；一机一副本，本地与 VM 共用会轮换失效。

## 结论
当前环境两种 headless fallback 均不可直接执行：SSH 转发缺入站通道，auth cache 缺安全传输通道且本地登录未验证，手机号问题两者都不保证解决。选项不变：A 继续 Muse 子代理零额外费；B 审批 API Key 独立计费；C 官方支持解决手机号后重试 device-auth；D 批准建 Tailscale 入站后重试 1455 转发（仍可能卡手机号）。
等待 frank 审批，未执行付费/权限/基础设施变更。
