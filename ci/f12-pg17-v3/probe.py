"""PG17.12 primary/physical standby/consumer; isolated LocalService, same staged DLL."""
import hashlib,json,os,re,secrets,socket,subprocess,sys,time
from pathlib import Path
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B))
from rules import lsn,need,row_text,validate
W=B/'work';PG=B/'pgsql/bin'
pin=json.loads((B/'pin.json').read_text())
nodes={};phase='TOKEN';codes=[]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def cmd(exe,args,timeout=18,allow=False):
    r=subprocess.run([str(exe),*map(str,args)],cwd=W,env=ENV,timeout=timeout,capture_output=True,text=True,encoding='utf-8',errors='replace')
    if r.returncode and not allow:
        codes.extend(re.findall(r'^ERROR:\s+([0-9A-Z]{5}):',r.stderr,re.M)[-2:])
        raise RuntimeError('NATIVE_EXIT_'+str(r.returncode))
    return r
def tool(exe,args,timeout=18,allow=False):
    return cmd(PG/(exe+'.exe'),args,timeout,allow)
def attest(pid=0):
    args=['-NoProfile','-NonInteractive','-File',B/'attest.ps1','-ExpectedDll',B/'pgsql/lib/pg_failover_slots.dll','-OwnedPid',pid]
    pwsh=(B/'pwsh.txt').read_text().strip()
    t=json.loads(cmd(pwsh,args,23).stdout)
    need(t['localServiceNonElevated'] is True and t['sid']=='S-1-5-19','TOKEN')
    return t
def wait(q, label,seconds=32):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        v=q()
        if v:return v
        time.sleep(.45)
    raise RuntimeError(label)
def q(n,s,maxsec=12):
    p=nodes[n]['port']
    a=['-X','-qAt','-w','-v','ON_ERROR_STOP=1','-v','VERBOSITY=verbose','-h','127.0.0.1','-p',p,'-U','s14_admin','-d','postgres','-c',s]
    return tool('psql',a,maxsec).stdout.strip()
def dsn(n,app):
    return f"hostaddr=127.0.0.1 port={nodes[n]['port']} user=s14_admin dbname=postgres application_name={app} sslmode=disable passfile={PASS.as_posix()} connect_timeout=4"
def make_nodes():
    socks=[]
    try:
        for n in ('primary','standby','consumer'):
            x=socket.socket(socket.AF_INET,socket.SOCK_STREAM);socks.append(x);x.bind(('127.0.0.1',0))
            nodes[n]={'data':W/n,'port':x.getsockname()[1],'proc':None,'normalStop':False,'pidGone':False}
        need(all(v['port']>=1024 for v in nodes.values()),'EPHEMERAL_PORTS')
    finally:
        for x in socks:x.close()
def append_config(n,s):
    d=nodes[n]['data']
    with (d/'postgresql.conf').open('a',encoding='utf-8',newline='\n') as f:f.write('\n'+s+'\n')
def common(n):
    return f"port = {nodes[n]['port']}\nlisten_addresses = '127.0.0.1'\nunix_socket_directories = ''\nwal_level = logical\nmax_wal_senders = 8\nmax_replication_slots = 8\nautovacuum = off\nsync_replication_slots = off\nsynchronized_standby_slots = ''\n"
def init(n):
    tool('initdb',['-D',nodes[n]['data'],'-U','s14_admin','--auth=scram-sha-256','--pwfile='+str(PW),'--encoding=UTF8','--no-locale'],55)
