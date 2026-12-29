# NVDA Codex Authentication Options Report

Date: 2026-12-29. Read-only check. No keys printed, no purchase, no 401 bypass.

## Current state (verified locally)
- `codex-cli 0.164.0-alpha.9` at /opt/hatch-image/bin/codex
- `codex login status` -> `Not logged in` (exit 1)
- `codex login --help` options: default (browser ChatGPT sign-in), `--device-auth`, `--with-api-key` (stdin), `--with-access-token` (stdin, enterprise)

## Official methods (OpenAI docs https://learn.chatgpt.com/docs/auth)
1. **Sign in with ChatGPT** — subscription access. Uses included ChatGPT plan credits. Browser flow returns credentials to CLI; tokens auto-refresh. This is the preferred path to reuse existing ChatGPT membership, no separate API billing.
2. **API key** — usage-based, billed through OpenAI Platform at standard API rates, separate from ChatGPT subscription. Recommended by OpenAI for programmatic/CI workflows. Extra cost beyond membership.
3. **Codex access token** — Enterprise workspaces only, admin-granted, for trusted non-interactive automation.

## Device auth (headless server)
- `codex login --device-auth` supported in this CLI version (flag present in help).
- Flow: CLI shows one-time code + URL (auth.openai.com/codex/device); user opens URL in own browser/phone, signs in with ChatGPT, enters code. No API key needed, uses subscription quota.
- Suitable for this VM: no local browser callback needed.

## Cost
- ChatGPT sign-in: included plan credits, no extra per-token API charge (subject to plan limits).
- API key: separate pay-as-you-go API pricing, duplicate cost vs membership. Not recommended first.

## Credential storage warning
- Docs: login cached in plaintext `~/.codex/auth.json` or OS keyring; treat like password, never commit/share. VM/cell replacement may lose it, requiring re-login.

## Required user action (paused)
Run device-auth login; frank completes browser confirmation with his ChatGPT account. Steps:
1. Agent runs `codex login --device-auth` and shows code+URL (code is one-time, not a secret key).
2. frank opens URL, signs in, enters code within validity window.
3. Agent verifies `codex login status`, then resumes autonomous engine L1 task.

No purchase or API key needed if ChatGPT plan includes Codex. If plan lacks Codex entitlement, login will fail and API key becomes fallback requiring separate cost authorization.
