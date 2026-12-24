"""PG18.7 primary/physical standby/consumer; isolated LocalService, same staged DLL."""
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
    x=nodes[n];d=x['data'];x['normalStop']=x['pidGone']=False
    with (W/(n+'.out')).open('wb') as out,(W/(n+'.err')).open('wb') as err:
        x['proc']=subprocess.Popen([str(PG/'postgres.exe'),'-D',str(d)],cwd=W,env=ENV,stdout=out,stderr=err)
    p=x['proc']
    def ready():
        need(p.poll() is None,'POSTMASTER_EXITED')
        return tool('pg_isready',['-q','-p',x['port'],'-h','127.0.0.1','-t','1'],4,True).returncode==0
    wait(ready,'READY_TIMEOUT',26)
    own=(d/'postmaster.pid').read_text().splitlines()
    need(len(own)>=4 and int(own[0])==p.pid and int(own[3])==x['port'] and
         Path(q(n,'SHOW data_directory')).resolve()==d.resolve() and q(n,'SHOW server_version_num')=='180007','WRONG_OWNED_POSTMASTER')
    t=attest(p.pid)
    need(t['moduleSha256']==(pin['museKnownPhysicalOriginalMemberSHA256'] if should_preload else None),'STAGED_MODULE_MISMATCH')
    x.update(ownedPid=p.pid,moduleSha=t['moduleSha256'],nonElevated=True,sid=t['sid'],systemId=q(n,"SELECT system_identifier::text FROM pg_control_system()"),pgVersionNum=q(n,'SHOW server_version_num'),encoding=q(n,'SHOW server_encoding'),collation=q(n,'SELECT datcollate FROM pg_database WHERE datname=current_database()'),ctype=q(n,'SELECT datctype FROM pg_database WHERE datname=current_database()'))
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
    s=q(n,"SELECT plugin||'|'||database||'|'||active::text||'|'||coalesce(confirmed_flush_lsn::text,'') FROM pg_replication_slots WHERE slot_type='logical' AND slot_name='central14_logical'")
    if not s:return None
    p,d,a,f=s.split('|')
    need(p=='pgoutput' and d=='postgres','SLOT_PLUGIN_DB_MISMATCH')
    return a,f
def sync_observation(s,replay,barrier):
    # Strict existing predicate in standby_ready remains the only acceptance test.
    flag='ABSENT' if s is None else ('ACTIVE' if s[0]=='true' else 'INACTIVE' if s[0]=='false' else 'UNKNOWN')
    def numeric(x):
        return x if re.fullmatch(r'[0-9A-F]{1,8}/[0-9A-F]{1,8}',str(x)) else 'NA'
    return (flag,numeric(s[1] if s else None),numeric(replay),numeric(barrier))

def report_sync_timeout(count,first,last,counts):
    # No raw stderr, paths, DSN or credentials in exported diagnostics. PGDATA still disposed.
    try:
        def show_one(node,sql,pattern):
            try:
                v=q(node,sql,3)
                return v if re.fullmatch(pattern,v) else 'NA'
            except Exception:return 'NA'
        f='|'.join(first or ('NA',)*4); t='|'.join(last or ('NA',)*4)
        rec=show_one('primary',"SELECT coalesce(confirmed_flush_lsn::text,'NA')||'|'||coalesce(restart_lsn::text,'NA')||'|'||coalesce(catalog_xmin::text,'NA') FROM pg_replication_slots WHERE slot_name='central14_logical'",r'[0-9A-F/NA|]{5,48}')
        phys=show_one('primary',"SELECT count(*) FROM pg_stat_replication WHERE application_name='central14_physical' AND state='streaming'",r'[0-9]{1,2}')
        sl=show_one('standby',"SELECT coalesce(restart_lsn::text,'NA')||'|'||coalesce(catalog_xmin::text,'NA') FROM pg_replication_slots WHERE slot_name='central14_logical'",r'[0-9A-F/NA|]{3,37}')
        hist='|'.join(str(counts.get(k,0)) for k in ('ABSENT','ACTIVE','INACTIVE','UNKNOWN'))
        line=f'N={count} FIRST={f} LAST={t} FLAGS={hist} PRIMARY={rec} STREAM={phys} STANDBY={sl}'
        if re.fullmatch(r'[A-Z0-9=|/ ]{1,350}',line): (W/'sync-observation.txt').write_text(line,encoding='ascii')
    except Exception:pass # do not replace the original timeout

