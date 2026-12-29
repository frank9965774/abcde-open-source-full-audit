# NVDA V2 LIVE STRATEGY SOURCE AUDIT 20261229
生成: 2026-12-29T13:56:00.088699+08:00 CST。只读审计，未修改/重启/下单。
运行进程: executor PID 15114 `/usr/bin/python3 /home/hatch/workspace/NVDA_V2_UNIFIED/executor.py`; runner PID 15119 同目录 runner.py; systemd nvda-v2u-executor/runner enabled+active, ExecStartPre 对账 broker=541 runner_held=541 local_open=541。
当前持仓: V2U OPEN 541 @142.41117 (本地含0.05%滑点), Demo成交142.32, reason MANUAL_LAUNCH_FRANK_UNIFIED_V2 (非V2信号单)。heartbeat regime=UPTREND s3=s5=true cycle_ok=false closed_cross=false。
Git commit: NVDA_V2_UNIFIED 与 NVDA_EXPERIMENT_V1 均无 .git, commit NOT VERIFIED/不存在，不得编造。

## 文件 SHA256

- `/home/hatch/workspace/NVDA_V2_UNIFIED/executor.py` `5dc6f0d0880617bb4d1e1b24559787a2455d5e2edcd61838728acc3a084e652f`
- `/home/hatch/workspace/NVDA_EXPERIMENT_V1/supervisor/engine.py` `c0b1196d3ca4f04d6b205f0adc240e81b90faef6bbdc08e996f1d652396b8a82`
- `/home/hatch/workspace/NVDA_EXPERIMENT_V1/supervisor/entry_engine_v2.py` `f6ef0a904751baa43ac059730b03b6d95fc5e31f16f5c0f42d538ce2faf8be89`
- `/home/hatch/workspace/NVDA_V2_UNIFIED/runner.py` `6f739c8a4d0fb9cf6a396f013725101d2cfde79ceea96beb3e55ba472332ec29`
- `/home/hatch/workspace/NVDA_V2_UNIFIED/fast_engine.py` `7f522c12de5d3d7b3a83a803e908dc842ffd39209bbdd9a9876bc0ca7b383495`
- `/home/hatch/workspace/NVDA_EXPERIMENT_V1/supervisor/market_time.py` `3c21e57652725731c1a5fc09364fbe4b1a5d3c5f8e38dd4fc85297ba4d48d003`
- `/home/hatch/workspace/NVDA_EXPERIMENT_V1/supervisor/data_gap.py` `953331150c8637e8bd537e74b710603b76e93748d6a7f081c58fedbedba66350`
- `/home/hatch/workspace/NVDA_V2_UNIFIED/launch/pre_start_reconcile.py` `b3a09db757f14849d732a5e1873c268caedeab5842112c8e7e01364d79b1f3d8`
- `/home/hatch/workspace/NVDA_V2_UNIFIED/V2U/config.json` `13494f39b164776846295ed4a20c10da788846d5a99b47a55dd8e9a22ec7537d`

config.json 全文: `{"broker_orders":"FORBIDDEN","budget_usd":78000,"cooldown_min_after_stop":0,"entries_disabled":false,"fee_buy_usd":2.1,"fee_round_trip_usd":4.2,"fee_sell_usd":2.1,"j_early_exit":false,"kd_init":50,"kdj":[9,3,3],"max_hold_min":90,"preclose_exit_et":"15:58","safety_gate":"BLOCKED","slippage_assumption_pct":0.0005,"source_dir":"v2u","stop_loss_pct":0.0025,"symbol":"NVDA","take_profit_pct":0.0015,"version":"V2U"}`

