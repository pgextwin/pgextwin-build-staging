"""Read-only archive27 presentation join; no repo mutation or live API methods."""
import copy
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
PROJECTION=HERE/"muse-0926-archive27-public-readback.json"
SHA="fec631b10f1d7b0e05156b60880374b27a0120471e0fb9048ea8a01c410fe56e"
ID_HEAD="d9a89f2b2b0e9078bedb2079eef7f33a0667ec0a"
READINESS_HEAD="2c815d5f182e29440e27e90c27a63981d083d729"

def load(path=PROJECTION):
    body=path.read_bytes()
    if hashlib.sha256(body).hexdigest()!=SHA:raise ValueError("archive current readback changed")
    return json.loads(body)

def join_archive(readback,readiness,targets,plan):
    """Cross-check newly reported names/states against already observed immutable IDs."""
    if (readback["schema"]!="pgextwin.muse-archive27-current-readback/v1"
        or readback["source"]!="Muse_supplied_gh_readback" or readback["independentlyRetrieved"]
        or readback["organization"]!="pgextwin" or readback["settingsModified"]
        or readback["repositoryIdsSuppliedInThisObservation"]):
        raise ValueError("archive observation scope")
    old=targets["archiveProtection"];existing=readiness["exactTargets"]["archive27"]
    expected=old["expectedExistingCount"]
    if expected!=existing["count"] or expected!=readback["reportedArchivedCount"] or not readback["reportedAllArchivedPublic"]:
        raise ValueError("archive count mismatch")
    observed={x["fullName"]:x for x in readback["rows"]}
    bound={x["currentName"]:x for x in old["rows"]}
    previous={x["fullName"]:x for x in existing["rows"]}
    if (len(observed)!=len(readback["rows"]) or len(bound)!=len(old["rows"]) or len(previous)!=len(existing["rows"])
        or len(observed)!=expected or set(observed)!=set(bound) or set(observed)!=set(previous)):
        raise ValueError("archive names mismatch")
    ids=set()
    result=[]
    for name,current in observed.items():
        identity=bound[name];prior=previous[name];rid=identity["repositoryId"]
        if rid in ids or prior["repositoryId"]!=rid:raise ValueError("archive ID binding mismatch")
        ids.add(rid)
        if (current["visibility"]!="public" or not current["archived"] or current["visibility"]!=identity["currentVisibility"]
            or current["archived"]!=identity["currentArchived"] or prior["visibility"]!=current["visibility"]
            or prior["archived"]!=current["archived"]):
            raise ValueError("archive current state mismatch")
        if (identity["phaseBDisposition"]!="excluded_from_phase_b_mutations" or identity["mutationOrder"] is not None
            or identity["actualOperation"] or identity["separateLaterArchiveAction"] is not None
            or prior["phaseBDisposition"]!="excluded_from_phase_b_mutations" or prior["actualOperation"]
            or prior["separateLaterDecision"] is not None):
            raise ValueError("existing archive inclusion/approval mismatch")
        result.append({**copy.deepcopy(prior),"currentNameStateObservedAtJst":readback["observedAtJst"],
            "currentNameStateSource":"Muse_supplied","repositoryIdSourcePR":1587,"repositoryIdSourceHead":ID_HEAD,
            "repositoryIdRemeasuredAt0926":False,
            "conditionalLaterPrivateVisibility":"private","laterPrivateAuthorized":None,"laterPrivateExecuted":False,
            "laterVerificationResult":None,"laterDeletionDecision":None,"laterDeletionExecuted":False})
    plan_states={(r["id"],r["full_name"],r["visibility"],r["archived"]) for r in plan["archive_expectations"]}
    if plan_states!={(r["repositoryId"],r["fullName"],r["visibility"],r["archived"]) for r in result}:
        raise ValueError("existing planner archive scope mismatch")
    four_ids={r["current"]["repositoryId"] for r in targets["currentExactFourTargets"]}
    mutation_ids={r["repository_id"] for r in plan["steps"]}
    if ids&four_ids or ids&mutation_ids or ids!=set(plan["archive_ids"]):
        raise ValueError("archive overlaps Phase B mutation targets")
    policy=readback["archiveHandlingPolicy"]
    if (policy["conditionalSequence"]!=["separate_owner_authorized_private_stage","verify_after_private","separate_owner_deletion_decision"]
        or policy["actualPrivateAuthorization"] is not None or policy["actualDeletionAuthorization"] is not None
        or policy["phaseBMutationScopeExcluded"] is not True):
        raise ValueError("archive handling approval not part of this presentation")
    # The already-validated latest readiness baseline is the source of Q1 numbers.
    # Do not conflate number-only replies with older presentations.
    decision=readiness["ownerDecision"]
    if decision["questionId"]!="Q1" or decision["currentOwnerSelection"] is not None or [o["number"] for o in decision["options"]]!=[1,2,3]:
        raise ValueError("existing owner decision scope changed")
    semantics={1:"conditional_phase_b_approval_with_archive_excluded",2:"hold_phase_b_and_reconfirm",
               3:"request_specific_adjustments_and_reconfirm"}
    choices=[{"number":o["number"],"sourceLabel":o["label"],"semantic":semantics[o["number"]],
              "archivePrivateAuthorization":None,"archiveDeletionAuthorization":None} for o in decision["options"]]
    return {"count":expected,"rows":result,"listOrder":"Muse_readback_order_not_mutation_order","actionTargetOverlap":0,"laterDecision":None,
         "ownerReadback":{"source":readback["source"],"observedAtJst":readback["observedAtJst"],
              "publicProjectionSha256":SHA,"independentlyRetrieved":False,"observedNameStateMatches":len(result),
              "boundExistingRepositoryIds":len(ids),"repositoryIdSourcePR":1587,"repositoryIdSourceHead":ID_HEAD,
              "repositoryIdSourceDate":old["observedPublicArchiveSearch"]["observedHttpDate"],
              "repositoryIdsRemeasuredAt0926":False,"existingExecutionTimeIdentityRecheck":"unchanged"},
         "conditionalLaterArchiveHandling":{"source":policy["source"],"phaseBMutationScopeExcluded":True,
               "conditionalSequence":policy["conditionalSequence"],"actualPrivateAuthorization":None,
               "actualPrivateExecuted":False,"verificationResult":None,"separateDeletionDecision":None,
               "actualDeletionAuthorized":None,"actualDeletionExecuted":False},
         "g1Presentation":{"questionId":"Q1","choiceSourcePR":1608,"choiceSourceHead":READINESS_HEAD,
              "choiceNumberScope":"#1608 Q1 only; do not reuse numbers from older presentations",
              "currentOwnerSelection":None,"existingRecommendedOption":targets["existingDecision"]["conditionalRecommendationWhenPrerequisitesMet"],
              "choices":choices,"sourceOption2HistoricCentralGapSupersededByExistingEvidenceDelta":True,
              "currentCentralEvidenceRef":"existingCentralEvidenceDelta.afterUncovered",
              "separateArchivePrivateOrDeletionDecision":None,"phaseBActualMutationAuthorized":False}}