def start(n,should_preload):
    x=nodes[n];d=x['data']
    x.update(normalStop=False,pidGone=False)
    with (W/(n+'.out')).open('wb') as out,(W/(n+'.err')).open('wb') as err:
        x['proc']=subprocess.Popen([str(PG/'postgres.exe'),'-D',str(d)],cwd=W,env=ENV,stdout=out,stderr=err)
    p=x['proc']
    def ready():
        need(p.poll() is None,'POSTMASTER_EXITED')
        return tool('pg_isready',['-q','-p',x['port'],'-h','127.0.0.1','-t','1'],4,True).returncode==0
    wait(ready,'READY_TIMEOUT',26)
    own=(d/'postmaster.pid').read_text().splitlines()
    need(len(own)>=4 and int(own[0])==p.pid and int(own[3])==x['port'] and
         Path(q(n,'SHOW data_directory')).resolve()==d.resolve() and q(n,'SHOW server_version_num')=='170012','WRONG_OWNED_POSTMASTER')
    t=attest(p.pid)
    need(t['moduleSha256']==(pin['museKnownPhysicalOriginalMemberSHA256'] if should_preload else None),'STAGED_MODULE_MISMATCH')
    stage=json.loads((B/'staged.json').read_text())
    if should_preload:
        need(Path(t['modulePath']).resolve()==(B/'pgsql/lib/pg_failover_slots.dll').resolve() and
             t['libpqSha256']==stage['sdkLibpqDetails']['sha256'] and Path(t['libpqPath']).resolve()==(PG/'libpq.dll').resolve(),'PRELOAD_AND_LIBPQ_ORIGIN')
    locale=json.loads(q(n,"SELECT json_build_object('encoding',pg_encoding_to_char(encoding),'collate',datcollate,'ctype',datctype,'version',current_setting('server_version_num'),'postmasterStart',pg_postmaster_start_time()::text) FROM pg_database WHERE datname=current_database()"))
    need(locale['encoding']=='UTF8' and locale['collate']==locale['ctype']=='C' and locale['version']=='170012','EXACT_SERVER_LOCALE')
    x.update(ownedPid=p.pid,moduleSha=t['moduleSha256'],modulePath=t['modulePath'],libpqSha=t['libpqSha256'],libpqPath=t['libpqPath'],nonElevated=True,sid=t['sid'],systemId=q(n,"SELECT system_identifier::text FROM pg_control_system()"),**locale)
def stop(n):
    x=nodes[n];p=x.get('proc');d=x['data'];pf=d/'postmaster.pid'
    if p is None:return
    if x['normalStop']:return
    if p.poll() is not None:return
    # No host-global operations and never stop something selected by port alone.
    if not pf.exists() or int(pf.read_text().splitlines()[0])!=p.pid:return
    att=attest(p.pid)
    need(att['localServiceNonElevated'] and att['pid']==p.pid,'STOP_OWNERSHIP')
    rc=tool('pg_ctl',['-D',d,'-m','fast','-w','-t','20','stop'],26,True)
    if rc.returncode==0:
        try:p.wait(timeout=10)
        except subprocess.TimeoutExpired:return
        x['pidGone']=p.poll()==0 and not pf.exists()
        x['normalStop']=x['pidGone']
def rows(n):
    return q(n,"SELECT coalesce(string_agg(id||':'||tag,',' ORDER BY id),'') FROM scope14_items")
def add(n,low,high):
    q(n,f"INSERT INTO scope14_items SELECT i,'c14_'||lpad(i::text,2,'0') FROM generate_series({low},{high}) i")
def snapshot(n):
    s=q(n,"SELECT plugin||'|'||database||'|'||active::text||'|'||coalesce(confirmed_flush_lsn::text,'')||'|'||failover::text||'|'||synced::text FROM pg_replication_slots WHERE slot_type='logical' AND slot_name='central14_logical'")
    if not s:return None
    p,d,a,f,fo,sy=s.split('|')
    need(p=='pgoutput' and d=='postgres','SLOT_PLUGIN_DB_MISMATCH')
    # The pinned source creates ordinary slots (both flags false) on PG>=17.
    need(fo==sy=='false','CORE_NATIVE_SLOT_MODE')
    return a,f