## 1 executor 实际调用链
executor.py 全文:
```python
1: #!/usr/bin/env python3
2: """Sole NVDA KDJ V2 unified executor (78000 cap, Demo routing only).
3: Reuses audited Engine/entry_engine_v2 from NVDA_EXPERIMENT_V1/supervisor.
4: Local sim fills; Demo orders via runner.py reading V2U sim_orders.
5: SAFETY_GATE BLOCKED asserted in config; no live order code here."""
6: import sys, time, json, os
7: from pathlib import Path
8: SUP = Path('/home/hatch/workspace/NVDA_EXPERIMENT_V1/supervisor')
9: sys.path.insert(0, str(SUP))
10: from engine import Engine
11: from latest_io import read_latest, write_json_atomic
12: ROOT = Path(os.environ.get('V2U_ROOT', '/home/hatch/workspace/NVDA_V2_UNIFIED'))
13: LATEST = Path('/home/hatch/workspace/NVDA_EXPERIMENT_V1/common_market_data/latest.json')
14: def main():
15:     eng = Engine(ROOT, 'V2U'); eng.log(f"START V2U pid={os.getpid()}")
16:     while True:
17:         try:
18:             m = read_latest(LATEST)
19:             if m is None:
20:                 write_json_atomic(ROOT/'V2U'/'heartbeat.json', {"pid": os.getpid(), "ts": time.time(), "version": "V2U", "result": {"ok": False, "reason": "waiting_latest_json", "fresh": False, "pos_qty": 0}})
21:             else:
22:                 r = eng.tick(m)
23:                 write_json_atomic(ROOT/'V2U'/'heartbeat.json', {"pid": os.getpid(), "ts": time.time(), "version": "V2U", "result": r, "market_ts": m.get("market_ts"), "continuity": m.get("continuity")})
24:                 if r.get("signal"): eng.log(str(r))
25:         except Exception as e:
26:             eng.log(f"ERROR {type(e).__name__}: {e}")
27:         time.sleep(1)
28: if __name__ == '__main__':
29:     main()
```
即 executor 本身无策略，每秒读 latest.json 调 Engine(ROOT,'V2U').tick(m)。Engine 在 supervisor/engine.py，import entry_engine_v2 五层函数 (engine.py:14)。

