"""Shared constants/schema for Phase6 STAGING only. No broker code."""
import hashlib, json, sqlite3
from pathlib import Path
VERSIONS=("V36","V361","V362","V37A")
WORKER_TO_VERSION={f"worker-{v.lower()}":v for v in VERSIONS}
PROTOCOL_VERSION=1
MAX_MESSAGE_BYTES=65536
MESSAGE_TYPES={"TICK","QUERY_STATE","QUERY_REQUEST","PING"}
SCHEMA="""
CREATE TABLE account(id INTEGER PRIMARY KEY CHECK(id=1),initial REAL,cash REAL,realized REAL);
CREATE TABLE state(k TEXT PRIMARY KEY,v TEXT);
CREATE TABLE positions(id INTEGER PRIMARY KEY,entry_ts REAL,entry_price REAL,qty INTEGER,jpeak REAL,mfe REAL,mae REAL,status TEXT,buy_fee REAL);
CREATE TABLE sim_orders(id TEXT PRIMARY KEY,ts REAL,side TEXT,reason TEXT,signal_price REAL,status TEXT);
CREATE TABLE sim_fills(id TEXT PRIMARY KEY,order_id TEXT,ts REAL,side TEXT,price REAL,qty INTEGER,fee REAL,slippage_pct REAL,spread REAL,assumption TEXT);
CREATE TABLE trades(id INTEGER PRIMARY KEY,entry_ts REAL,exit_ts REAL,entry_price REAL,exit_price REAL,qty INTEGER,reason TEXT,pnl_net REAL,duration_min REAL,mfe REAL,mae REAL,post_1m REAL,post_3m REAL,post_5m REAL,post_10m REAL,post_15m REAL,pnl_gross REAL,fee_buy REAL,fee_sell REAL);
CREATE TABLE minute_records(minute TEXT PRIMARY KEY,ts REAL,o REAL,h REAL,l REAL,c REAL,v REAL,k REAL,d REAL,j REAL,prev_k REAL,prev_d REAL,golden INTEGER,death INTEGER,signal TEXT,signal_price REAL,reason TEXT,fill_price REAL,pos_qty INTEGER,pos_cost REAL,realized REAL,unrealized REAL,cash REAL,equity REAL,ret_pct REAL,market_ts REAL,source TEXT,continuity TEXT,received_ts REAL,data_quality TEXT);
CREATE TABLE equity_curve(ts REAL,equity REAL,cash REAL,unrealized REAL);
CREATE TABLE signal_events(event_id INTEGER PRIMARY KEY AUTOINCREMENT,version TEXT NOT NULL,event_timestamp REAL NOT NULL,market_timestamp REAL,price REAL,k REAL,d REAL,j REAL,event_type TEXT NOT NULL,reason TEXT,simulated_order_id TEXT,simulated_fill_id TEXT);
CREATE TABLE second_records(id INTEGER PRIMARY KEY AUTOINCREMENT,ts REAL NOT NULL,market_ts REAL,price REAL,k REAL,d REAL,j REAL,prev_k REAL,prev_d REAL,golden INTEGER,death INTEGER,signal TEXT,reason TEXT,fresh INTEGER,data_gap INTEGER,pos_qty INTEGER,cash REAL,equity REAL,continuity TEXT);
CREATE TABLE writer_requests(idempotency_key TEXT PRIMARY KEY,request_id TEXT NOT NULL,worker_id TEXT NOT NULL,version_id TEXT NOT NULL,event_sequence INTEGER NOT NULL,status TEXT NOT NULL,payload_hash TEXT NOT NULL,result_json TEXT,created_ts REAL NOT NULL,updated_ts REAL NOT NULL);
CREATE TABLE writer_audit(id INTEGER PRIMARY KEY AUTOINCREMENT,ts REAL NOT NULL,version_id TEXT,request_id TEXT,idempotency_key TEXT,action TEXT NOT NULL,detail TEXT);
CREATE TRIGGER signal_events_no_update BEFORE UPDATE ON signal_events BEGIN SELECT RAISE(ABORT,'append-only'); END;
CREATE TRIGGER signal_events_no_delete BEFORE DELETE ON signal_events BEGIN SELECT RAISE(ABORT,'append-only'); END;
CREATE TRIGGER second_records_no_update BEFORE UPDATE ON second_records BEGIN SELECT RAISE(ABORT,'append-only'); END;
CREATE TRIGGER second_records_no_delete BEFORE DELETE ON second_records BEGIN SELECT RAISE(ABORT,'append-only'); END;
"""
REQUIRED_TABLES={"account","state","positions","sim_orders","sim_fills","trades","minute_records","equity_curve","signal_events","second_records","writer_requests","writer_audit"}
def load_config(root,version):
    p=Path(root)/"config"/f"{version}.json"
    return json.loads(p.read_text())
def sha256_file(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): h.update(b)
    return h.hexdigest()
def init_test_db(path,config):
    """Explicit test-fixture creation only. Writer never calls this."""
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists(): raise FileExistsError(path)
    c=sqlite3.connect(path); c.executescript(SCHEMA)
    c.execute("INSERT INTO account VALUES(1,?,?,0)",(config["budget_usd"],config["budget_usd"]))
    c.commit(); c.close()
def init_test_dbs(root):
    root=Path(root)
    for v in VERSIONS:
        init_test_db(root/"test_dbs"/v/"db.sqlite",load_config(root,v))