# The initial extension worker may reserve a local restart LSN/catalog xmin ahead
# of the publisher. Keep the owned subscriber advancing with real row traffic
# before freezing; never create/advance/reset a slot to satisfy the test.
samples=[]
last_sample=0.0
def slot_detail(n):
    raw=q(n,"SELECT json_build_object('plugin',plugin,'database',database,'active',active,'temporary',temporary,'confirmed',confirmed_flush_lsn::text,'restart',restart_lsn::text,'xmin',catalog_xmin::text,'failover',failover,'synced',synced) FROM pg_replication_slots WHERE slot_type='logical' AND slot_name='central14_logical'")
    if not raw:return None
    d=json.loads(raw)
    need(d['plugin']=='pgoutput' and d['database']=='postgres' and d['failover'] is False and d['synced'] is False and d['temporary'] is False,'CORE_NATIVE_SLOT_MODE')
    need(type(d['active']) is bool and all(d[k] is None or re.fullmatch('[0-9A-F]{1,8}/[0-9A-F]{1,8}',d[k]) for k in ('confirmed','restart')) and (d['xmin'] is None or re.fullmatch('[0-9]{1,10}',d['xmin'])),'SLOT_DETAIL_FORMAT')
    return d
def sync_evidence(stage,p,s,replay):
    # ASCII, bounded and typed; no PostgreSQL stderr, command line, DSN or credentials.
    global last_sample
    now=time.monotonic()
    if samples and now-last_sample<3 and samples[-1].startswith(stage+' '):return
    last_sample=now
    def slot(d):return ('A' if d['active'] else 'I')+','+','.join((d[k] or 'NA') for k in ('restart','confirmed','xmin')) if d else 'N,NA,NA,NA'
    tail=b''; log=W/'standby.err'
    if log.exists():
        with log.open('rb') as f:
            f.seek(max(0,log.stat().st_size-65536));tail=f.read(65536)
    catchup='WAIT' if b'waiting for remote slot central14_logical lsn' in tail else 'NO_WAIT_OBSERVED'
    need(stage in ('BOOTSTRAP','PRECUTOVER','CUTOVER') and (not replay or re.fullmatch('[0-9A-F]{1,8}/[0-9A-F]{1,8}',replay)),'SYNC_EVIDENCE_FORMAT')
    samples.append(f"{stage} P={slot(p)} S={slot(s)} R={replay or 'NA'} W={catchup}")
    if len(samples)>24:del samples[:-24]
    (W/'sync-evidence.txt').write_text('\n'.join(samples)+'\n',encoding='ascii')
def observed_live_sync(expected_count,minimum,stage,seconds,original_sub,strict_advance=False):
    expected=row_text(expected_count);end=time.monotonic()+seconds;next_update=time.monotonic()+3;updates=0
    witness=q('primary','SELECT pg_current_wal_flush_lsn()');need(lsn(witness)>0,'LIVE_WITNESS_LSN')
    while time.monotonic()<end:
        # The real consumer stays on the original OID and slot throughout catch-up.
        need(subid()==original_sub and q('consumer',"SELECT subenabled FROM pg_subscription WHERE subname='central14_sub'")=='t','LIVE_SUBSCRIPTION_IDENTITY')
        p=slot_detail('primary');s=slot_detail('standby');replay=q('standby','SELECT pg_last_wal_replay_lsn()')
        sync_evidence(stage,p,s,replay)
        exact=rows('consumer')==expected
        if exact and p and s and p['active'] and not s['active'] and p['confirmed'] and s['confirmed'] and replay and (lsn(p['confirmed'])>lsn(minimum) if strict_advance else lsn(p['confirmed'])>=lsn(minimum)) and lsn(p['confirmed'])>=lsn(witness)>0 and lsn(s['confirmed'])>=lsn(p['confirmed']) and lsn(replay)>=lsn(p['confirmed']):
            return {'rows':expected,'subscription':original_sub,'enabled':True,'primaryActive':True,'standbyInactive':True,'primaryConfirmed':p['confirmed'],'standbyConfirmed':s['confirmed'],'replay':replay,'witness':witness,'ownedUpdates':updates}
        # At most four explicit running-xacts WAL snapshots plus normal, idempotent
        # committed updates drive the existing consumer. No slot-position API.
        if exact and updates<4 and time.monotonic()>=next_update:
            logged=q('primary','SELECT pg_catalog.pg_log_standby_snapshot()');need(lsn(logged)>0,'LIVE_SNAPSHOT_LSN')
            changed=q('primary',f"UPDATE scope14_items SET tag=tag WHERE id={expected_count} RETURNING id::text||':'||tag")
            need(changed==f'{expected_count}:c14_{expected_count:02d}','LIVE_UPDATE_ROW')
            witness=q('primary','SELECT pg_current_wal_flush_lsn()');need(lsn(witness)>=lsn(logged)>0,'LIVE_WITNESS_LSN')
            updates+=1;next_update=time.monotonic()+5
        time.sleep(.45)
    raise RuntimeError('EXTENSION_CONTROL_POSITIVE_TIMEOUT' if stage=='BOOTSTRAP' else 'LIVE_PRECUTOVER_SYNC_TIMEOUT')