## 2 入场判断完整代码 engine.py:130-181
```python
130:         # ---- V2 ENTRY (sole ordinary entry source) ----
131:         closed=[b for b in bars if b.get("ts") is not None and int(b["ts"])+60<=now]
132:         v2_info={}
133:         if closed:
134:             last_closed_ts=int(closed[-1]["ts"])
135:             last_eval=self.get("v2_last_eval_closed_ts")
136:             if last_eval is None:
137:                 # First V2 start: do not consume a stale cross; evaluate from next closed bar.
138:                 self.set("v2_last_eval_closed_ts",last_closed_ts); last_eval=last_closed_ts
139:             if last_closed_ts>last_eval:
140:                 self.set("v2_last_eval_closed_ts",last_closed_ts)
141:                 series=_v2_kdj(closed); ck,cd,cj=series[-1]; pk,pd,_pj=series[-2] if len(series)>1 else (ck,cd,cj)
142:                 if ck<=cd: wait=False
143:                 cross=bool(pk<=pd and ck>cd)
144:                 cyc_d=self.get("v2_cycle") or {"rebound_high":None,"cycle_low":None,"armed":True,"used":False}
145:                 cyc=_V2Cycle(**cyc_d); cyc_ok=cyc.update(closed[-1])
146:                 self.set("v2_cycle",{"rebound_high":cyc.rebound_high,"cycle_low":cyc.cycle_low,"armed":cyc.armed,"used":cyc.used})
147:                 reg=_v2_regime(_tf_closed(closed,5)); s3=_v2_structure(_tf_closed(closed,3)); s5=_v2_structure(_tf_closed(closed,5))
148:                 v2_info={"regime":reg,"s3":s3,"s5":s5,"cycle_ok":bool(cyc_ok),"closed_cross":cross,"closed_ts":last_closed_ts}
149:                 self.set("v2_last_info",v2_info)
150:                 if cross and not pos and not wait and fresh:
151:                     if self.cfg.get("entries_disabled"):
152:                         signal="V2_CROSS_FILTERED"; reason="UNIFIED_SWITCHOVER_OLD_VERSION_DISABLED"; wait=True
153:                         self.event(now,market,price,ck,cd,cj,"V2_ENTRY_FILTERED",reason)
154:                     elif now < (self.get("cooldown_until",0) or 0):
155:                         signal="V2_CROSS_IN_COOLDOWN_VOID"; reason="cooldown signal void, no catch-up"; wait=True
156:                     elif is_preclose(now):
157:                         signal="V2_CROSS_FILTERED"; reason="PRECLOSE_NO_NEW_ENTRY"; wait=True
158:                     elif reg not in ("UPTREND","RANGE") or not s3 or not s5 or not cyc_ok:
159:                         signal="V2_CROSS_FILTERED"; reason=f"regime={reg} s3={s3} s5={s5} cycle={cyc_ok}"; wait=True
160:                         self.event(now,market,price,ck,cd,cj,"V2_ENTRY_FILTERED",reason)
161:                     else:
162:                         _st=_V2State(self.version,self.cfg["budget_usd"],cash=cash)
163:                         gate,gate_reason=_v2_risk(_st,price,True,slip)
164:                         if not gate:
165:                             signal="V2_CROSS_FILTERED"; reason="RISK_GATE_"+gate_reason; wait=True
166:                         else:
167:                             oid=f"{self.version}-BUY-{last_closed_ts}-{int(ck*1000)}"
168:                             if not self.db.execute("SELECT 1 FROM sim_orders WHERE id=?",(oid,)).fetchone():
169:                                 fill_price=price*(1+slip); fee_buy=self.cfg["fee_buy_usd"]; budget=min(self.cfg["budget_usd"],cash); qty=int((budget-fee_buy)//fill_price)
170:                                 if qty>0:
171:                                     self.db.execute("INSERT INTO sim_orders VALUES(?,?,?,?,?,'FILLED_SIM')",(oid,now,"BUY","V2_NEW_CYCLE_GOLDEN_CROSS",price))
172:                                     self.db.execute("INSERT INTO sim_fills VALUES(?,?,?,?,?,?,?,?,NULL,?)",(oid+"-F",oid,now,"BUY",fill_price,qty,fee_buy,slip,"V2 confirmed closed-1m cross; last_done adverse slippage assumption; spread UNVERIFIED"))
173:                                     self.db.execute("INSERT INTO positions(entry_ts,entry_price,qty,jpeak,mfe,mae,status,buy_fee) VALUES(?,?,?,?,0,0,'OPEN',?)",(now,fill_price,qty,j if j>=90 else None,fee_buy))
174:                                     cash-=fill_price*qty+fee_buy; self.db.execute("UPDATE account SET cash=? WHERE id=1",(cash,))
175:                                     signal="BUY"; reason="V2_NEW_CYCLE_GOLDEN_CROSS"
176:                                     cyc.consume(); self.set("v2_cycle",{"rebound_high":cyc.rebound_high,"cycle_low":cyc.cycle_low,"armed":cyc.armed,"used":cyc.used})
177:                                     self.event(now,market,price,ck,cd,cj,"BUY_SIGNAL",reason+f" regime={reg}",oid,None)
178:                                     self.event(now,market,fill_price,ck,cd,cj,"BUY_SIM_FILL",reason,oid,oid+"-F")
179:                 elif cross and not signal:
180:                     signal="V2_CROSS_NO_FILL"; reason="wait_reset" if wait else ("stale_or_discontinuous_market" if not fresh else "position_open")
181:                 self.set("prev_kd",[k,d]); self.set("wait_reset",wait)
```
中文条件 (全部同时满足才 BUY): 新收盘1m bar (last_closed_ts>last_eval, 每根只评一次) + 收盘金叉 pk<=pd 且 ck>cd + 无持仓 + wait_reset=false + fresh + entries_disabled=false + 非冷却 + 非15:58-16:00ET + regime∈{UPTREND,RANGE} + s3 + s5 + cycle_ok + RiskGate通过。被过滤 cross 置 wait=True，须后续收盘 ck<=cd 才清 (142行)。
注意: 买入信号价/本地成交价用 tick 时当前 price (forming价, 167-169行)，不是收盘价也不是下一根开盘价；金叉确认用收盘bar，成交价用确认后当前价。

