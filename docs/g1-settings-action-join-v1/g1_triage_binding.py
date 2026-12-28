"""Bind #1623 triage to the actual pure planner, without creating target values.

The existing triage files remain on their own draft; exact source bytes are
passed in as inputs. This is a read-only presentation consistency projection,
not a new approval requirement or execution condition.
"""
import hashlib
import json

TRIAGE_SHA="425c4918f4c576c635039abe5b10fe9d0535a9e39bf1f33f9810da567a0e17bb"
TRIAGE_HEAD="9ad1387378d0679f94c1878a9dbfb1859b070033"
BASE_SHA="cde442445448406a06e43199fe8205c7ea7bde8be707bb0966617d6d476a985a"
BASE_HEAD="a621eb5104155576a31f54663d178e148ca78b0b"
TARGET_KINDS={"actions_policy":"actions_policy","has_discussions":"repo_appearance",
              "has_wiki":"repo_appearance","homepage":"repo_appearance","main_protection":"protect_main",
              "topics":"topics","workflow_permissions":"workflow_permissions","pages":"pages_create"}
CATEGORIES=("owner_batch_approval","pre_approval_measurable","phase_b_execution_time_observed")

def bound(path,sha):
    body=path.read_bytes()
    if hashlib.sha256(body).hexdigest()!=sha:raise ValueError("triage input bytes changed")
    return json.loads(body)

def load(triage_path,base_path):
    return bound(triage_path,TRIAGE_SHA),bound(base_path,BASE_SHA)

def connect(triage,source,plan,settings,archive,input_delta):
    """Classify actual unresolved planner inputs using their existing input semantics."""
    anchor=triage["sourceReference"]
    if (anchor["prNumber"]!=1622 or anchor["headRefOid"]!=BASE_HEAD
        or anchor["jsonSha256"]!=BASE_SHA):
        raise ValueError("triage source reference mismatch")
    pending=plan["unsupplied"]
    if (len(set(pending))!=len(pending) or set(pending)!=set(source["existingPlannerUnsupplied"])
        or plan["plan_sha256"]!=source["existingPlanSha256"]):
        raise ValueError("actual planner changed from triage source")
    categories=triage["categories"]
    if set(categories)!=set(CATEGORIES):raise ValueError("triage category scope")
    row_by_key={}
    for category in CATEGORIES:
        for item in categories[category]:
            if item["key"] in row_by_key or item["ownerApprovedValue"] is not None:
                raise ValueError("duplicate or approved triage item")
            row_by_key[item["key"]]=(category,item)
    if set(row_by_key)!=set(pending):raise ValueError("triage keys do not match actual planner")
    matches=[];seen_actions=set()
    for key in pending:
        role,field=key.split(".",1);declared,item=row_by_key[key]
        configured=settings["roles"][role][field]
        if configured!={"supplied":False,"value":None}:
            raise ValueError("prior exact goal input is no longer unsupplied")
        runtime=key=="legacy_catalog.existing_pages_stop_observed"
        kind="require_pages_stopped" if runtime else TARGET_KINDS[field]
        actions=[a for a in plan["steps"] if a["role"]==role and a["kind"]==kind]
        if len(actions)!=1:raise ValueError("existing planner action binding not unique")
        a=actions[0]
        if a["payload"] is not None or a["actionReady"] or a["dryRunComparison"]!="pending":
            raise ValueError("existing target payload unexpectedly supplied")
        # Actual current settings were supplied. Their presence cannot resolve
        # a missing target. C-2 is an observed runtime stop, not a target guess.
        current=a["currentObserved"]
        if runtime:
            category="phase_b_execution_time_observed"
            if a["step"]!="C-2" or current is None or current.get("present") is not True or item.get("observedCurrentlyEnabled") is not True:
                raise ValueError("C-2 current runtime state differs")
            basis="existing_C2_Pages_currently_enabled_stop_not_observed"
        else:
            category="owner_batch_approval"
            if current is None:raise ValueError("existing current setting observation unexpectedly missing")
            if kind=="repo_appearance" and field not in current:raise ValueError("current appearance field not observed")
            basis="current_observation_exists_but_existing_final_target_payload_unsupplied"
        if declared!=category:raise ValueError("triage classification differs from actual planner input semantics")
        seen_actions.add((a["role"],a["kind"],a["step"]))
        matches.append({"key":key,"category":category,"existingPlannerStep":a["step"],"existingPlannerActionKind":kind,
                        "repositoryId":a["repository_id"],"currentObservationAvailable":True,
                        "targetPayloadSupplied":False,"ownerApprovedValue":None,
                        "canResolveFromPreApprovalMeasurement":False,"basis":basis})
    counts={k:sum(r["category"]==k for r in matches) for k in CATEGORIES}
    s=triage["summary"]
    if (counts["owner_batch_approval"]!=s["ownerBatchApprovalConfirmedCount"]
        or counts["pre_approval_measurable"]!=s["preApprovalMeasurableCount"]
        or counts["phase_b_execution_time_observed"]!=s["phaseBExecutionTimeObservedCount"]
        or sum(counts.values())!=s["totalUnsuppliedItems"]):
        raise ValueError("triage count mismatch")
    materials={
      "exactFourTargets":len(plan["expected_before"])==4,
      "currentAdminReadback":len(plan["existing_admin_observation"] or {})==4,
      "namespaceReadback":len(input_delta["namespaceAvailableAtObservation"])==2 and all(input_delta["namespaceAvailableAtObservation"].values()),
      "archive27RosterAndExclusion":archive["count"]==27 and archive["actionTargetOverlap"]==0,
      "ownerChoicePresentation":archive["g1Presentation"]["currentOwnerSelection"] is None,
      "actualRemainingKeyClassification":len(matches)==len(pending)
    }
    if not all(materials.values()):raise ValueError("existing presentation inputs differ")
    return {"sourceTriagePR":1623,"sourceTriageHead":TRIAGE_HEAD,"sourceTriageSha256":TRIAGE_SHA,
            "sourceBaselinePR":1622,"sourceBaselineSha256":BASE_SHA,"actualPlannerSha256":plan["plan_sha256"],
            "existingUnsuppliedBefore":len(pending),"existingUnsuppliedAfter":len(pending),"newlySuppliedKeys":[],
            "existingCategoryCounts":counts,"actualKeyMatches":len(matches),"uniqueMappedPendingActions":len(seen_actions),
            "mappedRows":matches,"ownerApprovedTargetCount":0,"g1ExactTargetPresentationMaterials":materials,
            "existingExactTargetPresentationMaterialStatus":"complete_for_owner_review_of_existing_exact_targets_and_missing_values",
            "existingG1InputConvergence":"1/1","g1ActualOwnerConfirmation":"0/1","phaseBActualCutover":"0/2",
            "existingPlannerSettingsReady":plan["settings_ready"],"ownerSelection":plan["g1_owner_selection"],
            "phaseBExecutionApproval":plan["phase_b_execution_approval"],
            "notAuthorizationOrFinalPrerequisiteClosure":True,"newFormalConditionsOrDenominatorsAdded":0}