def native_off(n):
    info=json.loads(q(n,"SELECT json_build_object('sync',current_setting('sync_replication_slots'),'synchronized',current_setting('synchronized_standby_slots'))"))
    need(info=={'sync':'off','synchronized':''},'CORE_GUCS')
    return info

def subid():
    r=json.loads(q('consumer',"SELECT json_build_object('oid',oid::text,'slot',subslotname,'nativeFailover',subfailover) FROM pg_subscription WHERE subname='central14_sub'"))
    need(re.fullmatch('[1-9][0-9]{0,12}',r['oid']) is not None and r['slot']=='central14_logical' and r['nativeFailover'] is False,'SUBSCRIPTION_IDENTITY')
    return r

def runtime_versions():
    stage=json.loads((B/'staged.json').read_text())
    details=stage['sdkRuntimeDetails']; got={}
    for k in pin['sdkMetadata']['fullRuntimeAtoms']:
        p=B/'pgsql'/k; spec=details[k]
        need(p.is_file() and p.stat().st_size==spec['bytes'] and sha(p)==spec['sha256'],'LAUNCH_INPUT_BYTES')
        version=cmd(p,['--version'],18).stdout.strip()
        need(re.search(r'(?<![0-9])17\.12(?![.0-9])',version) is not None,'LAUNCH_VERSION_'+p.stem.upper())
        got[k]=version
    return got