## 3 KDJ 计算 entry_engine_v2.py:7-13 + engine.py:15-21 (forming版仅监控/退出J)
```python
7: def kdj_series(bars):
8:     k=d=50.0; out=[]
9:     for i,b in enumerate(bars):
10:         w=bars[max(0,i-8):i+1]; lo=min(x['l'] for x in w); hi=max(x['h'] for x in w)
11:         rsv=50.0 if hi==lo else (b['c']-lo)/(hi-lo)*100
12:         k=2/3*k+1/3*rsv; d=2/3*d+1/3*k; out.append((k,d,3*k-2*d))
13:     return out
15: def kdj(bars):
16:     k=d=50.0; j=50.0
17:     for i,b in enumerate(bars):
18:         w=bars[max(0,i-8):i+1]; lo=min(x["l"] for x in w); hi=max(x["h"] for x in w)
19:         rsv=50.0 if hi==lo else (b["c"]-lo)/(hi-lo)*100
20:         k=2/3*k+1/3*rsv; d=2/3*d+1/3*k; j=3*k-2*d
21:     return k,d,j
```
公式: 9根窗口 RSV=(C-minL)/(maxH-minL)*100, hi=lo时50; K=2/3K+1/3RSV; D=2/3D+1/3K; J=3K-2D; 初值50。closed=[ts+60<=now] (131行) 排除 forming。collector latest bars 实测192根，kdj_series 对全部192根重算，初值影响已衰减但窗口起点随collector截断变化。
fresh 定义 engine.py:79-81:
```python
73:     def tick(self,market,now=None):
74:         now=now or time.time(); bars=market.get("bars") or []; price=float(market.get("price") or 0)
75:         if len(bars)<9 or price<=0: return {"ok":False,"reason":"insufficient_bars"}
76:         k,d,j=kdj(bars); prev=self.get("prev_kd"); wait=self.get("wait_reset",False)
77:         # wait_reset cleared ONLY by closed-1m K<=D in V2 block below
78:         golden=bool(prev and prev[0]<=prev[1] and k>d); death=bool(prev and prev[0]>=prev[1] and k<d)
79:         received=float(market.get("received_ts") or market.get("market_ts") or 0)
80:         gap_ok,gap_reason=check_bars(bars)
81:         fresh=gap_ok and market.get("continuity")=="OK" and abs(now-float(market.get("market_ts") or 0))<=120 and abs(now-received)<=10
82:         prev_fresh=self.get("prev_fresh")
83:         if prev_fresh is not False and not fresh: self.event(now,market,price,k,d,j,"MARKET_STALE",str(market.get("continuity"))+" "+gap_reason)
84:         elif prev_fresh is False and fresh: self.event(now,market,price,k,d,j,"MARKET_RECOVERED","continuity OK and timestamps fresh")
85:         self.set("prev_fresh",fresh)
86:         prev_gap=self.get("prev_data_gap")
87:         if not gap_ok and prev_gap is not True: self.event(now,market,price,k,d,j,"DATA_GAP",gap_reason+" sim buy/sell banned")
88:         elif gap_ok and prev_gap is True: self.event(now,market,price,k,d,j,"DATA_RECOVERED","recent 1m bars continuous")
89:         self.set("prev_data_gap",not gap_ok)
90:         if golden: self.event(now,market,price,k,d,j,"GOLDEN_CROSS","prev K<=D, current K>D")
91:         if death: self.event(now,market,price,k,d,j,"DEATH_CROSS","prev K>=D, current K<D")
92:         acct=self.db.execute("SELECT * FROM account WHERE id=1").fetchone(); cash,realized=acct["cash"],acct["realized"]
93:         pos=self.db.execute("SELECT * FROM positions WHERE status='OPEN'").fetchone()
94:         signal=""; reason=""; fill_price=None
95:         slip=self.cfg["slippage_assumption_pct"]
```
fresh = check_bars最近10根连续60s + continuity=OK + market_ts距now<=120s + received距now<=10s。data_gap.py 全文:
```python
1: """1-minute bar continuity check. Missing / duplicate / backward timestamps in
2: the recent window => DATA_GAP (simulated buys AND sells banned). A normal
3: overnight/weekend session break (last bar 15:59 ET or half-day 12:59 ET,
4: next bar 09:30 ET on a later ET date) is not a data gap. No interpolation,
5: no stale-bar filling: recovery only when the recent window is continuous again."""
6: from datetime import time as dtime
7: from market_time import et_datetime
8: WINDOW = 10
9: def _is_session_break(prev_ts, ts):
10:     a, b = et_datetime(prev_ts), et_datetime(ts)
11:     return (b.date() > a.date() and b.time() == dtime(9, 30)
12:             and a.time() in (dtime(15, 59), dtime(12, 59)))
13: def check_bars(bars, window=WINDOW):
14:     """Return (ok, reason). Checks the last `window` bars pairwise."""
15:     if not bars or len(bars) < 2:
16:         return False, "DATA_GAP:insufficient_bars"
17:     recent = bars[-window:]
18:     for a, b in zip(recent, recent[1:]):
19:         diff = b["ts"] - a["ts"]
20:         if diff == 60:
21:             continue
22:         if diff > 60 and _is_session_break(a["ts"], b["ts"]):
23:             continue
24:         if diff == 0:
25:             return False, f"DATA_GAP:duplicate_ts={b['ts']}"
26:         if diff < 0:
27:             return False, f"DATA_GAP:backward_ts {a['ts']}->{b['ts']}"
28:         return False, f"DATA_GAP:missing_minutes diff={diff}s at {a['ts']}->{b['ts']}"
29:     return True, "OK"
```

