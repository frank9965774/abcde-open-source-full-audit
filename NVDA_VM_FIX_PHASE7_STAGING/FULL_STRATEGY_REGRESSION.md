# Full Strategy Regression

Formal Engine (read-only source, isolated temp DB) vs Phase7 StrategyWorker+WriterCore, identical synthetic bars/times/config/initial funds per version.

Compared every tick: K/D/J, golden, signal, reason, fresh, data_gap, equity, position qty. Compared final full tables: account, positions, sim_orders, sim_fills, trades, minute_records, equity_curve, signal_events, second_records, state (excluding architecture-only last_sequence). This covers trigger times, buy/sell qty, order count/status/IDs, fill qty/price, slippage pct, buy/sell fees, per-trade gross/net PnL, minute cash/position/equity/realized/unrealized, cooldown state, TP/SL/90m/15:58, V37A J exit, stale/gap bans.

- Synthetic walk: 240 ticks/version, full-table diff 0. Orders/fills/trades and accounts in raw log.
- Targeted: 35 cases (TP, SL, max-hold, stale/gap no-exit per version; preclose per version; J early; cooldown V361/V362; stale/gap no-buy per version), full-table diff 0.
- Known architecture-only differences excluded and disclosed: writer_requests/writer_audit tables, state.last_sequence, outbox ledger. Minute source label set identical in regression; production source labeling remains deployment concern.
- Real market / real Longbridge data: NOT VERIFIED. Synthetic data explicitly labeled.