def main():
    global phase,ENV,PASS,PW
    need(sys.platform=='win32','WINDOWS_ONLY')
    need(re.fullmatch('[A-Za-z]:/[A-Za-z0-9_/-]+',B.as_posix()) is not None,'UNSAFE_SCRATCH')
    ENV={k:v for k,v in os.environ.items() if k.upper() in ('SYSTEMROOT','WINDIR','SYSTEMDRIVE','COMSPEC','PATHEXT','USERPROFILE','HOMEDRIVE','HOMEPATH')}
    ENV['PATH']=str(PG)+os.pathsep+str(Path(ENV.get('SYSTEMROOT',r'C:\Windows'))/'System32')
    ENV.update(TEMP=str(W),TMP=str(W),PGCLIENTENCODING='UTF8',PGCONNECT_TIMEOUT='4',PGSSLMODE='disable')
    (W/'entered').write_text('1')
    shell=attest()
    phase="SDK_RUNTIME_VERSION"
    versions=runtime_versions()
    make_nodes()
    password=secrets.token_hex(30); PW=W/'initpass'
    PW.write_text(password+'\n',encoding='ascii')
    PASS=W/'scope14.pgp'
    PASS.write_text(''.join(f"127.0.0.1:{v['port']}:*:s14_admin:{password}\n" for v in nodes.values()),encoding='ascii')
    ENV['PGPASSFILE']=str(PASS); ENV.pop('PGPASSWORD',None); del password
    fact=None
    try:
        phase='INIT_PRIMARY_CONSUMER';init('primary');init('consumer');PW.unlink()
        primary_preload="shared_preload_libraries = 'pg_failover_slots'\npg_failover_slots.drop_extra_slots = false\npg_failover_slots.worker_nap_time = 1000\n"
        append_config('primary',common('primary')+primary_preload)
        append_config('consumer',common('consumer'))
        phase='START_PRIMARY_CONSUMER';start('primary',True);start('consumer',False)
        q('primary','CREATE TABLE scope14_items(id int PRIMARY KEY,tag text NOT NULL)')
        q('primary','CREATE PUBLICATION central14_pub FOR TABLE scope14_items')
        q('consumer','CREATE TABLE scope14_items(id int PRIMARY KEY,tag text NOT NULL)')
        old_t=int(q('primary','SELECT timeline_id FROM pg_control_checkpoint()'))
        q('primary',"SELECT slot_name FROM pg_create_physical_replication_slot('central14_physical',true)")
        phase='BASEBACKUP'
        tool('pg_basebackup',['-D',nodes['standby']['data'],'-d',dsn('primary','central14_basebackup'),'-X','stream','-S','central14_physical','-w','--checkpoint=fast'],78)
        (nodes['standby']['data']/'standby.signal').touch(exist_ok=False)
        # Negative: same physical standby, no extension preload and both native sync GUCs off.
        append_config('standby',common('standby')+
            "shared_preload_libraries = ''\nhot_standby_feedback = on\nwal_receiver_status_interval = 1s\n"+
            f"primary_conninfo = '{dsn('primary','central14_physical')}'\n"+
            "primary_slot_name = 'central14_physical'\n")
        phase='CONTROL_WITHOUT_EXTENSION';start('standby',False)
        need(q('standby','SELECT pg_is_in_recovery()')=='t' and nodes['standby']['systemId']==nodes['primary']['systemId']!=nodes['consumer']['systemId'],'PHYSICAL_IDENTITY')
        live=lambda:q('primary',"SELECT count(*) FROM pg_stat_replication WHERE application_name='central14_physical' AND state='streaming'")=='1'
        wait(live,'CONTROL_PHYSICAL_STREAM_TIMEOUT')
        for n in ('primary','standby','consumer'):native_off(n)
        q('consumer',f"CREATE SUBSCRIPTION central14_sub CONNECTION '{dsn('primary','central14_sub')}' PUBLICATION central14_pub WITH (copy_data=false,create_slot=true,enabled=false,failover=false,slot_name='central14_logical')")
        original_sub=subid()
        initial=wait(lambda:snapshot('primary'),'CONTROL_PRIMARY_SLOT')
        need(initial[0]=='false' and initial[1],'CONTROL_PRIMARY_INACTIVE')
        control_barrier=q('primary','SELECT pg_current_wal_lsn()')
        def replayed():
            point=q('standby','SELECT pg_last_wal_replay_lsn()')
            return point if point and lsn(point)>=lsn(control_barrier) else None
        replay0=wait(replayed,'CONTROL_REPLAY_TIMEOUT')
        need(q('standby','SHOW shared_preload_libraries')=='','CONTROL_SHARED_PRELOAD')
        begin=time.monotonic(); samples=0
        while time.monotonic()-begin < pin['coreDifference']['negativeWindowSeconds']:
            need(snapshot('standby') is None and live(),'CONTROL_UNEXPECTED_SYNC_OR_LOST_STREAM')
            samples+=1;time.sleep(.5)
        elapsed=int((time.monotonic()-begin)*1000)
        need(samples>=3 and snapshot('standby') is None and live(),'CONTROL_INCOMPLETE')
        old_node={k:nodes['standby'][k] for k in ('ownedPid','moduleSha','postmasterStart','systemId','port','version','encoding','collate','ctype')}
        old_node.update(negativeAbsentSamples=samples,windowMs=elapsed,primarySlotConfirmed=initial[1],replayedAt=replay0,barrier=control_barrier,nativeOff=native_off('standby'),
                        negativeSlotAbsent=True)
        stop('standby')
        need(nodes['standby']['normalStop'] and nodes['standby']['pidGone'],'CONTROL_STOP_INCOMPLETE')
        old_node.update(normalStop=True,pidGone=True)
        # Positive: no new basebackup, same standby and physical slot, same publisher slot/OID.
        phase='ENABLE_EXTENSION_SAME_STANDBY'
        append_config('standby',"shared_preload_libraries = 'pg_failover_slots'\n"+
            f"pg_failover_slots.primary_dsn = '{dsn('primary','central14_slot_sync')}'\n"+
            "pg_failover_slots.synchronize_slot_names = 'name:central14_logical'\n")
        start('standby',True)
        positive=native_off('standby');need(nodes['standby']['systemId']==old_node['systemId'] and nodes['standby']['port']==old_node['port'] and
             nodes['standby']['postmasterStart']!=old_node['postmasterStart'] and q('standby','SELECT pg_is_in_recovery()')=='t','CONTROL_TO_POSITIVE_IDENTITY')
        wait(live,'PHYSICAL_STREAM_TIMEOUT')
        need(q('standby','SHOW pg_failover_slots.synchronize_slot_names')=='name:central14_logical' and q('standby','SHOW pg_failover_slots.version')=='1.2.0','EXTENSION_WORKER_SETTINGS')
        # Keep the same subscription live while the new standby slot catches up.
        # Negative observations, same-standby identity and native-off checks precede this.
        need(subid()==original_sub,'BOOTSTRAP_SUBSCRIPTION_IDENTITY')
        q('consumer','ALTER SUBSCRIPTION central14_sub ENABLE')
        add('primary',1,1);add('primary',2,2)
        bootstrap=observed_live_sync(2,initial[1],'BOOTSTRAP',65,original_sub,strict_advance=True)
        first_sync=bootstrap['standbyConfirmed']
        worker_log=(W/'standby.err').read_text(encoding='utf-8',errors='replace')
        need('starting pg_failover_slots replica worker' in worker_log,'EXTENSION_WORKER_LOG')
        q('primary',"ALTER SYSTEM SET pg_failover_slots.standby_slot_names = 'central14_physical'")
        q('primary','SELECT pg_reload_conf()')
        wait(lambda:q('primary','SHOW pg_failover_slots.standby_slot_names')=='central14_physical','BARRIER_RELOAD_TIMEOUT')
        need(subid()==original_sub,'PRECOPY_SUBSCRIPTION_IDENTITY')
        phase='LOGICAL_SUBSCRIPTION'
        # Continue with the same consumer after the original physical-before-logical
        # barrier has been installed and read back, not merely during bootstrap.
        add('primary',3,6)
        before=wait(lambda: rows('consumer') if rows('consumer')==row_text(6) else None,'INITIAL_ROWS_TIMEOUT',45)
        phase='PRECUTOVER_LIVE_CATCHUP'
        prefreeze=observed_live_sync(6,bootstrap['primaryConfirmed'],'PRECUTOVER',32,original_sub)
        q('consumer','ALTER SUBSCRIPTION central14_sub DISABLE')
        need(subid()==original_sub,'FROZEN_SUBSCRIPTION_IDENTITY')
        phase='CUTOVER_LSN'
        def primary_ack():
            s=snapshot('primary')
            return s[1] if s and s[0]=='false' and s[1] else None
        barrier=wait(primary_ack,'PRIMARY_FLUSH_TIMEOUT',26)
        need(lsn(barrier)>=lsn(prefreeze['primaryConfirmed']),'CUTOVER_BARRIER_REGRESSED')
        def standby_ready():
            p=slot_detail('primary');s=slot_detail('standby')
            replay=q('standby','SELECT pg_last_wal_replay_lsn()')
            sync_evidence('CUTOVER',p,s,replay)
            return (replay,s['confirmed']) if s and not s['active'] and s['confirmed'] and replay and lsn(replay)>=lsn(barrier) and lsn(s['confirmed'])>=lsn(barrier) else None
        replay,standby_ack=wait(standby_ready,'STANDBY_SYNC_TIMEOUT',52)
        phase='STOP_OLD_PRIMARY'
        stop('primary');need(nodes['primary']['normalStop'] and nodes['primary']['pidGone'],'PRIMARY_NOT_FENCED')
        phase='PROMOTE_OWNED_STANDBY'
        tool('pg_ctl',['-D',nodes['standby']['data'],'promote','-w','-t','26'],33)
        need(q('standby','SELECT pg_is_in_recovery()')=='f' and q('standby',"SELECT system_identifier::text FROM pg_control_system()")==nodes['primary']['systemId'],'PROMOTION_IDENTITY')
        q('standby','CHECKPOINT')
        new_t=int(q('standby','SELECT timeline_id FROM pg_control_checkpoint()'))
        carried=snapshot('standby')
        need(carried and carried[0]=='false' and lsn(carried[1])>=lsn(barrier),'CARRIED_SLOT_MISSING')
        phase='RESUME_SAME_SUBSCRIPTION'
        q('consumer',f"ALTER SUBSCRIPTION central14_sub CONNECTION '{dsn('standby','central14_sub')}'")
        resumed_sub=subid()
        need(resumed_sub==original_sub,'SAME_OID_AND_SLOT_REQUIRED')
        q('consumer','ALTER SUBSCRIPTION central14_sub ENABLE')
        add('standby',7,9)
        after=wait(lambda: rows('consumer') if rows('consumer')==row_text(9) else None,'RESUMED_ROWS_TIMEOUT',43)
        newrows=rows('standby')
        after_sub=subid();need(after_sub==original_sub,'SUB_OID_CHANGED_AFTER_RESUME')
        final_mode=native_off('standby');need(native_off('consumer')==final_mode,'CONSUMER_CORE_GUCS_CHANGED')
        q('consumer','DROP SUBSCRIPTION central14_sub')
        need(q('consumer',"SELECT count(*) FROM pg_subscription WHERE subname='central14_sub'")=='0' and snapshot('standby') is None,'OWNED_SUB_CLEANUP')
        fact={'nodes':nodes,'shellNonElevated':shell['localServiceNonElevated'],'pg17Only':True,'runtimeToolVersions':versions,'negativeControl':old_node,'positiveNativeSettings':positive,'firstSyncedFlushLSN':first_sync,'bootstrapLiveSync':bootstrap,'preFreezeLiveSync':prefreeze,'workerLogObserved':True,'sameSubscriptionBefore':original_sub,'sameSubscriptionBeforeEnable':resumed_sub,'sameSubscriptionAfterRows':after_sub,'promotedNativeSettings':final_mode,'primarySlotFailoverFalse':True,'promotedSlotSyncedFalse':True,'standbyWasInRecovery':True,
         'oldPrimaryStoppedBeforePromotion':True,'newPrimaryObserved':True,'oldTimeline':old_t,'newTimeline':new_t,
         'slot':'central14_logical','slotPlugin':'pgoutput','slotDatabase':'postgres','standbySlotInactive':True,
         'slotCarriedWithoutRecreate':True,'noReseed':True,'logicalAcknowledgedCutoverLSN':barrier,'standbyReplayLSN':replay,
         'standbySlotConfirmedFlushLSN':standby_ack,'postPromoteInactiveSlotFlushLSNBeforeResume':carried[1],'consumerBefore':before,'consumerAfter':after,'promotedAfter':newrows,
         'ownedSubscriptionRemoved':True,'ownedLogicalSlotRemoved':True,'productAcceptance':False}
    finally:
        for n in ('consumer','standby','primary'):
            try:stop(n)
            except Exception:codes.append('STOP_OWNERSHIP')
        PW.unlink(missing_ok=True);PASS.unlink(missing_ok=True)
    phase='VERIFY_FACTS_AND_STOP'
    need(fact is not None,'NO_FACTS')
    for n in fact['nodes'].values():n.pop('proc');n.pop('data')
    validate(fact,pin['museKnownPhysicalOriginalMemberSHA256'])
    t=W/'work-facts.tmp';t.write_text(json.dumps(fact,indent=2),encoding='utf-8');t.replace(W/'work-facts.json')
if __name__=='__main__':
    try:main()
    except BaseException as e:
        safe=str(e)
        code=safe if re.fullmatch('[A-Z0-9_-]{1,100}',safe) else ('TIMEOUT' if isinstance(e,subprocess.TimeoutExpired) else 'CHECK_FAILED')
        (W/'failure.txt').write_text(phase+' '+code+(' '+':'.join(codes[-4:]) if codes else ''),encoding='ascii')
        sys.exit(1)