def subscription_enabled(expected):
    value=q('consumer',"SELECT subenabled::text FROM pg_subscription WHERE subname='central14_sub'")
    return value==('true' if expected else 'false')

def initial_slot_catchup(seconds):
    # Primary is writable and the *same* subscriber remains enabled here.
    # Never force slot advance/recreate/reseed. The extension owns safety decisions.
    begin=time.monotonic(); deadline=begin+seconds
    need(subscription_enabled(True),'CATCHUP_SUBSCRIPTION_DISABLED')
    active=wait(lambda: (s[1] if (s:=snapshot('primary')) and s[0]=='true' and s[1] else None),
                'CATCHUP_PRIMARY_NOT_ACTIVE', min(8,seconds))
    first=None;last=None;count=0;counts={};witness=None
    for round_no in range(1,5):
        if time.monotonic()>=deadline:break
        # Real running-xacts WAL snapshot, followed by an ordinary committed
        # published UPDATE (tag is unchanged, original rows remain identical).
        # Repeated transactions let logical decoding advance normal restart/xmin.
        need(subscription_enabled(True),'CATCHUP_SUBSCRIPTION_DISABLED')
        snap=q('primary','SELECT pg_log_standby_snapshot()')
        need(q('primary',"UPDATE scope14_items SET tag=tag WHERE id=6 RETURNING id::text||':'||tag")=='6:c14_06','CATCHUP_PUBLISHED_ROW')
        witness=q('primary','SELECT pg_current_wal_flush_lsn()')
        need(lsn(witness)>=lsn(snap) and lsn(witness)>lsn(active),'CATCHUP_WAL_DID_NOT_ADVANCE')
        # Keep the subscriber active and wait for genuine protocol confirmation.
        # The overall active-phase guard is bounded, with at most four transactions.
        until=min(deadline,time.monotonic()+max(1.0,(deadline-time.monotonic())/(5-round_no)))
        while time.monotonic()<until:
            p=snapshot('primary');s=snapshot('standby');replay=q('standby','SELECT pg_last_wal_replay_lsn()')
            last=sync_observation(s,replay,witness); count+=1; first=first or last
            counts[last[0]]=counts.get(last[0],0)+1
            if (p and p[0]=='true' and p[1] and s and s[0]=='false' and s[1] and replay and
                    lsn(p[1])>=lsn(witness) and lsn(s[1])>=lsn(witness) and lsn(replay)>=lsn(witness)):
                need(subscription_enabled(True) and rows('primary')==rows('consumer')==row_text(6),'CATCHUP_ROW_SEQUENCE')
                return {'rounds':round_no,'initialPrimaryAck':active,'witnessWAL':witness,
                        'primaryAck':p[1],'standbyAck':s[1],'standbyReplay':replay,
                        'primaryActive':True,'standbyInactive':True,'subscriptionEnabled':True,
                        'consumerRows':row_text(6),'primaryRows':row_text(6)}
            time.sleep(.45)
    report_sync_timeout(count,first,last,counts)
    raise RuntimeError('ACTIVE_INITIAL_SLOT_CATCHUP_TIMEOUT')