## 4 3m/5m 结构 entry_engine_v2.py:15-41 + engine.py:39-48
```python
15: def swings(bars, wing=2):
16:     """Fractal swings confirmed only wing bars later (no lookahead when used causally:
17:     caller must only pass closed bars and swing at i is known at i+wing)."""
18:     highs=[]; lows=[]
19:     for i in range(wing,len(bars)-wing):
20:         if all(bars[i]['h']>bars[i+j]['h'] for j in range(-wing,wing+1) if j): highs.append((i,bars[i]['h']))
21:         if all(bars[i]['l']<bars[i+j]['l'] for j in range(-wing,wing+1) if j): lows.append((i,bars[i]['l']))
22:     return highs,lows
23: 
24: def regime(closed5, wing=2):
25:     """L1: price structure only. UNKNOWN if <2 swing highs or lows."""
26:     if len(closed5)<10: return 'UNKNOWN'
27:     hs,ls=swings(closed5,wing)
28:     if len(hs)<2 or len(ls)<2: return 'UNKNOWN'
29:     hh=hs[-1][1]>hs[-2][1]; hl=ls[-1][1]>ls[-2][1]
30:     lh=hs[-1][1]<hs[-2][1]; ll=ls[-1][1]<ls[-2][1]
31:     if hh and hl: return 'UPTREND'
32:     if lh and ll: return 'DOWNTREND'
33:     return 'RANGE'
34: 
35: def structure_up(closed, wing=2):
36:     """L4: last swing high and low both rising, or close breaks last swing high."""
37:     if len(closed)<8: return False
38:     hs,ls=swings(closed,wing)
39:     if not hs: return False
40:     if closed[-1]['c']>hs[-1][1]: return True
41:     return len(hs)>=2 and len(ls)>=2 and hs[-1][1]>hs[-2][1] and ls[-1][1]>ls[-2][1]
39: def _tf_closed(closed,n):
40:     """Aggregate closed 1m bars into complete epoch-aligned n-minute bars only."""
41:     buckets={}
42:     for b in closed: buckets.setdefault(int(b["ts"])//(n*60),[]).append(b)
43:     out=[]
44:     for key in sorted(buckets):
45:         g=buckets[key]
46:         if len(g)==n and all(int(g[i+1]["ts"])-int(g[i]["ts"])==60 for i in range(n-1)):
47:             out.append({"o":g[0]["o"],"h":max(x["h"] for x in g),"l":min(x["l"] for x in g),"c":g[-1]["c"]})
48:     return out
```
判定: wing=2分形摆动 (高点严格大于左右各2根; 低点严格小于)。structure_up: 已收盘聚合bar<8根=False; 无摆动高=False; 最后一根close>最近摆动高=True; 或最近两摆动高抬高且两摆动低抬高。无百分比阈值，纯价格结构。3m/5m 由已收盘1m按epoch对齐聚合，只保留完整3/5根且间隔60s的组，不完整组丢弃。

## 5 Regime entry_engine_v2.py:24-33
见上。UPTREND=最近两摆动高抬高且两摆动低抬高; DOWNTREND=两高降低且两低降低; RANGE=其余混合 (报告所称SIDEWAYS代码中不存在此字符串，实际为RANGE); UNKNOWN=5m已收盘<10根或摆动高/低各<2。入场只允许UPTREND/RANGE，DOWNTREND/UNKNOWN拒绝。

