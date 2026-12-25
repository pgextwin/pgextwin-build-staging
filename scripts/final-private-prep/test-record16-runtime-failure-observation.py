#!/usr/bin/env python3
"""Regression for the actual Run 51834578061 lost worker-receipt observation.
Synthetic workers exercise the bounded projection only; no Windows or GET.
"""
import copy,importlib.util,json,pathlib
BASE=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("runtime",BASE/"record16-runtime.py");r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
def yes(ok,label):
    if not ok:raise AssertionError(label)
def main():
    n=0;expected={"installedMembers":{"lib/pg_cron.dll":{"bytes":1,"sha256":"a"*64}},"localSdkDependency":{"lib/pg_stat_statements.dll":{"bytes":1,"sha256":"b"*64}}}
    cleanup={"workspaceRemoved":True,"taskRemoved":True,"egressRulesRemoved":True,"formalBindingCount":0}
    # The old public failure had only cleanup flags and generic reason.
    # Distinguish launcher failure before LocalService entry from actual SQL.
    launch={**cleanup,"result":{"status":"HOLD_NOT_RUN","phase":"STAGE_ORIGINALS","smokeStarted":False,"actualRepresentativeSmokeRan":False},
      "stage":None,"launcherObservation":{"step":"SDK_COPY","failure":{"phase":"STAGE_ORIGINALS","reasonCode":"UNCLASSIFIED_LAUNCHER_EXCEPTION","exceptionType":"UnauthorizedAccessException","scriptLine":24},"enteredObserved":False,"workerReceiptObserved":False}}
    o=r.bounded_worker_observation(launch,expected,1)
    yes(o["workerStatus"]=="HOLD_NOT_RUN" and o["workerPhase"]=="STAGE_ORIGINALS" and o["launcher"]["step"]=="SDK_COPY" and o["launcher"]["exceptionType"]=="UnauthorizedAccessException","bounded launcher distinction");n+=1
    yes(o["checks"]["workspaceRemoved"] is True and o["checks"]["installedBeforeExact"] is None and o["checks"]["netshObserved"] is None and o["workerExitCode"]==1,"preserve cleanup, absent observation unknown");n+=1
    worker={**cleanup,"result":{"status":"SMOKE_INCOMPLETE","phase":"PGFR_RECORD_FIXED_SNAPSHOT_HEALTH_CRON_SQL","reasonCode":"PGFR_RECORD_ACTUAL_SNAPSHOT_CRON","smokeStarted":True,"actualRepresentativeSmokeRan":True,"launchCount":1,"smokeExit":None,"normalServerStopOrNotStarted":True,"cleanupSafe":True,"firstSqlState":"22023","installedBefore":expected["installedMembers"],"sdkDependencyBefore":expected["localSdkDependency"]},
      "stage":{"runtimePortObservation":{"netshObserved":True,"actualBindObserved":True}},"egressProbe":{"step":"VERIFIED","checkedRules":8,"mismatches":[]},"launcherObservation":{"step":"WORKER_RECEIPT","taskState":"Ready","taskLastResult":0,"enteredObserved":True,"workerReceiptObserved":True}}
    o=r.bounded_worker_observation(worker,expected,1)
    yes(o["workerReasonCode"]=="PGFR_RECORD_ACTUAL_SNAPSHOT_CRON" and o["workerPhase"]=="PGFR_RECORD_FIXED_SNAPSHOT_HEALTH_CRON_SQL" and o["firstSqlState"]=="22023","bounded SQL distinction");n+=1
    yes(o["checks"]["installedBeforeExact"] is True and o["checks"]["installedAfterExact"] is None and o["checks"]["sdkBeforeExact"] is True and o["checks"]["sdkAfterExact"] is None and o["egress"]["checkedRules"]==8 and o["launcher"]["taskLastResult"]==0,"actual partial checks retained");n+=1
    bad=copy.deepcopy(worker);bad["result"].update(reasonCode="private-token-STRING-123",stdout="PRIVATE_LOG",moduleBefore={"modulePath":"C:/private-secret"},firstSqlState="raw text",installedBefore={"secret":1},launchCount=True)
    bad["egressProbe"].update(step="C:/private-path",mismatches=["PROGRAM","PRIVATE_RAW"],errorType="private")
    bad["launcherObservation"].update(failure={"phase":"SECRET_PATH","reasonCode":"SECRET_TOKEN","exceptionType":"secret","scriptLine":True},taskLastResult="private")
    got=r.bounded_worker_observation(bad,expected,1);packed=json.dumps(got)
    yes("PRIVATE_LOG" not in packed and "private-secret" not in packed and "SECRET_TOKEN" not in packed and "private-token" not in packed and "PRIVATE_RAW" not in packed and "C:/private" not in packed,"no raw path/log/message leakage");n+=1
    yes(got["workerReasonCode"] is None and got["checks"]["installedBeforeExact"] is False and got["checks"]["launchCount"] is None and got["launcher"]["failureLine"] is None and got["egress"]["mismatches"]==["PROGRAM"],"strict bounded unknown values");n+=1
    # Missing or malformed worker sections cannot invent a passing condition.
    empty=r.bounded_worker_observation({"result":None,"stage":[],"egressProbe":"garbage"},expected,None)
    yes(empty["workerStatus"] is None and empty["checks"]["installedAfterExact"] is None and empty["checks"]["actualBindObserved"] is None,"malformed worker observation remains unknown");n+=1
    # Test final readback failure wiring; existing actual success predicate is
    # unchanged by the projection, and raw worker object never appended.
    source=(BASE/"record16-runtime.py").read_text()
    yes('failure["workerObservation"]=workerObservation' in source and 'failure["worker"]=worker' not in source and 'ACTUAL_RUNTIME_SCOPE_AND_CLEANUP' in source,"readback connected without replacing actual gate");n+=1
    print(f"{n}/{n} bounded runtime failure-observation checks; no actual runtime or GET")
if __name__=="__main__":main()