def main():
    global phase,ENV,PASS,PW
    need(sys.platform=='win32','WINDOWS_ONLY')
    need(re.fullmatch('[A-Za-z]:/[A-Za-z0-9_/-]+',B.as_posix()) is not None,'UNSAFE_SCRATCH')
    ENV={k:v for k,v in os.environ.items() if not k.upper().startswith(('PG','GH_','GITHUB_','F12_'))}
    ENV.update(TEMP=str(W),TMP=str(W),PGCLIENTENCODING='UTF8',PGCONNECT_TIMEOUT='4',PGSSLMODE='disable')
    (W/'entered').write_text('1')
    shell=attest()
    make_nodes()
    password=secrets.token_hex(30); PW=W/'initpass'
    PW.write_text(password+'\n',encoding='ascii')
    PASS=W/'scope14.pgp'
    PASS.write_text(''.join(f"127.0.0.1:{v['port']}:*:s14_admin:{password}\n" for v in nodes.values()),encoding='ascii')
    ENV['PGPASSFILE']=str(PASS); ENV.pop('PGPASSWORD',None); ENV['PATH']=str(PG)+os.pathsep+str(Path(os.environ['SystemRoot'])/'System32')+os.pathsep+os.environ['SystemRoot']; del password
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
        # Override inherited port; keep primary slot distinct from the logical slot.
        append_config('standby',common('standby')+
            "hot_standby_feedback = on\nwal_receiver_status_interval = 1s\n"+
            f"primary_conninfo = '{dsn('primary','central14_physical')}'\n"+
            f"pg_failover_slots.primary_dsn = '{dsn('primary','central14_slot_sync')}'\n"+
            "primary_slot_name = 'central14_physical'\npg_failover_slots.synchronize_slot_names = 'name:central14_logical'\nshared_preload_libraries = ''\n")
        phase='START_PHYSICAL_NEGATIVE_STANDBY';start('standby',False)
        need(q('standby','SELECT pg_is_in_recovery()')=='t' and nodes['standby']['systemId']==nodes['primary']['systemId']!=nodes['consumer']['systemId'],'PHYSICAL_IDENTITY')
        wait(lambda:q('primary',"SELECT count(*) FROM pg_stat_replication WHERE application_name='central14_physical' AND state='streaming'")=='1','PHYSICAL_STREAM_TIMEOUT')
        need(all(q(n,'SHOW sync_replication_slots')=='off' and q(n,'SHOW synchronized_standby_slots')=='' for n in nodes),'NATIVE_SYNC_OR_BARRIER_ENABLED')
        q('primary',"ALTER SYSTEM SET pg_failover_slots.standby_slot_names = 'central14_physical'")
        q('primary','SELECT pg_reload_conf()')
        wait(lambda:q('primary','SHOW pg_failover_slots.standby_slot_names')=='central14_physical','BARRIER_RELOAD_TIMEOUT')
        phase='LOGICAL_SUBSCRIPTION'
        q('consumer',f"CREATE SUBSCRIPTION central14_sub CONNECTION '{dsn('primary','central14_sub')}' PUBLICATION central14_pub WITH (copy_data=false,create_slot=true,failover=false,slot_name='central14_logical')")
        sub_witness=lambda:q('consumer',"SELECT oid::text||'|'||subslotname||'|'||subfailover::text FROM pg_subscription WHERE subname='central14_sub'")
        sub_initial=sub_witness(); need(re.fullmatch('[1-9][0-9]*[|]central14_logical[|]false',sub_initial),'NATIVE_SUBSCRIPTION_FAILOVER_ENABLED')
        need(q('primary',"SELECT failover::text||'|'||synced::text FROM pg_replication_slots WHERE slot_name='central14_logical'")=='false|false','NATIVE_SLOT_ENABLED')
        add('primary',1,6)
        before=wait(lambda: rows('consumer') if rows('consumer')==row_text(6) else None,'INITIAL_ROWS_TIMEOUT',45)
        q('consumer','ALTER SUBSCRIPTION central14_sub DISABLE')
        phase='CUTOVER_LSN'
        def primary_ack():
            s=snapshot('primary')
            return s[1] if s and s[0]=='false' and s[1] else None
        barrier=wait(primary_ack,'PRIMARY_FLUSH_TIMEOUT',26)
        need(subscription_enabled(False),'NEGATIVE_FREEZE_WITNESS')
        negative_barrier=barrier
        phase='NEGATIVE_NATIVE_DISABLED_SLOT_ABSENT'
        def negative_replay():
            replay=q('standby','SELECT pg_last_wal_replay_lsn()')
            return replay if replay and lsn(replay)>=lsn(barrier) else None
        wait(negative_replay,'NEGATIVE_REPLAY_TIMEOUT',35)
        observations=[]; began=time.monotonic()
        while len(observations)<6:
            need(q('standby','SHOW sync_replication_slots')=='off' and q('standby','SHOW shared_preload_libraries')=='' and snapshot('standby') is None,'NEGATIVE_UNEXPECTED_SLOT_OR_NATIVE_SYNC')
            observations.append(q('standby','SELECT pg_last_wal_replay_lsn()'))
            time.sleep(1)
        neg_ms=int((time.monotonic()-began)*1000)
        negative={'moduleSha':nodes['standby']['moduleSha'],'sid':nodes['standby']['sid'],'nonElevated':nodes['standby']['nonElevated'],
                  'systemId':nodes['standby']['systemId'],'ownedPid':nodes['standby']['ownedPid'],'observationsReplayLSN':observations,
                  'minimumObservationMs':neg_ms,'slotAbsentAtAllSamples':True,'nativeSyncDisabled':True,'frozenAckBarrier':negative_barrier}
        need(neg_ms>=5000 and all(lsn(x)>=lsn(barrier) for x in observations),'NEGATIVE_OBSERVATION_INSUFFICIENT')
        stop('standby')
        negative.update(normalStop=nodes['standby']['normalStop'],pidGone=nodes['standby']['pidGone'])
        need(negative['normalStop'] and negative['pidGone'],'NEGATIVE_STOP_INCOMPLETE')
        phase='POSITIVE_RESTART_SAME_PHYSICAL_STANDBY'
        append_config('standby',"shared_preload_libraries = 'pg_failover_slots'\n")
        start('standby',True)
        need(nodes['standby']['systemId']==negative['systemId'] and nodes['standby']['ownedPid']!=negative['ownedPid'] and
             q('standby','SELECT pg_is_in_recovery()')=='t' and q('standby','SHOW sync_replication_slots')=='off' and
             q('standby','SHOW pg_failover_slots.synchronize_slot_names')=='name:central14_logical' and
             q('standby',"SELECT setting FROM pg_settings WHERE name='pg_failover_slots.worker_nap_time'")=='1000','POSITIVE_STANDBY_STATUS')
        need(sub_witness()==sub_initial,'SUBSCRIPTION_CHANGED_DURING_RESTART')
        wait(lambda:q('primary',"SELECT count(*) FROM pg_stat_replication WHERE application_name='central14_physical' AND state='streaming'")=='1','POSITIVE_STREAM_TIMEOUT',35)
        phase='INITIAL_SLOT_CATCHUP_ACTIVE_SUB'
        need(subscription_enabled(False) and sub_witness()==sub_initial,'SUBSCRIPTION_CHANGED_BEFORE_CATCHUP')
        # Re-enable only the same original subscription. Negative control above
        # has already observed the first frozen barrier with native sync disabled.
        q('consumer','ALTER SUBSCRIPTION central14_sub ENABLE')
        warmup=initial_slot_catchup(65)
        need(sub_witness()==sub_initial and lsn(warmup['witnessWAL'])>lsn(negative_barrier),'POSITIVE_PROGRESS_WITNESS')
        q('consumer','ALTER SUBSCRIPTION central14_sub DISABLE')
        phase='POSITIVE_CUTOVER_LSN'
        barrier=wait(primary_ack,'PRIMARY_FLUSH_TIMEOUT',26)
        need(subscription_enabled(False) and sub_witness()==sub_initial and lsn(barrier)>=lsn(warmup['primaryAck']),'FINAL_FREEZE_WITNESS')
        phase='POSITIVE_SLOT_SYNC'
        count=0; first=None; last=None; counts={}
        def standby_ready():
            nonlocal count,first,last
            s=snapshot('standby')
            replay=q('standby','SELECT pg_last_wal_replay_lsn()')
            last=sync_observation(s,replay,barrier); count+=1; first=first or last; counts[last[0]]=counts.get(last[0],0)+1
            return (replay,s[1]) if s and s[0]=='false' and s[1] and replay and lsn(replay)>=lsn(barrier) and lsn(s[1])>=lsn(barrier) else None
        try:
            replay,standby_ack=wait(standby_ready,'STANDBY_SYNC_TIMEOUT',65)
        except RuntimeError as e:
            if str(e)=='STANDBY_SYNC_TIMEOUT':report_sync_timeout(count,first,last,counts)
            raise
        flags_before=q('standby',"SELECT failover::text||'|'||synced::text FROM pg_replication_slots WHERE slot_name='central14_logical'")
        need(flags_before=='false|false','SLOT_FLAG_READBACK')
        phase='STOP_OLD_PRIMARY'
        stop('primary');need(nodes['primary']['normalStop'] and nodes['primary']['pidGone'],'PRIMARY_NOT_FENCED')
        phase='PROMOTE_OWNED_STANDBY'
        tool('pg_ctl',['-D',nodes['standby']['data'],'promote','-w','-t','26'],33)
        need(q('standby','SELECT pg_is_in_recovery()')=='f' and q('standby',"SELECT system_identifier::text FROM pg_control_system()")==nodes['primary']['systemId'],'PROMOTION_IDENTITY')
        q('standby','CHECKPOINT')
        new_t=int(q('standby','SELECT timeline_id FROM pg_control_checkpoint()'))
        carried=snapshot('standby')
        need(carried and carried[0]=='false' and lsn(carried[1])>=lsn(barrier),'CARRIED_SLOT_MISSING')
        flags_after=q('standby',"SELECT failover::text||'|'||synced::text FROM pg_replication_slots WHERE slot_name='central14_logical'")
        need(flags_after=='false|false' and q('standby','SHOW sync_replication_slots')=='off','POST_PROMOTION_NATIVE_SYNC')
        need(sub_witness()==sub_initial,'SUBSCRIPTION_CHANGED_BEFORE_RESUME')
        phase='RESUME_SAME_SUBSCRIPTION'
        q('consumer',f"ALTER SUBSCRIPTION central14_sub CONNECTION '{dsn('standby','central14_sub')}'")
        sub_after=sub_witness();need(sub_after==sub_initial,'SAME_SUBSCRIPTION_REQUIRED')
        q('consumer','ALTER SUBSCRIPTION central14_sub ENABLE')
        add('standby',7,9)
        after=wait(lambda: rows('consumer') if rows('consumer')==row_text(9) else None,'RESUMED_ROWS_TIMEOUT',43)
        newrows=rows('standby')
        q('consumer','DROP SUBSCRIPTION central14_sub')
        need(q('consumer',"SELECT count(*) FROM pg_subscription WHERE subname='central14_sub'")=='0' and snapshot('standby') is None,'OWNED_SUB_CLEANUP')
        fact={'nodes':nodes,'shellNonElevated':shell['localServiceNonElevated'],'pg18Only':True,'nativeSyncDisabledAll':True,'primaryNativeFlags':'false|false','standbyFlagsBeforePromotion':flags_before,'standbyFlagsAfterPromotion':flags_after,'negativeControl':negative,'sameSubscriptionBefore':sub_initial,'sameSubscriptionAfter':sub_after,'standbyWasInRecovery':True,
         'initialActiveCatchup':warmup,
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