## 6 NewCycle entry_engine_v2.py:43-59 + engine退出写cycle 119-122
```python
43: @dataclass
44: class NewCycle:
45:     """L2: after an exit, record rebound high; new cycle only when a closed 1m
46:     close breaks that high. One entry per cycle; invalidated by new lower low
47:     below cycle low or day change (reset())."""
48:     rebound_high: float=None; cycle_low: float=None; armed: bool=True; used: bool=False
49:     def on_exit(self, rebound_high, cycle_low):
50:         self.rebound_high=rebound_high; self.cycle_low=cycle_low; self.armed=False; self.used=False
51:     def update(self, bar):
52:         if self.rebound_high is None: self.armed=True; return self.armed
53:         if self.cycle_low is not None and bar['l']<self.cycle_low:
54:             self.cycle_low=bar['l']  # deeper low: still same down-leg, not new cycle
55:         if bar['c']>self.rebound_high and not self.used:
56:             self.armed=True
57:         return self.armed and not self.used
58:     def consume(self): self.used=True; self.armed=False
59:     def reset_day(self): self.rebound_high=None; self.cycle_low=None; self.armed=True; self.used=False
108:             if exit_reason and fresh:
109:                 oid=f"{self.version}-SELL-{int(pos['entry_ts'])}"
110:                 if not self.db.execute("SELECT 1 FROM sim_orders WHERE id=?",(oid,)).fetchone():
111:                     fill_price=price*(1-slip); fee_sell=self.cfg["fee_sell_usd"]; fee_buy=pos["buy_fee"] if pos["buy_fee"] is not None else self.cfg["fee_buy_usd"]
112:                     pnl_gross=(fill_price-pos["entry_price"])*pos["qty"]; pnl=pnl_gross-fee_buy-fee_sell
113:                     self.db.execute("INSERT INTO sim_orders VALUES(?,?,?,?,?,'FILLED_SIM')",(oid,now,"SELL",exit_reason,price))
114:                     self.db.execute("INSERT INTO sim_fills VALUES(?,?,?,?,?,?,?,?,NULL,?)",(oid+"-F",oid,now,"SELL",fill_price,pos["qty"],fee_sell,slip,"last_done adverse slippage assumption; spread UNVERIFIED no bid/ask"))
115:                     self.db.execute("UPDATE positions SET status='CLOSED' WHERE id=?",(pos["id"],))
116:                     self.db.execute("INSERT INTO trades(entry_ts,exit_ts,entry_price,exit_price,qty,reason,pnl_net,duration_min,mfe,mae,pnl_gross,fee_buy,fee_sell) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",(pos["entry_ts"],now,pos["entry_price"],fill_price,pos["qty"],exit_reason,pnl,held,mfe,mae,pnl_gross,fee_buy,fee_sell))
117:                     cash+=fill_price*pos["qty"]-fee_sell; realized+=pnl
118:                     self.db.execute("UPDATE account SET cash=?,realized=? WHERE id=1",(cash,realized))
119:                     wait=True; signal="SELL"; reason=exit_reason
120:                     _since=[b for b in bars if b.get("ts",0)>=pos["entry_ts"]-60]
121:                     _rh=max([pos["entry_price"],price]+[b["h"] for b in _since]); _cl=min([pos["entry_price"],price]+[b["l"] for b in _since])
122:                     self.set("v2_cycle",{"rebound_high":_rh,"cycle_low":_cl,"armed":False,"used":False})
123:                     ev={"TAKE_PROFIT_+0.15%":"TAKE_PROFIT","STOP_LOSS_-0.25%":"STOP_LOSS","J_EARLY_EXIT":"J_EARLY_EXIT","MAX_HOLD_90M":"MAX_HOLD_EXIT","PRECLOSE_15:58_ET":"PRECLOSE_EXIT"}[exit_reason]
124:                     self.event(now,market,price,k,d,j,"SELL_SIGNAL",exit_reason,oid,None)
125:                     self.event(now,market,fill_price,k,d,j,"SELL_SIM_FILL",exit_reason,oid,oid+"-F")
126:                     self.event(now,market,price,k,d,j,ev,exit_reason,oid,oid+"-F")
127:                     if exit_reason.startswith("STOP_LOSS") and self.cfg["cooldown_min_after_stop"]:
128:                         self.set("cooldown_until",now+self.cfg["cooldown_min_after_stop"]*60)
129:                     pos=None
```
机制: 退出时 rebound_high=max(entry,exit价,入场前60s至退出bars最高), cycle_low=min(...最低), armed=False。之后每根新收盘bar update: 跌破cycle_low只更新更低低点不解锁; close>rebound_high才 armed=True。买入后 consume used=True armed=False，同周期不能再买；下次退出重置。顶部回落后再次金叉: 若close未突破前轮rebound_high，cycle_ok=false拒绝；突破后才允许。
缺口: reset_day() 定义但 engine 从未调用 (grep仅定义处)，跨日不自动重置；初始/手动启动 cycle 状态来自DB state v2_cycle，当前 rebound_high=142.43 cycle_low=142.12 armed=false used=false。被过滤金叉不 consume，cycle保持armed时后续金叉仍可买 (一次入场限制只在成交后生效)。

