# NVDA SYSTEM RECOVERY V1.2 REPORT
Date: 2026-12-28 00:43 Asia/Shanghai
Status: PARTIAL PASS (recovery PASS; LIVE market NOT RUN, market closed)

## Pre-check
- VM uptime 3 min at 00:33 CST: VM had restarted; /etc/systemd/system/nvda* missing (overlay /etc lost), service not-found/inactive, no supervisor/collector/worker processes.
- Launch sources intact: NVDA_EXPERIMENT_V1/launch/nvda-experiment.service + 4 preopen service/timer pairs + watchdog.sh.
- DBs intact before recovery: integrity ok, second_records 1951/1954/1954/1952, minute 70 each, budgets 20000/20000/20000/18000, fee_buy=fee_sell=2.1, safety_gate=BLOCKED, broker_orders=FORBIDDEN.

## Recovery (original config, no reinstall, no new DB, no overwrite)
- Installed launch nvda-*.service/.timer to /etc/systemd/system, daemon-reload, enable + start nvda-experiment.service and 4 preopen timers (next Mon 2026-12-28 14:15-14:29 UTC = 09:15-09:29 ET).
- Result: enabled + active. Supervisor 2343, Collector 2349, V36 2350, V361 2351, V362 2352, V37A 2353.
- Funds unchanged 20000/20000/20000/18000, realized 0, trades 0, integrity ok, BLOCKED/FORBIDDEN, no broker order interface used.

## Continuity observation ~10 minutes (00:33:53 -> 00:43:20 CST)
- second_records: V36 1966->2484 (+518), V361 1969->2488 (+519), V362 1969->2486 (+517), V37A 1967->2484 (+517)
- minute_records: 71->81 each (+10)
- Same PIDs throughout (etime 09:40), no worker restart/exit, collector received_ts kept updating.
- Market: price 141.83, continuity=STALE_OR_MARKET_CLOSED (12-24 close), simulated fills prohibited, trades stayed 0. No fabricated live data/fills.
- SQLite: journal_mode=delete; brief read locks observed during writes, retry reads succeeded, integrity ok, writes unaffected. DBs independent (separate files/counts).
- Alerts logged: HEARTBEAT_STALE evidence-only at startup (age 179s from pre-restart heartbeats), MARKET_STALE fills prohibited.

## Verdict
- P0 recovery PASS; P1 continuity PASS (closed-market recording); LIVE fresh market/signals/fills NOT RUN until Mon 22:25-22:30 CST gate.
- Known risk: /etc systemd units do not survive VM replacement; launch/ sources + watchdog/cron recovery required after each VM restart. VM auto-recovery NOT RUN.
