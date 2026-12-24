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
def validate(f,sha):
    n=f['nodes']
    need(set(n)=={'primary','standby','consumer'} and len({v['ownedPid'] for v in n.values()})==3 and
         len({v['port'] for v in n.values()})==3,'ISOLATION')
    need(n['primary']['systemId']==n['standby']['systemId']!=n['consumer']['systemId'] and
         all(re.fullmatch('[1-9][0-9]{0,19}',v['systemId']) for v in n.values()),'NODE_IDENTITY')
    need(all(v['nonElevated'] is True and v['sid']=='S-1-5-19' and v['normalStop'] is True and v['pidGone'] is True
         for v in n.values()) and f['shellNonElevated'] is True,'TOKENS_OR_STOP')
    need(n['primary']['moduleSha']==n['standby']['moduleSha']==sha and n['consumer']['moduleSha'] is None and
         n['primary']['modulePath']==n['standby']['modulePath'] and n['primary']['modulePath'] and n['consumer']['modulePath'] is None,'DLL_BINDING')
    need(f['standbyWasInRecovery'] and f['pg17Only'] and f['oldPrimaryStoppedBeforePromotion'] and f['newPrimaryObserved'] and
         type(f['oldTimeline']) is type(f['newTimeline']) is int and f['newTimeline']>f['oldTimeline']>0,'FAILOVER_FENCING')
    need(f['slot']=='central14_logical' and f['slotPlugin']=='pgoutput' and f['slotDatabase']=='postgres' and
         f['standbySlotInactive'] is True and f['slotCarriedWithoutRecreate'] is True and f['noReseed'] is True,'LOGICAL_SLOT')
    c=f['negativeControl']; stand=n['standby']; off={'sync':'off','synchronized':''}
    need(c['moduleSha'] is None and c['negativeSlotAbsent'] is True and c['negativeAbsentSamples']>=3 and c['windowMs']>=8000 and
         c['normalStop'] is True and c['pidGone'] is True and c['nativeOff']==off and
         c['systemId']==stand['systemId'] and c['port']==stand['port'] and c['postmasterStart']!=stand['postmasterStart'] and
         lsn(c['replayedAt'])>=lsn(c['barrier'])>0 and lsn(f['firstSyncedFlushLSN'])>=lsn(c['primarySlotConfirmed'])>0,'PG17_NEGATIVE_POSITIVE_CONTROL')
    # Both additional observations must be exact row/readback evidence from the
    # same live subscription, not static claims or a relaxed final slot barrier.
    boot=f['bootstrapLiveSync'];live=f['preFreezeLiveSync']
    for got,count in ((boot,2),(live,6)):
        need(got['rows']==row_text(count) and got['subscription']==f['sameSubscriptionBefore'] and
             got['enabled'] is True and got['primaryActive'] is True and got['standbyInactive'] is True and
             type(got['ownedUpdates']) is int and 0<=got['ownedUpdates']<=4 and
             lsn(got['standbyConfirmed'])>=lsn(got['primaryConfirmed'])>=lsn(got['witness'])>0 and lsn(got['replay'])>=lsn(got['primaryConfirmed']),'LIVE_CATCHUP_WITNESS')
    need(lsn(boot['primaryConfirmed'])>lsn(c['primarySlotConfirmed']) and boot['standbyConfirmed']==f['firstSyncedFlushLSN'] and
         lsn(live['primaryConfirmed'])>=lsn(boot['primaryConfirmed']) and
         lsn(f['logicalAcknowledgedCutoverLSN'])>=lsn(live['primaryConfirmed']),'LIVE_TO_FROZEN_LSN')
    need(f['workerLogObserved'] is True and f['positiveNativeSettings']==f['promotedNativeSettings']==off and
         f['primarySlotFailoverFalse'] is True and f['promotedSlotSyncedFalse'] is True,'EXTENSION_NOT_CORE')
    s=f['sameSubscriptionBefore']
    need(s==f['sameSubscriptionBeforeEnable']==f['sameSubscriptionAfterRows'] and
         s['slot']=='central14_logical' and s['nativeFailover'] is False and re.fullmatch('[1-9][0-9]{0,12}',s['oid']),'SAME_SUBSCRIPTION_OID')
    need(all(v['version']=='170012' and v['encoding']=='UTF8' and v['collate']==v['ctype']=='C' and v['postmasterStart'] for v in n.values()),'PG17_EXACT_SERVER_LOCALE')
    b=lsn(f['logicalAcknowledgedCutoverLSN'])
    need(b>0 and lsn(f['standbyReplayLSN'])>=b and lsn(f['standbySlotConfirmedFlushLSN'])>=b and lsn(f['postPromoteInactiveSlotFlushLSNBeforeResume'])>=b,'SLOT_BARRIER')
    need(f['consumerBefore']==row_text(6) and f['consumerAfter']==row_text(9) and f['promotedAfter']==row_text(9),'ROW_SEQUENCE')
    need(f['ownedSubscriptionRemoved'] is True and f['ownedLogicalSlotRemoved'] is True and
         f['productAcceptance'] is False,'CLEANUP_SCOPE')
    return True
