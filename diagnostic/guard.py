"""Validate owner-provided, non-secret preflight. An assertion, not a bill/runner API."""
import base64, datetime as dt, hashlib, json, os, re, subprocess, sys
from pathlib import Path
REF = "refs/heads/rehearsal/verify-kcache-win32-io-self-v2"
REPO = "pgextwin/pgextwin-build-staging"
SCHEMA = "pgextwin.kcache-io-self-preflight/v1"
FLAGS = dict(repo=REPO, repoId=1504524330, visibility="public", runner="windows-2022",
             inProgressBefore=0, queuedBefore=0, branchRunsBefore=0,
             secretCount=0, variableCount=0, environmentCount=0, budgetAmountCents=0,
             preventFurtherUsage=True, publicStandardRunner=True, noExternalPayloads=True,
             plannedAdditionalChargeCents=0, ref=REF, schema=SCHEMA)
HEX40 = re.compile(r"[0-9a-f]{40}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
STAMP = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z\Z")

def strict_json(raw):
    def unq(pairs):
        d = {}
        for k, v in pairs:
            if k in d:
                raise ValueError("duplicate key")
            d[k] = v
        return d
    return json.loads(raw, object_pairs_hook=unq)

def capsule(enc, expected, tree, now):
    if not isinstance(enc, str) or not re.fullmatch(r"[A-Za-z0-9_-]{8,2200}",enc):
        raise ValueError("invalid encoding")
    raw = base64.b64decode(enc+"="*(-len(enc)%4), altchars=b"-_", validate=True)
    if base64.urlsafe_b64encode(raw).decode().rstrip("=") != enc:
        raise ValueError("noncanonical base64")
    t = strict_json(raw)
    if type(t) is not dict or set(t) != set(FLAGS)|{"commit","tree","checkedUtc"}:
        raise ValueError("capsule field set")
    if any(type(t[k]) is not type(v) or t[k] != v for k, v in FLAGS.items()):
        raise ValueError("capsule contract")
    if not all(isinstance(v,str) and HEX40.fullmatch(v) for v in (expected,tree,t["commit"],t["tree"])) or (t["commit"],t["tree"]) != (expected,tree):
        raise ValueError("wrong fixed Git identity")
    if not isinstance(t["checkedUtc"],str) or not STAMP.fullmatch(t["checkedUtc"]):
        raise ValueError("unparseable timestamp")
    date = dt.datetime.fromisoformat(t["checkedUtc"].replace("Z","+00:00"))
    age = (now-date).total_seconds()
    if not 0 <= age <= 900:
        raise ValueError("outdated or future preflight")
    return {"preflightSha256":hashlib.sha256(raw).hexdigest(), "checkedUtc":t["checkedUtc"]}

def main():
    e=os.environ
    if any(e.get(k) != v for k,v in dict(GITHUB_REF=REF,GITHUB_REPOSITORY=REPO,GITHUB_REPOSITORY_ID="1504524330",
                                        GITHUB_RUN_ATTEMPT="1",GITHUB_EVENT_NAME="workflow_dispatch",
                                        RUNNER_ENVIRONMENT="github-hosted",RUNNER_OS="Windows",RUNNER_ARCH="X64",
                                        GITHUB_ACTOR="ShutenOishi").items()):
        raise ValueError("host identity")
    if not re.fullmatch(r"[1-9][0-9]{5,14}",e.get("GITHUB_RUN_ID","")):
        raise ValueError("run ID")
    sha, tree = e["EXPECTED"],e["EXPECTED_TREE"]
    actual = subprocess.check_output(["git","rev-list","--parents","-n","1","HEAD"],text=True).split()
    actual_tree = subprocess.check_output(["git","rev-parse","HEAD^{tree}"],text=True).strip()
    if actual != [sha] or e["GITHUB_SHA"] != sha or actual_tree != tree:
        raise ValueError("not exact root commit/tree")
    identity = capsule(e["CAPSULE"],sha,tree,dt.datetime.now(dt.timezone.utc))
    with Path("ci-fixed-preflight.json").open("x",encoding="utf-8") as f:
        json.dump(identity,f,sort_keys=True)
    print("IO_REHEARSAL_PREFLIGHT_IDENTITY_OK")

if __name__=="__main__":
    try: main()
    except Exception:
        sys.exit("IO_REHEARSAL_PREFLIGHT_DENIED")