## 7 RiskGate entry_engine_v2.py:61-77
```python
61: @dataclass
62: class VersionState:
63:     """Per-version independent state (V36/V361/V362/V37A never share)."""
64:     name:str; budget:float; cooldown_min:int=0; j_exit:bool=False
65:     cash:float=None; pos:dict=None; wait_reset:bool=False; cooldown_until:int=0
66:     cycle:NewCycle=field(default_factory=NewCycle); consumed_crosses:set=field(default_factory=set)
67:     def __post_init__(self):
68:         if self.cash is None: self.cash=self.budget
69: 
70: def risk_gate(state, price, fresh=True, slip=0.0):
71:     """L5: fees 2.10+2.10; TP space must cover fees+slip; no pos/pending/insufficient."""
72:     if not fresh or state.pos is not None or price<=0: return False,'STALE_OR_POSITION'
73:     qty=int((min(state.budget,state.cash)-2.10)//(price*(1+slip)))
74:     if qty<=0: return False,'INSUFFICIENT_FUNDS'
75:     tp_gain=price*0.0015*qty; cost=4.20+2*slip*price*qty
76:     if tp_gain<=cost: return False,f'TP_SPACE_{tp_gain:.2f}<=COST_{cost:.2f}'
77:     return True,'OK'
```
限制: fresh/无pos/price>0 (但engine调用时 _V2State pos恒None、fresh硬编码True，靠150行前置检查); qty=int((min(budget,cash)-2.10)//(price*1.0005))<=0拒绝; TP空间 price*0.0015*qty 必须 > 4.20+2*0.0005*price*qty。无未完成订单检查、无券商可用资金/buy_power检查、无spread/深度检查 (gate内)。拒绝原因 STALE_OR_POSITION/INSUFFICIENT_FUNDS/TP_SPACE<=COST。

## 8 数量/资金/持仓/未完成订单
本地数量 engine.py:169 qty=int((min(78000,cash)-2.10)//(price*1.0005))，cash为本地账本现金 (当前98.47，持仓中)。sim_orders 主键幂等 (168行查oid)。runner 读 sim_orders 未processed单，fast_engine 发Demo单: channel必须lb_papertrading、held与broker reconcile OK、processed去重、429错峰重试。runner.py:38-40 VERSIONS=['V2U'] BUDGET78000; build_order_body 78-93行 REGULAR市价、OVERNIGHT限价+0.10% outside_rth=OVERNIGHT、PRE/POST ANY_TIME。未完成订单仅 ExecStartPre pre_start_reconcile.py 检查 (启动时)，运行中 process_batch 不查券商未完成单列表，靠processed/held/reconcile/BLOCKED。
pre_start_reconcile.py 全文:
```python
#!/usr/bin/env python3
"""ExecStartPre gate: Demo held == runner held == local OPEN pos; no unfinished orders; paper only. Exit 75 = BLOCKED, no start."""
import sys, json, sqlite3, os
sys.path.insert(0,'/home/hatch/workspace/custom-connectors/custom.longbridge/bin')
from longbridge import call
PEND={'NewStatus','WaitToNew','PendingStatus','PartiallyFilledStatus','WaitToReplace','PendingReplaceStatus','WaitToCancel','PendingCancelStatus'}
try:
    stock=call('/v1/asset/stock')['data']['list'][0]
    assert stock['account_channel']=='lb_papertrading', stock['account_channel']
    broker=sum(int(i['quantity']) for i in stock.get('stock_info',[]) if i['symbol']=='NVDA.US')
    orders=call('/v1/trade/order/today')['data']['orders']
    unfinished=[o['order_id'] for o in orders if o['status'] in PEND]
    st=json.load(open(os.environ.get('V2U_STATE','/home/hatch/workspace/NVDA_V2_UNIFIED/runner_state.json')))
    held=int(st.get('held',{}).get('V2U',0))
    c=sqlite3.connect('file:'+os.environ.get('V2U_DB','/home/hatch/workspace/NVDA_V2_UNIFIED/V2U/db.sqlite')+'?mode=ro',uri=True)
    local=c.execute("SELECT COALESCE(SUM(qty),0) FROM positions WHERE status='OPEN'").fetchone()[0]
    print(f"RECONCILE broker={broker} runner_held={held} local_open={local} unfinished={unfinished} blocked={st.get('blocked')}")
    if broker!=held or broker!=local or unfinished or st.get('blocked'): sys.exit(75)
except SystemExit: raise
except Exception as e:
    print('RECONCILE_ERROR',repr(e)); sys.exit(75)

```

## 9 退出 engine.py:96-129
见第6节代码。TP price>=entry*1.0015; SL price<=entry*0.9975; J退出 config j_early_exit=false不生效; held>=90分钟; is_preclose 15:58<=ET<16:00工作日。优先级 TP>SL>J>90m>preclose。退出仅 fresh 时执行 (108行)，行情stale/断档时不卖，TP/SL无券商预挂单，靠每秒tick。TP/SL/90为代码硬编码，未读config take_profit_pct/stop_loss_pct/max_hold_min (grep无引用)，改config不生效。market_time.py:
```python
1: """US market clock helpers. America/New_York handles EST/EDT automatically:
2: regular session 09:30-16:00 ET = 22:30-05:00 Beijing in winter,
3: 21:30-04:00 Beijing in summer. Preclose exit window starts 15:58 ET
4: (04:58 Beijing winter / 03:58 Beijing summer), never hardcoded Beijing."""
5: from datetime import datetime, time as dtime
6: from zoneinfo import ZoneInfo
7: ET = ZoneInfo("America/New_York")
8: def et_datetime(ts):
9:     return datetime.fromtimestamp(ts, ET)
10: def is_regular_session(ts):
11:     dt = et_datetime(ts)
12:     return dt.weekday() < 5 and dtime(9, 30) <= dt.time() < dtime(16, 0)
13: def is_preclose(ts):
14:     dt = et_datetime(ts)
15:     return dt.weekday() < 5 and dtime(15, 58) <= dt.time() < dtime(16, 0)
16: def seconds_to_session(ts):
17:     """Seconds until next weekday 09:29:50 ET (approx, for collector sleep cap)."""
18:     dt = et_datetime(ts)
19:     for add in range(0, 8):
20:         from datetime import timedelta
21:         cand = (dt + timedelta(days=add)).replace(hour=9, minute=29, second=50, microsecond=0)
22:         if cand.weekday() < 5 and cand.timestamp() > ts:
23:             return cand.timestamp() - ts
24:     return 3600.0
25: 
26: def session_at(ts):
27:     """Tradable session (ET): OVERNIGHT 20:00-04:00 (Sun20:00-Fri04:00),
28:     PRE 04:00-09:30, REGULAR 09:30-16:00, POST 16:00-20:00 Mon-Fri,
29:     else CLOSED. frank 2026-12-29: overnight params = regular params."""
30:     dt = et_datetime(ts); t = dt.time(); wd = dt.weekday()
31:     if t >= dtime(20, 0):
32:         return "OVERNIGHT" if wd in (6, 0, 1, 2, 3) else "CLOSED"
33:     if t < dtime(4, 0):
34:         return "OVERNIGHT" if wd in (0, 1, 2, 3, 4) else "CLOSED"
35:     if wd >= 5:
36:         return "CLOSED"
37:     if t < dtime(9, 30):
38:         return "PRE"
39:     if t < dtime(16, 0):
40:         return "REGULAR"
41:     return "POST"
```

## 10 对照不一致/未实现/未验证
1. SIDEWAYS vs RANGE: 报告用语与代码字符串不一致，代码只有RANGE。
2. TP/SL/90硬编码，config参数不生效 (当前数值一致: 0.15%/0.25%/90)。
3. RiskGate pos/pending/fresh检查在engine调用路径被架空 (pos恒None, fresh=True硬编码)，靠前置条件；未完成订单gate未实现。
4. reset_day未调用，跨日周期不重置。
5. 成交价用确认后当前forming price+0.05%滑点假设，非下一根开盘、非真实bid/ask；spread UNVERIFIED (fills assumption明写)。
6. 退出stale时冻结，无券商止损单保护；VM中断期间TP/SL不监控。
7. 首笔541为MANUAL_LAUNCH手动启动单，非V2_NEW_CYCLE_GOLDEN_CROSS，V2信号买入在统一账户尚未发生 NOT VERIFIED。
8. Git commit不存在，版本追溯靠SHA256。
9. entry_engine_v2.py 头注释仍写 STAGING offline research only，但已被正式engine import运行，注释与实际不一致。
10. engine.py 头注释写 Demo routing via UNIFIED_DEMO_RUNNER，实际已迁移 NVDA_V2_UNIFIED/runner.py，注释过期。
11. forming KDJ golden/death事件每秒记录 (prev_kd仅收盘时更新)，不触发入场，但事件日志含假金叉噪声。
12. collector bars长度192根，KDJ/结构窗口随数据截断，长期预热一致性未验证。
结论: 入场五层代码真实存在且在运行路径；上述12项为不一致/缺口，未修改任何代码。
