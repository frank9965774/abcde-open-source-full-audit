"""NVDA experiment engine. KDJ formula copied from existing strategy.py kdj_j():
RSV on latest 9 1m bars incl forming bar, K=2/3K+1/3RSV, D=2/3D+1/3K, J=3K-2D, K=D=50 seed.
Only kgolden logic retained; old regime/opening/rsi/vwap paths in source were unreachable
(loop was for method in ("kgolden",)) and are NOT carried into experiment. No broker order code."""
import json, sqlite3, time, os, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from market_time import is_preclose
from data_gap import check_bars
from db_guard import guard_existing_db, DbGuardError
from db_fencing import claim_epoch_in_txn, FencingRefused
from market_freshness import compute_fresh
def kdj(bars):
    k=d=50.0; j=50.0
    for i,b in enumerate(bars):
        w=bars[max(0,i-8):i+1]; lo=min(x["l"] for x in w); hi=max(x["h"] for x in w)
        rsv=50.0 if hi==lo else (b["c"]-lo)/(hi-lo)*100
        k=2/3*k+1/3*rsv; d=2/3*d+1/3*k; j=3*k-2*d
    return k,d,j
SCHEMA="""
CREATE TABLE IF NOT EXISTS account(id INTEGER PRIMARY KEY CHECK(id=1),initial REAL,cash REAL,realized REAL);
CREATE TABLE IF NOT EXISTS state(k TEXT PRIMARY KEY,v TEXT);
CREATE TABLE IF NOT EXISTS positions(id INTEGER PRIMARY KEY,entry_ts REAL,entry_price REAL,qty INTEGER,jpeak REAL,mfe REAL,mae REAL,status TEXT);
CREATE TABLE IF NOT EXISTS sim_orders(id TEXT PRIMARY KEY,ts REAL,side TEXT,reason TEXT,signal_price REAL,status TEXT);
CREATE TABLE IF NOT EXISTS sim_fills(id TEXT PRIMARY KEY,order_id TEXT,ts REAL,side TEXT,price REAL,qty INTEGER,fee REAL,slippage_pct REAL,spread REAL,assumption TEXT);
CREATE TABLE IF NOT EXISTS trades(id INTEGER PRIMARY KEY,entry_ts REAL,exit_ts REAL,entry_price REAL,exit_price REAL,qty INTEGER,reason TEXT,pnl_net REAL,duration_min REAL,mfe REAL,mae REAL,post_1m REAL,post_3m REAL,post_5m REAL,post_10m REAL,post_15m REAL);
CREATE TABLE IF NOT EXISTS minute_records(minute TEXT PRIMARY KEY,ts REAL,o REAL,h REAL,l REAL,c REAL,v REAL,k REAL,d REAL,j REAL,prev_k REAL,prev_d REAL,golden INTEGER,death INTEGER,signal TEXT,signal_price REAL,reason TEXT,fill_price REAL,pos_qty INTEGER,pos_cost REAL,realized REAL,unrealized REAL,cash REAL,equity REAL,ret_pct REAL,market_ts REAL,source TEXT,continuity TEXT);
CREATE TABLE IF NOT EXISTS equity_curve(ts REAL,equity REAL,cash REAL,unrealized REAL);
CREATE TABLE IF NOT EXISTS signal_events(event_id INTEGER PRIMARY KEY AUTOINCREMENT,version TEXT NOT NULL,event_timestamp REAL NOT NULL,market_timestamp REAL,price REAL,k REAL,d REAL,j REAL,event_type TEXT NOT NULL,reason TEXT,simulated_order_id TEXT,simulated_fill_id TEXT);
CREATE TRIGGER IF NOT EXISTS signal_events_no_update BEFORE UPDATE ON signal_events BEGIN SELECT RAISE(ABORT,'signal_events append-only'); END;
CREATE TABLE IF NOT EXISTS second_records(id INTEGER PRIMARY KEY AUTOINCREMENT,ts REAL NOT NULL,market_ts REAL,price REAL,k REAL,d REAL,j REAL,prev_k REAL,prev_d REAL,golden INTEGER,death INTEGER,signal TEXT,reason TEXT,fresh INTEGER,data_gap INTEGER,pos_qty INTEGER,cash REAL,equity REAL,continuity TEXT);
CREATE TRIGGER IF NOT EXISTS second_records_no_update BEFORE UPDATE ON second_records BEGIN SELECT RAISE(ABORT,'second_records append-only'); END;
CREATE TRIGGER IF NOT EXISTS second_records_no_delete BEFORE DELETE ON second_records BEGIN SELECT RAISE(ABORT,'second_records append-only'); END;
CREATE TRIGGER IF NOT EXISTS signal_events_no_delete BEFORE DELETE ON signal_events BEGIN SELECT RAISE(ABORT,'signal_events append-only'); END;
"""
class Engine:
    def __init__(self,root,version):
        self.root=Path(root); self.dir=self.root/version; self.cfg=json.loads((self.dir/"config.json").read_text()); self.version=version
        assert self.cfg.get("safety_gate")=="BLOCKED" and self.cfg.get("broker_orders")=="FORBIDDEN", "safety config mismatch"
        assert self.cfg.get("preclose_exit_et")=="15:58", "preclose config must be 15:58 ET (04:58 Beijing winter / 03:58 summer)"
        # STAGING Phase2 DB protection: normal startup NEVER auto-creates schema,
        # NEVER auto-initializes account/funds, NEVER auto-migrates. Missing
        # account/schema mismatch stops startup (DbGuardError, stay BLOCKED).
        # Migrations only via db_guard.migrate_with_backup (backup+verify+report).
        self.db_guard_info=guard_existing_db(self.dir/"db.sqlite", expected_initial=self.cfg["budget_usd"])
        self.db=sqlite3.connect(self.dir/"db.sqlite",timeout=10); self.db.row_factory=sqlite3.Row; self.db.isolation_level=None  # Phase3: explicit BEGIN IMMEDIATE/COMMIT only
        # Phase3 fencing identity (supervisor sets env). Epoch alone is NOT
        # enough: owner_instance_id + boot_id required, else writes refused.
        self.fencing_epoch=int(os.environ["NVDA_FENCING_EPOCH"]) if os.environ.get("NVDA_FENCING_EPOCH") else None
        self.fencing_owner=os.environ.get("NVDA_FENCING_OWNER") or None
        self.fencing_boot=os.environ.get("NVDA_FENCING_BOOT") or None
        assert abs(self.cfg.get("fee_buy_usd",0)-2.1)<1e-9 and abs(self.cfg.get("fee_sell_usd",0)-2.1)<1e-9 and abs(self.cfg.get("fee_round_trip_usd",0)-4.2)<1e-9, "fee config must be buy 2.10 + sell 2.10 = 4.20"
        # account existence/initial already verified by guard; never insert/reset here.
        acct=self.db.execute("SELECT initial,cash,realized FROM account WHERE id=1").fetchone()
        assert acct is not None, "account missing after guard (stay BLOCKED)"
    def get(self,k,default=None):
        r=self.db.execute("SELECT v FROM state WHERE k=?",(k,)).fetchone(); return json.loads(r[0]) if r else default
    def set(self,k,v): self.db.execute("INSERT OR REPLACE INTO state VALUES(?,?)",(k,json.dumps(v)))
    def event(self,now,market,price,k,d,j,event_type,reason="",oid=None,fid=None):
        self.db.execute("INSERT INTO signal_events(version,event_timestamp,market_timestamp,price,k,d,j,event_type,reason,simulated_order_id,simulated_fill_id) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
          (self.version,now,market.get("market_ts"),price,k,d,j,event_type,reason,oid,fid))
    def log(self,msg):
        with open(self.dir/"runtime.log","a") as f: f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S%z')} {msg}\n")
    def _tick_txn(self,market,now):
        now=now or time.time(); bars=market.get("bars") or []; price=float(market.get("price") or 0)
        if len(bars)<9 or price<=0: return {"ok":False,"reason":"insufficient_bars"}
        k,d,j=kdj(bars); prev=self.get("prev_kd"); wait=self.get("wait_reset",False)
        if k<=d: wait=False
        golden=bool(prev and prev[0]<=prev[1] and k>d); death=bool(prev and prev[0]>=prev[1] and k<d)
        received=float(market.get("received_ts") or market.get("market_ts") or 0)
        gap_ok,gap_reason=check_bars(bars)
        fresh=gap_ok and compute_fresh(market,now)[0]
        prev_fresh=self.get("prev_fresh")
        if prev_fresh is not False and not fresh: self.event(now,market,price,k,d,j,"MARKET_STALE",str(market.get("continuity"))+" "+gap_reason)
        elif prev_fresh is False and fresh: self.event(now,market,price,k,d,j,"MARKET_RECOVERED","continuity OK and timestamps fresh")
        self.set("prev_fresh",fresh)
        prev_gap=self.get("prev_data_gap")
        if not gap_ok and prev_gap is not True: self.event(now,market,price,k,d,j,"DATA_GAP",gap_reason+" sim buy/sell banned")
        elif gap_ok and prev_gap is True: self.event(now,market,price,k,d,j,"DATA_RECOVERED","recent 1m bars continuous")
        self.set("prev_data_gap",not gap_ok)
        if golden: self.event(now,market,price,k,d,j,"GOLDEN_CROSS","prev K<=D, current K>D")
        if death: self.event(now,market,price,k,d,j,"DEATH_CROSS","prev K>=D, current K<D")
        acct=self.db.execute("SELECT * FROM account WHERE id=1").fetchone(); cash,realized=acct["cash"],acct["realized"]
        pos=self.db.execute("SELECT * FROM positions WHERE status='OPEN'").fetchone()
        signal=""; reason=""; fill_price=None
        slip=self.cfg["slippage_assumption_pct"]
        if pos:
            mfe=max(pos["mfe"] or 0,price/pos["entry_price"]-1); mae=min(pos["mae"] or 0,price/pos["entry_price"]-1)
            jpeak=pos["jpeak"]
            if self.cfg["j_early_exit"] and j>=90: jpeak=max(jpeak or j,j)
            self.db.execute("UPDATE positions SET mfe=?,mae=?,jpeak=? WHERE id=?",(mfe,mae,jpeak,pos["id"]))
            held=(now-pos["entry_ts"])/60
            exit_reason=None
            if price>=pos["entry_price"]*1.0015: exit_reason="TAKE_PROFIT_+0.15%"
            elif price<=pos["entry_price"]*0.9975: exit_reason="STOP_LOSS_-0.25%"
            elif self.cfg["j_early_exit"] and jpeak and j<=jpeak-3 and (price*(1-slip)-pos["entry_price"])*pos["qty"]-self.cfg["fee_round_trip_usd"]>0: exit_reason="J_EARLY_EXIT"  # net of sell slippage + full round-trip fee; entry_price already includes buy slippage
            elif held>=90: exit_reason="MAX_HOLD_90M"
            elif is_preclose(now): exit_reason="PRECLOSE_15:58_ET"
            if exit_reason and fresh:
                oid=f"{self.version}-SELL-{int(pos['entry_ts'])}"
                if not self.db.execute("SELECT 1 FROM sim_orders WHERE id=?",(oid,)).fetchone():
                    fill_price=price*(1-slip); fee_sell=self.cfg["fee_sell_usd"]; fee_buy=pos["buy_fee"] if pos["buy_fee"] is not None else self.cfg["fee_buy_usd"]
                    pnl_gross=(fill_price-pos["entry_price"])*pos["qty"]; pnl=pnl_gross-fee_buy-fee_sell
                    self.db.execute("INSERT INTO sim_orders VALUES(?,?,?,?,?,'FILLED_SIM')",(oid,now,"SELL",exit_reason,price))
                    self.db.execute("INSERT INTO sim_fills VALUES(?,?,?,?,?,?,?,?,NULL,?)",(oid+"-F",oid,now,"SELL",fill_price,pos["qty"],fee_sell,slip,"last_done adverse slippage assumption; spread UNVERIFIED no bid/ask"))
                    self.db.execute("UPDATE positions SET status='CLOSED' WHERE id=?",(pos["id"],))
                    self.db.execute("INSERT INTO trades(entry_ts,exit_ts,entry_price,exit_price,qty,reason,pnl_net,duration_min,mfe,mae,pnl_gross,fee_buy,fee_sell) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",(pos["entry_ts"],now,pos["entry_price"],fill_price,pos["qty"],exit_reason,pnl,held,mfe,mae,pnl_gross,fee_buy,fee_sell))
                    cash+=fill_price*pos["qty"]-fee_sell; realized+=pnl
                    self.db.execute("UPDATE account SET cash=?,realized=? WHERE id=1",(cash,realized))
                    wait=True; signal="SELL"; reason=exit_reason
                    ev={"TAKE_PROFIT_+0.15%":"TAKE_PROFIT","STOP_LOSS_-0.25%":"STOP_LOSS","J_EARLY_EXIT":"J_EARLY_EXIT","MAX_HOLD_90M":"MAX_HOLD_EXIT","PRECLOSE_15:58_ET":"PRECLOSE_EXIT"}[exit_reason]
                    self.event(now,market,price,k,d,j,"SELL_SIGNAL",exit_reason,oid,None)
                    self.event(now,market,fill_price,k,d,j,"SELL_SIM_FILL",exit_reason,oid,oid+"-F")
                    self.event(now,market,price,k,d,j,ev,exit_reason,oid,oid+"-F")
                    if exit_reason.startswith("STOP_LOSS") and self.cfg["cooldown_min_after_stop"]:
                        self.set("cooldown_until",now+self.cfg["cooldown_min_after_stop"]*60)
                    pos=None
        if not pos and golden and not wait and fresh:
            if now < (self.get("cooldown_until",0) or 0):
                signal="GOLDEN_IN_COOLDOWN_VOID"; reason="cooldown signal void, no catch-up"
            else:
                oid=f"{self.version}-BUY-{int(market.get('market_ts') or now)}-{int(k*1000)}"
                if not self.db.execute("SELECT 1 FROM sim_orders WHERE id=?",(oid,)).fetchone():
                    fill_price=price*(1+slip); fee_buy=self.cfg["fee_buy_usd"]; budget=min(self.cfg["budget_usd"],cash); qty=int((budget-fee_buy)//fill_price)
                    if qty>0:
                        self.db.execute("INSERT INTO sim_orders VALUES(?,?,?,?,?,'FILLED_SIM')",(oid,now,"BUY","NEW_GOLDEN_CROSS",price))
                        self.db.execute("INSERT INTO sim_fills VALUES(?,?,?,?,?,?,?,?,NULL,?)",(oid+"-F",oid,now,"BUY",fill_price,qty,fee_buy,slip,"last_done adverse slippage assumption; spread UNVERIFIED no bid/ask"))
                        self.db.execute("INSERT INTO positions(entry_ts,entry_price,qty,jpeak,mfe,mae,status,buy_fee) VALUES(?,?,?,?,0,0,'OPEN',?)",(now,fill_price,qty,j if j>=90 else None,fee_buy))
                        cash-=fill_price*qty+fee_buy; self.db.execute("UPDATE account SET cash=? WHERE id=1",(cash,))
                        signal="BUY"; reason="NEW_GOLDEN_CROSS"
                        self.event(now,market,price,k,d,j,"BUY_SIGNAL",reason,oid,None)
                        self.event(now,market,fill_price,k,d,j,"BUY_SIM_FILL",reason,oid,oid+"-F")
        elif golden and not signal: signal="GOLDEN_NO_FILL"; reason="wait_reset" if wait else (gap_reason if not gap_ok else ("stale_or_discontinuous_market" if not fresh else "position_open"))
        self.set("prev_kd",[k,d]); self.set("wait_reset",wait)
        pos=self.db.execute("SELECT * FROM positions WHERE status='OPEN'").fetchone()
        unreal=((price-pos["entry_price"])*pos["qty"]) if pos else 0.0
        equity=cash+((price*pos["qty"]) if pos else 0)
        minute=time.strftime("%Y-%m-%dT%H:%M",time.gmtime(now+8*3600)); b=bars[-1]
        cols=[r[1] for r in self.db.execute("PRAGMA table_info(minute_records)")]
        vals=(minute,now,b["o"],b["h"],b["l"],b["c"],b.get("v",0),k,d,j,prev[0] if prev else None,prev[1] if prev else None,int(golden),int(death),signal,price if signal else None,reason,fill_price,pos["qty"] if pos else 0,pos["entry_price"] if pos else None,realized,unreal,cash,equity,(equity/self.cfg["budget_usd"]-1)*100,market.get("market_ts"),market.get("source"),market.get("continuity"))
        if "received_ts" in cols: vals=vals+(received,market.get("data_quality") or market.get("continuity"))
        ph=",".join("?"*len(vals)); names=",".join(cols[:len(vals)])
        preserve={"golden","death","signal","signal_price","reason","fill_price"}
        updates=",".join((f"{c}=CASE WHEN minute_records.signal IS NOT NULL AND minute_records.signal<>'' THEN minute_records.{c} ELSE excluded.{c} END" if c in preserve else f"{c}=excluded.{c}") for c in cols[1:len(vals)])
        # One row per natural minute (PK); within-minute refresh only forward in time, never backward overwrite.
        self.db.execute(f"INSERT INTO minute_records({names}) VALUES({ph}) ON CONFLICT(minute) DO UPDATE SET {updates} WHERE excluded.ts>minute_records.ts",vals)
        # post-trade marks
        for mins,col in [(1,"post_1m"),(3,"post_3m"),(5,"post_5m"),(10,"post_10m"),(15,"post_15m")]:
            self.db.execute(f"UPDATE trades SET {col}=? WHERE {col} IS NULL AND exit_ts+?<=?",(price,mins*60,now))
        self.db.execute("INSERT INTO second_records(ts,market_ts,price,k,d,j,prev_k,prev_d,golden,death,signal,reason,fresh,data_gap,pos_qty,cash,equity,continuity) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
          (now,market.get("market_ts"),price,k,d,j,prev[0] if prev else None,prev[1] if prev else None,int(golden),int(death),signal,reason,int(fresh),int(not gap_ok),pos["qty"] if pos else 0,cash,equity,market.get("continuity")))
        if self.get("last_equity_minute")!=minute:
            self.db.execute("INSERT INTO equity_curve VALUES(?,?,?,?)",(now,equity,cash,unreal)); self.set("last_equity_minute",minute)
        return {"ok":True,"k":k,"d":d,"j":j,"golden":golden,"signal":signal,"reason":reason,"fresh":fresh,"data_gap":not gap_ok,"gap_reason":gap_reason,"equity":equity,"pos_qty":pos["qty"] if pos else 0}

    def _guarded_write_txn(self, fn, before_commit_hook=None):
        """BEGIN IMMEDIATE -> in-DB epoch claim -> fn() writes ->
        lease commit_guard (mutex held) -> COMMIT. Any fencing failure
        rolls back the whole transaction; funds/history untouched."""
        self.db.execute("BEGIN IMMEDIATE")
        try:
            if self.fencing_epoch is not None:
                claim_epoch_in_txn(self.db,self.fencing_epoch,self.fencing_owner,self.fencing_boot)
            result=fn()
            if isinstance(result,dict) and result.get("reason")=="insufficient_bars":
                self.db.execute("ROLLBACK"); return result
            if before_commit_hook is not None:
                before_commit_hook()
            if self.fencing_epoch is not None:
                from lease_fencing import WriteLease, LeaseRefused
                lease=WriteLease(self.root,owner_instance_id=self.fencing_owner)
                lease.boot_id=self.fencing_boot; lease.epoch=self.fencing_epoch
                with lease.commit_guard():
                    self.db.execute("COMMIT")
            else:
                self.db.execute("COMMIT")
            return result
        except Exception:
            try: self.db.execute("ROLLBACK")
            except Exception: pass
            raise
    def tick(self,market,now=None,before_commit_hook=None):
        try:
            return self._guarded_write_txn(lambda: self._tick_txn(market,now),before_commit_hook)
        except Exception as e:
            from lease_fencing import LeaseRefused
            if isinstance(e,(FencingRefused,LeaseRefused)):
                return {"ok":False,"reason":f"fencing_refused_rolled_back_BLOCKED:{e}","fresh":False,"signal":""}
            raise
    def record_restart_event(self,now=None):
        now=now or time.time()
        def _w():
            self.event(now,{},0,0,0,0,"PROCESS_RESTART",f"worker start pid={os.getpid()}")
            return {"ok":True}
        return self._guarded_write_txn(_w)
