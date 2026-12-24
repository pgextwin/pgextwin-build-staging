"""Pure diagnostic facts validator. No side effects."""
import re

def need(ok,code):
    if not ok:raise RuntimeError(code)
def lsn(s):
    t=re.fullmatch(r'([0-9A-F]{1,8})/([0-9A-F]{1,8})',str(s))
    need(t is not None,'INVALID_LSN')
    return (int(t[1],16)<<32)|int(t[2],16)
def row_text(count):
    return ','.join(f'{i}:c14_{i:02d}' for i in range(1,count+1))
def validate_catchup(f):
    w=f['initialActiveCatchup']
    need(type(w['rounds']) is int and 1<=w['rounds']<=4 and
         w['primaryActive'] is True and w['standbyInactive'] is True and w['subscriptionEnabled'] is True and
         w['consumerRows']==w['primaryRows']==row_text(6),'ACTIVE_CATCHUP_WITNESS')
    x=lsn(w['witnessWAL'])
    need(x>lsn(w['initialPrimaryAck']) and lsn(w['primaryAck'])>=x and
         lsn(w['standbyAck'])>=x and lsn(w['standbyReplay'])>=x and
         lsn(f['logicalAcknowledgedCutoverLSN'])>=lsn(w['primaryAck']),'ACTIVE_CATCHUP_LSN')

def validate(f,sha):
    n=f['nodes']
    need(set(n)=={'primary','standby','consumer'} and len({v['ownedPid'] for v in n.values()})==3 and
         len({v['port'] for v in n.values()})==3,'ISOLATION')
    need(n['primary']['systemId']==n['standby']['systemId']!=n['consumer']['systemId'] and
         all(re.fullmatch('[1-9][0-9]{0,19}',v['systemId']) for v in n.values()),'NODE_IDENTITY')
    need(all(v['nonElevated'] is True and v['sid']=='S-1-5-19' and v['normalStop'] is True and v['pidGone'] is True
         for v in n.values()) and f['shellNonElevated'] is True,'TOKENS_OR_STOP')
    need(n['primary']['moduleSha']==n['standby']['moduleSha']==sha and n['consumer']['moduleSha'] is None,'DLL_BINDING')
    need(all(v['pgVersionNum']=='180007' and v['encoding']=='UTF8' and v['collation'] and v['ctype'] for v in n.values()),'NODE_VERSION_LOCALE')
    need(f['standbyWasInRecovery'] and f['pg18Only'] and f['oldPrimaryStoppedBeforePromotion'] and f['newPrimaryObserved'] and
         type(f['oldTimeline']) is type(f['newTimeline']) is int and f['newTimeline']>f['oldTimeline']>0,'FAILOVER_FENCING')
    need(f['slot']=='central14_logical' and f['slotPlugin']=='pgoutput' and f['slotDatabase']=='postgres' and
         f['standbySlotInactive'] is True and f['slotCarriedWithoutRecreate'] is True and f['noReseed'] is True,'LOGICAL_SLOT')
    validate_catchup(f)
    b=lsn(f['logicalAcknowledgedCutoverLSN'])
    need(b>0 and lsn(f['standbyReplayLSN'])>=b and lsn(f['standbySlotConfirmedFlushLSN'])>=b and lsn(f['postPromoteInactiveSlotFlushLSNBeforeResume'])>=b,'SLOT_BARRIER')
    negative=f['negativeControl']
    nb=lsn(negative['frozenAckBarrier'])
    need(0<nb<lsn(f['initialActiveCatchup']['witnessWAL'])<=b,'NEGATIVE_POSITIVE_BARRIER_ORDER')
    need(f['nativeSyncDisabledAll'] is True and f['primaryNativeFlags']=='false|false' and
         f['standbyFlagsBeforePromotion']==f['standbyFlagsAfterPromotion']=='false|false','NATIVE_SYNC_BOUNDARY')
    sub=f['sameSubscriptionBefore']
    need(re.fullmatch('[1-9][0-9]*[|]central14_logical[|]false',sub) and f['sameSubscriptionAfter']==sub,'SUBSCRIPTION_IDENTITY')
    need(negative['moduleSha'] is None and negative['sid']=='S-1-5-19' and
         negative['nonElevated'] is True and negative['normalStop'] is True and negative['pidGone'] is True and
         negative['systemId']==n['standby']['systemId'] and negative['ownedPid']!=n['standby']['ownedPid'] and
         negative['slotAbsentAtAllSamples'] is True and negative['nativeSyncDisabled'] is True and
         type(negative['minimumObservationMs']) is int and negative['minimumObservationMs']>=5000 and
         len(negative['observationsReplayLSN'])==6 and all(lsn(x)>=nb for x in negative['observationsReplayLSN']),'NEGATIVE_CONTROL')
    need(f['consumerBefore']==row_text(6) and f['consumerAfter']==row_text(9) and f['promotedAfter']==row_text(9),'ROW_SEQUENCE')
    need(f['ownedSubscriptionRemoved'] is True and f['ownedLogicalSlotRemoved'] is True and
         f['productAcceptance'] is False,'CLEANUP_SCOPE')
    return True
