"""Add only the Muse-supplied pushed_at fields to the immutable #1624 input.

Offline data join, no API/authentication/repository operations. Timestamp
presence is an evidence observation, not a new approval or cutover gate.
"""
import copy
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path
import archive27_presentation as previous_archive

HERE=Path(__file__).resolve().parent
BASE=HERE/"g1-settings-action-input.json"
INPUT=HERE/"muse-archive27-pushed-at-readback.json"
BASE_HEAD="da5a54700dad0f8f9ef326a764255629e82e6fc0"
BASE_SHA="4c436bb0d54ef9067d506f5d841300a3167486fd145c919039410834dac5aa6e"
INPUT_SHA="9a7958e290a2982dff2644a73a8be76e6c2595c73633a87a0036db01b202ee73"

def load_pinned(path,expected_sha):
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=expected_sha:raise ValueError("bound input changed")
    return json.loads(raw)

def timestamp(value):
    if not isinstance(value,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z",value):
        raise ValueError("pushed_at must be exact GitHub UTC timestamp")
    # Reject impossible calendar dates; don't normalize or substitute a commit time.
    datetime.strptime(value,"%Y-%m-%dT%H:%M:%SZ")
    return value

def index_rows(rows,with_timestamp=False):
    result={};names=set()
    for r in rows:
        if with_timestamp and set(r)!={"repositoryId","fullName","visibility","archived","pushed_at"}:
            raise ValueError("unexpected readback fields")
        rid=r["repositoryId"];name=r["fullName"]
        if type(rid) is not int or rid<=0 or rid in result or name in names:
            raise ValueError("duplicate or invalid archive identity")
        if not isinstance(name,str) or not re.fullmatch(r"pgextwin/[a-zA-Z0-9_.-]+",name):
            raise ValueError("archive organization scope")
        if r["visibility"]!="public" or r["archived"] is not True:
            raise ValueError("archive state mismatch")
        if with_timestamp:timestamp(r["pushed_at"])
        result[rid]=r
        names.add(name)
    return result

def join(base,observation,previous):
    if (set(observation)!={"schema","source","independentlyRetrievedByDot","observedAtJst","organization",
                            "basePR","baseHead","baseInputSHA256","rows","settingsModified"}
        or observation["schema"]!="pgextwin.archive27-pushed-at-readback/v1"
        or observation["source"]!="Muse_supplied_gh_readback"
        or observation["independentlyRetrievedByDot"] is not False
        or observation["observedAtJst"] is not None
        or observation["organization"]!="pgextwin"
        or observation["basePR"]!=1624 or observation["baseHead"]!=BASE_HEAD
        or observation["baseInputSHA256"]!=BASE_SHA
        or observation["settingsModified"] is not False):
        raise ValueError("readback provenance or scope")
    archive=base["archive27"]
    expected=index_rows(archive["rows"])
    received=index_rows(observation["rows"],True)
    previous_states={(r["fullName"],r["visibility"],r["archived"]) for r in previous["rows"]}
    if (archive["count"]!=len(expected) or archive["count"]!=len(received)
        or set(expected)!=set(received)
        or len(previous_states)!=len(previous["rows"]) or len(previous_states)!=len(expected)
        or previous_states!={(r["fullName"],r["visibility"],r["archived"]) for r in expected.values()}):
        raise ValueError("archive roster mismatch")
    # Reuse #1624's already validated archive policy and four immutable targets.
    four_ids={r["repositoryId"] for l in base["lines"] for r in l["targets"]}
    if (set(received)&four_ids or len(four_ids)!=4 or archive["actionTargetOverlap"]!=0
        or archive["laterDecision"] is not None
        or archive["g1Presentation"]["currentOwnerSelection"] is not None
        or archive["conditionalLaterArchiveHandling"]["phaseBMutationScopeExcluded"] is not True
        or archive["conditionalLaterArchiveHandling"]["conditionalSequence"]!=previous["archiveHandlingPolicy"]["conditionalSequence"]
        or archive["conditionalLaterArchiveHandling"]["actualPrivateAuthorization"] is not None
        or archive["conditionalLaterArchiveHandling"]["actualPrivateExecuted"] is not False
        or archive["conditionalLaterArchiveHandling"]["actualDeletionAuthorized"] is not None
        or archive["conditionalLaterArchiveHandling"]["actualDeletionExecuted"] is not False):
        raise ValueError("archive policy or four-ID scope changed")
    result=copy.deepcopy(base)
    for row in result["archive27"]["rows"]:
        current=received[row["repositoryId"]]
        if any(row[k]!=current[k] for k in ("fullName","visibility","archived")):
            raise ValueError("immutable name/state binding mismatch")
        if (row["phaseBDisposition"]!="excluded_from_phase_b_mutations"
            or row["actualOperation"] is not False or row["laterPrivateAuthorized"] is not None
            or row["laterPrivateExecuted"] is not False or row["laterDeletionDecision"] is not None
            or row["laterDeletionExecuted"] is not False):
            raise ValueError("archive action not authorized")
        row["pushed_at"]=current["pushed_at"]
    result["archive27"]["pushedAtReadback"]={
        "source":observation["source"],"observedAtJst":None,
        "independentlyRetrievedByDot":False,"inputSHA256":INPUT_SHA,
        "basePR":1624,"baseHead":BASE_HEAD,"baseInputSHA256":BASE_SHA,
        "exactIdentityAndUtcTimestampMatches":len(received),
        "existingArchiveCount":archive["count"],
        "timestampIsNotMutationOrder":True
    }
    return result

def generate():
    # #1624's existing pinned observation loader is unchanged.
    return join(load_pinned(BASE,BASE_SHA),load_pinned(INPUT,INPUT_SHA),previous_archive.load())

if __name__=="__main__":
    print(json.dumps(generate(),ensure_ascii=False,indent=2))
