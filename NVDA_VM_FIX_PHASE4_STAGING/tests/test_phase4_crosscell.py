#!/usr/bin/env python3
"""Phase4 isolated validation. SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN.
Categories A offline / B same-cell dual-process only. This script CANNOT prove
two independent cells; C/D/E remain NOT VERIFIED unless external evidence with
different boot_ids sharing one volume is supplied. No broker, no formal DB.
"""
import concurrent.futures, hashlib, json, multiprocessing as mp, os, sqlite3, sys, tempfile, time, traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'supervisor'))
from lease_fencing import WriteLease, LeaseRefused, current_boot_id
from db_fencing import claim_epoch_in_txn, FencingRefused
N=100
RESULTS=[]
def ts(): return time.time()
def log(cat,name,i,ok,detail):
    rec={'ts_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'epoch_ts':ts(),'category':cat,'scenario':name,'iteration':i,'ok':bool(ok),'detail':str(detail)[:500]}
    RESULTS.append(rec); print(json.dumps(rec,ensure_ascii=False),flush=True); return ok
def lease(root,boot,owner,ttl=10):
    x=WriteLease(root,ttl=ttl,owner_instance_id=owner); x.boot_id=boot; return x
def read_lease(root):
    p=Path(root)/'audit_logs/write_lease.json'
    return json.loads(p.read_text()) if p.exists() else None

def _acquire_worker(root,boot,owner,barrier,q):
    try:
        barrier.wait(timeout=10); x=lease(root,boot,owner,ttl=30); e=x.acquire(); q.put(('ok',e,owner,boot,ts()))
    except Exception as e: q.put(('refused',type(e).__name__,str(e),owner,ts()))

def scenario_counts():
    counts={}
    for r in RESULTS:
        k=(r['category'],r['scenario']); c=counts.setdefault(k,{'success':0,'failure':0,'exception':0})
        c['success' if r['ok'] else 'failure']+=1
    return counts

def lease_tests():
    # S1 simultaneous acquire, simulated different boot_ids, same cell processes
    for i in range(N):
        with tempfile.TemporaryDirectory(prefix='p4lease-') as d:
            ctx=mp.get_context('fork'); bar=ctx.Barrier(2); q=ctx.Queue()
            ps=[ctx.Process(target=_acquire_worker,args=(d,f'boot-{s}',f'owner-{s}',bar,q)) for s in ('A','B')]
            [p.start() for p in ps]; outs=[q.get(timeout=15) for _ in ps]; [p.join(15) for p in ps]
            cur=read_lease(d); ok=sum(o[0]=='ok' for o in outs)==1 and cur and cur['epoch']==1
            log('B_same_cell_dual_process','S1_simultaneous_acquire_single_owner',i,ok,outs)
    # S2-S8 deterministic invariants, 100 each; simulated boot ids only
    for i in range(N):
        with tempfile.TemporaryDirectory(prefix='p4lease-') as d:
            now=1000000.0+i; a=lease(d,'boot-A','owner-A',ttl=10); ea=a.acquire(now=now)
            b=lease(d,'boot-B','owner-B',ttl=10); b.epoch=ea
            try: b.heartbeat(now=now+1); ok=False; detail='foreign heartbeat accepted'
            except LeaseRefused as e: ok=read_lease(d)['epoch']==ea; detail=e
            log('A_offline','S2_dual_heartbeat_foreign_refused',i,ok,detail)
    for i in range(N):
        with tempfile.TemporaryDirectory(prefix='p4lease-') as d:
            now=1100000.0+i; a=lease(d,'boot-A','owner-A',ttl=10); ea=a.acquire(now=now); errs=[]
            for boot,owner in [('boot-B','owner-B'),('boot-A','owner-A2')]:
                b=lease(d,boot,owner,ttl=10)
                try: b.acquire(now=now+1); errs.append('accepted')
                except LeaseRefused as e: errs.append(str(e)[:80])
            log('A_offline','S3_live_lease_no_unconditional_takeover',i,read_lease(d)['epoch']==ea and len(errs)==2,errs)
    for i in range(N):
        with tempfile.TemporaryDirectory(prefix='p4lease-') as d:
            now=1200000.0+i; a=lease(d,'boot-A','owner-A',ttl=10); ea=a.acquire(now=now)
            # expiry path (A disappeared) and release path alternate
            if i%2==0: take_now=now+11
            else: a.release(); take_now=now+1
            b=lease(d,'boot-B','owner-B',ttl=10); eb=b.acquire(now=take_now)
            log('A_offline','S4_takeover_after_release_or_expiry',i,eb==ea+1,f'ea={ea} eb={eb} mode={"expiry" if i%2==0 else "release"}')
    for i in range(N):
        with tempfile.TemporaryDirectory(prefix='p4lease-') as d:
            now=1300000.0+i; a=lease(d,'boot-A','owner-A',ttl=10); ea=a.acquire(now=now)
            b=lease(d,'boot-B','owner-B',ttl=10); eb=b.acquire(now=now+11)
            old_ok=a.check_fencing(ea,a.owner_instance_id,a.boot_id)
            try: a.heartbeat(now=now+12); hb='accepted'
            except LeaseRefused as e: hb=str(e)[:100]
            log('A_offline','S5_old_epoch_invalid_after_takeover',i,(not old_ok) and hb!='accepted' and read_lease(d)['epoch']==eb,hb)
    for i in range(N):
        with tempfile.TemporaryDirectory(prefix='p4lease-') as d:
            now=1400000.0+i; a=lease(d,'boot-A','owner-A',ttl=10); a.acquire(now=now)
            b=lease(d,'boot-B','owner-B',ttl=10); eb=b.acquire(now=now+11); before=read_lease(d)
            try: a.heartbeat(now=now+5)  # delayed/stale timestamp attempt after takeover
            except LeaseRefused: pass
            after=read_lease(d)
            log('A_offline','S6_delayed_old_heartbeat_no_overwrite',i,after['epoch']==eb and after['owner_instance_id']==before['owner_instance_id'],after)
    for i in range(N):
        with tempfile.TemporaryDirectory(prefix='p4lease-') as d:
            p=Path(d)/'audit_logs'; p.mkdir(parents=True); (p/'write_lease.json').write_text('{corrupt')
            x=lease(d,'boot-B','owner-B')
            try: x.acquire(); ok=False; detail='corrupt accepted'
            except LeaseRefused as e: ok='stay_BLOCKED' in str(e); detail=e
            log('A_offline','S7_corrupt_lease_refused_BLOCKED',i,ok,detail)
    # crash child: acquire then SIGKILL itself; live lease refuses, expiry allows
    for i in range(N):
        with tempfile.TemporaryDirectory(prefix='p4lease-') as d:
            ctx=mp.get_context('fork')
            def child(root):
                x=lease(root,'boot-A','owner-A',ttl=2); x.acquire(); os.kill(os.getpid(),9)
            p=ctx.Process(target=child,args=(d,)); p.start(); p.join(10)
            cur=read_lease(d); b=lease(d,'boot-B','owner-B',ttl=10)
            try: b.acquire(); immediate='accepted'
            except LeaseRefused: immediate='refused'
            eb=b.acquire(now=time.time()+3)
            log('B_same_cell_dual_process','S7b_crash_sigkill_lease_expiry_takeover',i,p.exitcode==-9 and immediate=='refused' and eb==cur['epoch']+1,f'exit={p.exitcode} immediate={immediate} eb={eb}')
    for i in range(N):
        with tempfile.TemporaryDirectory(prefix='p4lease-') as d:
            now=1500000.0+i; epochs=[]; owners=[]
            for s in range(5):
                x=lease(d,f'boot-{s}',f'owner-{s}',ttl=10); e=x.acquire(now=now+s*11); epochs.append(e); owners.append(read_lease(d)['owner_instance_id'])
            log('A_offline','S8_epoch_monotonic_no_rollback_single_owner',i,epochs==[1,2,3,4,5] and len(set(owners))==5,f'epochs={epochs}')
    # S9 heartbeat vs acquire race after expiry: threads, same cell
    for i in range(N):
        with tempfile.TemporaryDirectory(prefix='p4lease-') as d:
            now=time.time(); a=lease(d,'boot-A','owner-A',ttl=0.05); ea=a.acquire(now=now); time.sleep(0.06)
            b=lease(d,'boot-B','owner-B',ttl=10)
            def hb():
                try: return ('hb_ok',a.heartbeat())
                except Exception as e: return ('hb_refused',str(e)[:80])
            def acq():
                try: return ('acq_ok',b.acquire())
                except Exception as e: return ('acq_refused',str(e)[:80])
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
                outs=list(ex.map(lambda f:f(),[hb,acq]))
            cur=read_lease(d)
            # expired heartbeat must never renew; B must end sole owner epoch2
            ok=cur['epoch']==2 and cur['owner_instance_id']=='owner-B' and any(o[0]=='acq_ok' for o in outs)
            log('B_same_cell_dual_process','S9_heartbeat_acquire_race',i,ok,outs)

def make_db(path,journal='delete'):
    db=sqlite3.connect(path,timeout=5); db.isolation_level=None
    mode=db.execute(f'PRAGMA journal_mode={journal}').fetchone()[0]
    db.execute('PRAGMA synchronous=FULL')
    db.executescript('CREATE TABLE state(k TEXT PRIMARY KEY,v TEXT);CREATE TABLE account(id INTEGER PRIMARY KEY,initial REAL,cash REAL);CREATE TABLE trades(id TEXT PRIMARY KEY,ts REAL,pnl REAL);INSERT INTO account VALUES(1,20000,20000);')
    return db,mode

def sqlite_tests():
    versions=['V36','V361','V362','V37A']
    # 25 iterations x 4 DB =100 fencing cases; each has timestamps
    for i in range(25):
        for v in versions:
            with tempfile.TemporaryDirectory(prefix='p4db-') as d:
                path=str(Path(d)/f'{v}.db'); journal='WAL' if i%2 else 'delete'
                db,mode=make_db(path,journal); t0=ts()
                db.execute('BEGIN IMMEDIATE'); claim_epoch_in_txn(db,1,'owner-A','boot-A',now=t0)
                db.execute('INSERT INTO trades VALUES(?,?,?)',(f'{v}-old',t0,1.0)); db.execute('COMMIT'); t_commit=ts()
                # B takeover epoch2
                db.execute('BEGIN IMMEDIATE'); t_b=ts(); claim_epoch_in_txn(db,2,'owner-B','boot-B',now=t_b)
                db.execute('INSERT INTO trades VALUES(?,?,?)',(f'{v}-new',t_b,2.0)); db.execute('COMMIT')
                # A old epoch attempt
                db.execute('BEGIN IMMEDIATE'); t_old=ts(); refused=False
                try:
                    claim_epoch_in_txn(db,1,'owner-A','boot-A',now=t_old)
                    db.execute('INSERT INTO trades VALUES(?,?,?)',(f'{v}-stale',t_old,9.0)); db.execute('COMMIT')
                except FencingRefused:
                    refused=True; db.execute('ROLLBACK')
                rows=[r[0] for r in db.execute('SELECT id FROM trades ORDER BY id')]
                integrity=db.execute('PRAGMA integrity_check').fetchone()[0]
                ck=db.execute('PRAGMA wal_checkpoint(TRUNCATE)').fetchone() if journal=='WAL' else None
                db.close()
                ok=refused and rows==[f'{v}-new',f'{v}-old'] and integrity=='ok'
                log('A_offline',f'SQLite_fencing_{v}',i,ok,f'journal={mode} t_begin={t0} t_commit={t_commit} t_takeover={t_b} t_old_attempt={t_old} rows={rows} integrity={integrity} checkpoint={ck}')
    # A transaction open, B takeover attempt blocked by SQLite lock same-cell; then A rollback, B commits
    for i in range(N):
        with tempfile.TemporaryDirectory(prefix='p4db-') as d:
            path=str(Path(d)/'race.db'); a,mode=make_db(path,'WAL' if i%2 else 'delete')
            a.execute('BEGIN IMMEDIATE'); t0=ts(); claim_epoch_in_txn(a,1,'owner-A','boot-A',now=t0)
            a.execute("INSERT INTO trades VALUES('pending',?,1)",(t0,))
            b=sqlite3.connect(path,timeout=0.2); b.isolation_level=None; blocked=False; t_b=ts()
            try:
                b.execute('BEGIN IMMEDIATE'); claim_epoch_in_txn(b,2,'owner-B','boot-B',now=t_b); b.execute('COMMIT')
            except sqlite3.OperationalError as e:
                blocked='locked' in str(e).lower()
                try:b.execute('ROLLBACK')
                except Exception:pass
            a.execute('ROLLBACK'); t_rb=ts()
            b.execute('BEGIN IMMEDIATE'); claim_epoch_in_txn(b,2,'owner-B','boot-B',now=ts())
            b.execute("INSERT INTO trades VALUES('new-owner',?,2)",(ts(),)); b.execute('COMMIT')
            rows=[r[0] for r in b.execute('SELECT id FROM trades')]; integrity=b.execute('PRAGMA integrity_check').fetchone()[0]
            a.close(); b.close()
            log('B_same_cell_dual_process','SQLite_open_txn_blocks_takeover_then_new_owner',i,blocked and rows==['new-owner'] and integrity=='ok',f'journal={mode} t_begin={t0} t_b_attempt={t_b} t_rollback={t_rb} rows={rows} integrity={integrity}')
    # crash mid-transaction SIGKILL, integrity + no half row; duplicate PK
    for i in range(N):
        with tempfile.TemporaryDirectory(prefix='p4db-') as d:
            path=str(Path(d)/'crash.db'); db,mode=make_db(path,'WAL' if i%2 else 'delete')
            db.execute("INSERT INTO trades VALUES('committed',1,1)"); db.close()
            ctx=mp.get_context('fork')
            def child(p):
                c=sqlite3.connect(p,timeout=5); c.isolation_level=None; c.execute('BEGIN IMMEDIATE')
                c.execute("INSERT INTO trades VALUES('half',2,2)"); os.kill(os.getpid(),9)
            p=ctx.Process(target=child,args=(path,)); p.start(); p.join(10)
            db=sqlite3.connect(path,timeout=5); integrity=db.execute('PRAGMA integrity_check').fetchone()[0]
            rows=[r[0] for r in db.execute('SELECT id FROM trades ORDER BY id')]
            dup=False
            try: db.execute("INSERT INTO trades VALUES('committed',3,3)")
            except sqlite3.IntegrityError: dup=True
            journal_files=sorted(x.name for x in Path(d).iterdir())
            db.close()
            log('B_same_cell_dual_process','SQLite_crash_mid_txn_no_half_commit',i,p.exitcode==-9 and integrity=='ok' and rows==['committed'] and dup,f'journal={mode} exit={p.exitcode} rows={rows} integrity={integrity} files={journal_files}')

def storage_tests():
    # same-cell flock/rename/fsync only; explicitly not cross-cell proof
    for i in range(N):
        with tempfile.TemporaryDirectory(prefix='p4store-') as d:
            ctx=mp.get_context('fork'); q=ctx.Queue()
            def holder(root,q):
                import fcntl
                with open(Path(root)/'lock','a+') as f:
                    fcntl.flock(f,fcntl.LOCK_EX); q.put('held'); time.sleep(0.05)
            p=ctx.Process(target=holder,args=(d,q)); p.start(); held=q.get(timeout=5)
            import fcntl; blocked=False
            with open(Path(d)/'lock','a+') as f:
                try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
                except BlockingIOError: blocked=True
            p.join(5)
            tmp=Path(d)/'x.tmp'; final=Path(d)/'x.json'; tmp.write_text('{"v":1}')
            with open(tmp,'r+') as f: os.fsync(f.fileno())
            os.replace(tmp,final); dfd=os.open(d,os.O_DIRECTORY); os.fsync(dfd); os.close(dfd)
            ok=held=='held' and blocked and json.loads(final.read_text())['v']==1
            log('B_same_cell_dual_process','storage_flock_rename_fsync_same_cell',i,ok,f'boot_id={current_boot_id()} blocked={blocked}')

def main():
    print(json.dumps({'event':'phase4_start','ts_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'boot_id':current_boot_id(),'hostname':os.uname().nodename,'safety_gate':'BLOCKED','broker_orders':'FORBIDDEN','categories':'A/B only in this script; C/D/E NOT VERIFIED without two independent cells'}),flush=True)
    lease_tests(); sqlite_tests(); storage_tests()
    counts=scenario_counts(); summary={'counts':{f'{k[0]}|{k[1]}':v for k,v in sorted(counts.items())},'total':len(RESULTS),'failures':sum(not r['ok'] for r in RESULTS)}
    print('SUMMARY_JSON='+json.dumps(summary,sort_keys=True),flush=True)
    return 0 if summary['failures']==0 else 1
if __name__=='__main__':
    try: raise SystemExit(main())
    except Exception:
        traceback.print_exc(); raise SystemExit(2)
