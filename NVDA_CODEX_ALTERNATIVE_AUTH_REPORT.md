# NVDA Codex Alternative Auth Report

日期：2026-12-29。设备授权已暂停（进程 PID 9450 已终止），未继续手机号验证，未使用虚拟号/接码/借号，未购买，未改正式四版本。

## 现状实测
- codex-cli 0.164.0-alpha.9
- codex login status：Not logged in
- codex login --help 支持：默认浏览器登录、--device-auth、--with-api-key（stdin 读 OPENAI_API_KEY）、--with-access-token（stdin 读 CODEX_ACCESS_TOKEN，企业）
- 手机号限制：frank 实测 Google 登录后页面不支持 +86、不支持香港号码、WhatsApp 不支持现有号码。此为账号验证环节限制，非 CLI 缺陷；不得绕过。

## 官方认证方式（官方文档 https://learn.chatgpt.com/docs/auth）
Codex 本地两种登录：
1. Sign in with ChatGPT：会员订阅额度，浏览器流程，凭证返回 CLI 缓存 ~/.codex/auth.json（明文或系统凭证库）。
2. Sign in with API key：OpenAI Platform 账户按标准 API 价单独计费，与 ChatGPT 会员分开、重复付费；部分依赖 ChatGPT workspace/cloud 功能受限。
另 --with-access-token 为企业 Codex access token 路径，个人会员不适用。

## 已有 ChatGPT 会话能否直接授权
不能把手机/浏览器已有 ChatGPT 会话 cookie 直接导入 CLI 冒充登录；官方路径仍需完成一次浏览器/device-auth 授权流程，手机号验证是该流程中账号侧要求。已有会话不绕过验证。不得提取/复制 cookie 或 auth.json。

## API Key 计费（只列明，未创建/购买/充值）
- 需 OpenAI Platform 账户、绑支付方式、预付/后付额度，按模型 token 标准价计费，与 ChatGPT Plus/Pro 会员费无关。
- 适合无头服务器：`printenv OPENAI_API_KEY | codex login --with-api-key`，密钥经安全存储注入，不进聊天/Git/日志。
- 成本不可预估为固定月费，取决于调用量；自主研发高频调用可能显著高于会员。需 frank 审批预算上限后才可执行。

## 其他官方途径
- 在有浏览器的个人电脑上完成 ChatGPT 登录的 Codex（桌面 App/IDE 扩展/CLI），但凭证与该机绑定；把 auth.json 复制到 VM 属凭证迁移，官方未推荐且明文风险高，不建议、不执行。
- Codex cloud 需 ChatGPT 登录，不解决 VM 本地自主引擎调用。
- 企业 access token：需 Business/Enterprise workspace 管理员发放，个人账号无。
- 无官方“免手机号”个人登录途径可确认；账号侧验证问题只能走 OpenAI 官方支持/账号设置，不得绕过。

## 版本兼容
0.164.0-alpha.9 已支持 device-auth/api-key/access-token 三种方式；升级不解决手机号验证。低于 0.166.0 的升级方案此前要求先报告，未擅自升级。

## 结论与待审批选项
A. 暂停 Codex 自主编码，继续由 Muse 子代理执行开发（当前可行，零额外费用）。
B. frank 审批 API Key 预算后，经安全存储注入 Platform key（独立计费）。
C. frank 通过官方支持解决账号手机号验证后，再重试 ChatGPT 会员 device-auth（用会员额度）。
等待 frank 审批，未执行付费或权限变更。
