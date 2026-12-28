import os,sqlite3,subprocess,time,json,pathlib
root=pathlib.Path.home()/'workspace/NVDA_VM_FIX_PHASE4_STAGING'
def run(cmd):
 print('$',' '.join(cmd),flush=True)
 r=subprocess.run(cmd,text=True,capture_output=True)
 print(r.stdout,end=''); print(r.stderr,end=''); print('EXIT=',r.returncode)
print('ts_utc',time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()))
print('boot_id',pathlib.Path('/proc/sys/kernel/random/boot_id').read_text().strip())
for cmd in [['hostname'],['uname','-a'],['df','-T',str(root)],['findmnt','-no','SOURCE,FSTYPE,OPTIONS','/home/hatch'],['stat','-f','-c','type=%T bsize=%s blocks=%b files=%c',str(root)],['lsblk','-o','NAME,TYPE,FSTYPE,UUID,MOUNTPOINTS'],['cat','/proc/mounts']]:
 run(cmd)
# four persistent test DBs integrity before/after a fencing write
for v,amt in [('V36',20000),('V361',20000),('V362',20000),('V37A',18000)]:
 d=root/'test_dbs'/v; d.mkdir(parents=True,exist_ok=True); p=d/'db.sqlite'
 if p.exists(): p.unlink()
 for suf in ('-wal','-shm','-journal'):
  q=pathlib.Path(str(p)+suf)
  if q.exists(): q.unlink()
 db=sqlite3.connect(p); db.isolation_level=None
 print(v,'journal_mode=',db.execute('PRAGMA journal_mode=WAL').fetchone(),'synchronous=',db.execute('PRAGMA synchronous=FULL').fetchone(),'integrity_before=',db.execute('PRAGMA integrity_check').fetchone())
 db.executescript(f"CREATE TABLE state(k TEXT PRIMARY KEY,v TEXT);CREATE TABLE account(id INTEGER PRIMARY KEY,initial REAL,cash REAL);CREATE TABLE trades(id TEXT PRIMARY KEY,ts REAL);INSERT INTO account VALUES(1,{amt},{amt});")
 db.execute('BEGIN IMMEDIATE'); db.execute("INSERT INTO state VALUES('fencing_epoch',?)",(json.dumps({'epoch':2,'owner_instance_id':'phase4-test','boot_id':'test','safety_gate':'BLOCKED'}),)); db.execute('COMMIT')
 print(v,'checkpoint=',db.execute('PRAGMA wal_checkpoint(TRUNCATE)').fetchone(),'integrity_after=',db.execute('PRAGMA integrity_check').fetchone(),'account=',db.execute('SELECT * FROM account').fetchall())
 db.close(); print(v,'files=',sorted(x.name for x in d.iterdir()))
