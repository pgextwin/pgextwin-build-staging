#!/usr/bin/env python3
"""Extract the pinned #2133 stage3 dispatch rows; never dispatch or mutate a repo."""
import argparse
import json
import re
import subprocess
from pathlib import Path

REPO = "pgextwin/pgextwin-build-staging"
SOURCE_PR = 2133
SOURCE_HEAD = "b2a3eab2d91f006e50be65272b6fded13bf47391"
SOURCE_BRANCH = "candidate/wrappers-1b-staged-measurement-v1"
REGISTERED_MAIN = "72e16ae028e4b44e5e067e88c9e0ed25f3b7dc9d"
PRIOR_HEAD = "497f642645cd6b5cddf1eb3e9357f7de5a4dacd5"
WORKFLOW_PATH = ".github/workflows/wrappers-win32-probe.yml"
INPUT_PATH = "candidate/wrappers-1b-staged/input.json"
PROBE_PATH = "candidate/wrappers-1b-staged/probe.ps1"
PRIOR_PATH = "candidate/wrappers-1b-stage2-dispatch-input-v1/stage2-dispatch-input.json"
SOURCES = {
    "workflow": (SOURCE_HEAD, WORKFLOW_PATH, "b4fd5bdacefb336dc2bf41ddac40b71a8c3e2ed2"),
    "input": (SOURCE_HEAD, INPUT_PATH, "1ba6f080d539ff731d8a920a85cc80446254b871"),
    "probe": (SOURCE_HEAD, PROBE_PATH, "af49ff0d2a25c88e48c02d2019ebc85729faf15a"),
    "registeredWorkflow": (REGISTERED_MAIN, WORKFLOW_PATH, "9e4f6573c247bbc82d98595025b55df3bcc92664"),
    "priorDispatchOrder": (PRIOR_HEAD, PRIOR_PATH, "e98e6a4d3443b44ffa73bc20619f143bd9a2c118"),
}
KEYS = ["expected_commit", "probe_feature"]
STOP_MARKERS = {
    "workflow": ["candidate commit mismatch"],
    "probe": [
        "probe feature must be stageN-pgMM", 'throw "$Exe exit $LASTEXITCODE"',
        "license text missing", "empty dependency license text",
        "cargo metadata failed", "lock changed after license inspection",
        "DuckDB native license input absent or malformed",
        "DuckDB bundled crate not uniquely resolved",
        "DuckDB bundled source archive mismatch",
        "DuckDB native license path malformed or duplicate",
        "download digest mismatch", "DuckDB native license byte count mismatch",
        "ZIP member missing", "ZIP SQL missing",
    ],
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_pinned(repo, label):
    commit, path, blob = SOURCES[label]
    cmd = ["git", "-C", str(repo)]
    resolved = subprocess.check_output(cmd + ["rev-parse", "--verify", commit + "^{commit}"], text=True).strip()
    require(resolved == commit, "pinned commit mismatch: " + label)
    actual = subprocess.check_output(cmd + ["rev-parse", f"{commit}:{path}"], text=True).strip()
    require(actual == blob, "pinned blob mismatch: " + label)
    return subprocess.check_output(cmd + ["show", f"{commit}:{path}"]).decode("utf-8")


def workflow_inputs(text):
    match = re.search(r"(?m)^  workflow_dispatch:\s*\n    inputs:\s*\n(.*?)(?=^\S|\Z)", text, re.S | re.M)
    require(match is not None, "workflow_dispatch input block absent")
    found = re.findall(r"(?m)^      ([a-zA-Z0-9_]+):\s*\n((?:^        .*\n)+)", match.group(1))
    keys = [name for name, _ in found]
    require(keys == KEYS, "workflow_dispatch keys differ")
    for _, body in found:
        require(re.search(r"(?m)^        required: true\s*$", body), "required input differs")
        require(re.search(r"(?m)^        type: string\s*$", body), "input type differs")
    return keys


def extract_accept(probe):
    match = re.search(r"\$accept=@\(([^)]+)\)", probe)
    require(match is not None, "candidate license list absent")
    return re.findall(r"'([^']+)'", match.group(1))


def derive_pack(workflow, registered, cfg, probe, prior):
    keys = workflow_inputs(workflow)
    registered_keys = workflow_inputs(registered)
    for label, source in [("workflow", workflow), ("probe", probe)]:
        for marker in STOP_MARKERS[label]:
            require(marker in source, "existing stop marker absent: " + marker)
    for marker in ["$stageDef=$c.stages.$Stage", "$fdws=@($stageDef.fdws)",
                   "$features=('pg'+$PgMajor)+','+($fdws -join ',')",
                   "$r.fdwCount=$fdws.Count", "fdw count mismatch", "uploaded=$false"]:
        require(marker in probe, "cumulative frame wiring absent: " + marker)
    require("./candidate/wrappers-1b-staged/probe.ps1 -ConfigPath ./candidate/wrappers-1b-staged/input.json" in workflow,
            "wrong probe entrypoint")
    artifact_template = re.search(r"(?m)^          name: (wrappers-\$\{\{ inputs\.probe_feature \}\}-receipt)$", workflow)
    require(artifact_template is not None, "receipt template absent")
    require("path: ${{ runner.temp }}/candidate-probe-receipt.json" in workflow, "artifact path differs")
    stage1, stage2, stage3 = (cfg["stages"][s]["fdws"] for s in ("stage1", "stage2", "stage3"))
    require(stage2[:len(stage1)] == stage1 and stage3[:len(stage2)] == stage2, "cumulative scope differs")
    require((len(stage1), len(stage2), len(stage3)) == (5, 14, 18), "pinned stage counts differ")
    require(len(set(stage3)) == len(stage3), "duplicate FDW")
    added = stage3[len(stage2):]
    require(added == ["s3_fdw", "iceberg_fdw", "duckdb_fdw", "wasm_fdw"], "stage3 suffix differs")
    pgs = sorted(map(int, cfg["postgresql"]))
    require(pgs == [15, 16, 17, 18], "PG scope differs")
    order = [row["pgMajor"] for row in prior["dispatchOrder"]]
    require(order == [18, 17, 16, 15] and sorted(order) == pgs, "prior PG order differs")
    selector = re.search(r"\$ProbeFeature -cnotmatch '([^']+)'", probe)
    require(selector is not None, "probe selector absent")
    pattern = selector.group(1)
    require(pattern == "^(stage[123])-pg(1[5-8])$", "probe selector scope differs")

    overrides = re.search(r"\$handlerName=@\{([^}]+)\}", probe)
    require(overrides is not None, "handler map absent")
    handlers = dict(re.findall(r"(\w+)='(\w+)'", overrides.group(1)))
    native = cfg["duckdbNativeLicenses"]
    native_input = (native["repository"] == "duckdb/duckdb"
                    and native["commit"] == "069cc9f9b5be802405797faecc284961b07c70ef"
                    and native["bundledArchiveSha256"] == "05c43055c3c76c630957e787b160925f9212f33265f4e7dbbc413bdf655b5ddf"
                    and len(native["originals"]) == 28
                    and len({x["path"] for x in native["originals"]}) == 28
                    and all(x["bytes"] > 0 and re.fullmatch("[0-9a-f]{64}", x["sha256"])
                            for x in native["originals"])
                    and "$fdws -ccontains 'duckdb_fdw'" in probe
                    and "Download $url $dest $entry.sha256" in probe
                    and "$r.notices.noticeSha256=Get-ProbeSha256 $notice" in probe
                    and "+ $nativeLicenseMembers" in probe)
    accepted = extract_accept(probe)
    license_commands = [line.strip() for line in probe.splitlines()
                        if "N cargo @('about','generate'" in line or "N cargo @('deny'," in line]
    require(len(license_commands) == 2 and "--fail" in license_commands[0]
            and "check','licenses" in license_commands[1], "existing license commands differ")
    known = {
        "cdlaPermissive20": {
            "presentInAccept": "CDLA-Permissive-2.0" in accepted,
            "knownAffectedInheritedFdws": prior["knownGapsImpactOnStage2"]["cdlaPermissive20"]["blockingFdws"],
        },
        "apache20WithLlvmException": {
            "presentInAccept": "Apache-2.0 WITH LLVM-exception" in accepted,
            "knownAffectedAddedFdws": ["wasm_fdw"],
        },
        "duckdbNativeLicenseOriginals": {
            "inputConnected": native_input, "knownAffectedAddedFdws": ["duckdb_fdw"],
            "engineCommit": native["commit"], "originalInputCount": len(native["originals"]),
            "bundledArchiveSha256": native["bundledArchiveSha256"],
        },
    }
    blocking = [key for key, row in known.items() if not row.get("presentInAccept", row.get("inputConnected", False))]
    for key, row in known.items():
        row["knownDefinitionBlockAtPinnedHead"] = key in blocking

    rows = []
    for i, pg in enumerate(order, 1):
        feature = f"stage3-pg{pg}"
        require(re.fullmatch(pattern, feature) is not None, "unsupported probe_feature")
        pg_input = cfg["postgresql"][str(pg)]
        rows.append({
            "order": i, "pgMajor": pg, "pgBinaryVersion": pg_input["version"], "pgBinarySha256": pg_input["sha256"],
            "workflow": Path(WORKFLOW_PATH).name, "workflowPath": WORKFLOW_PATH, "ref": SOURCE_BRANCH,
            "inputs": {"expected_commit": SOURCE_HEAD, "probe_feature": feature},
            "expectedArtifact": artifact_template.group(1).replace("${{ inputs.probe_feature }}", feature),
            "cumulativeFdws": len(stage3),
        })
    fdw_rows = [{
        "fdw": fdw, "handler": handlers.get(fdw, fdw) + "_handler",
        "validator": handlers.get(fdw, fdw) + "_validator",
        "pgMajorToProbeFeature": {str(row["pgMajor"]): row["inputs"]["probe_feature"] for row in rows},
    } for fdw in added]
    require(cfg["candidateOnly"] and cfg["outputPolicy"]["artifact"] == "receipt JSON only"
            and not any(cfg["outputPolicy"][k] for k in ("officialInclusion", "publication", "signature")),
            "candidate boundary differs")
    return {
        "schema": "pgextwin.wrappers-1b-stage3-dispatch-input/v1",
        "candidateOnly": True, "formalInclusion": False, "publication": False, "signature": False,
        "addsNewDenominatorsOrGates": False, "dispatchedByThisPack": False,
        "sourcePr": {"number": SOURCE_PR, "branch": SOURCE_BRANCH, "headAtExtraction": SOURCE_HEAD, "modifiedByThisPr": False},
        "sourceObjects": {name: {"commit": commit, "path": path, "blob": blob} for name, (commit, path, blob) in SOURCES.items()},
        "workflow": {
            "path": WORKFLOW_PATH, "fileName": Path(WORKFLOW_PATH).name,
            "displayName": re.search(r"(?m)^name: (.+)$", workflow)[1], "repository": REPO, "ref": SOURCE_BRANCH,
            "inputKeys": keys, "registeredDefaultBranchInputKeys": registered_keys, "registeredDefaultBranchBlobMatchesCandidate": SOURCES["workflow"][2] == SOURCES["registeredWorkflow"][2],
            "registrationExists": True, "dispatchUsesCandidateRef": True,
        },
        "existingStageSequence": ["stage1", "stage2", "stage3"],
        "dispatchOrderSource": {"pr": 2135, "head": PRIOR_HEAD, "pgOrder": order},
        "stage3Summary": {"stage2InheritedFdws": len(stage2), "stage3AddedFdws": len(added), "totalFdws": len(stage3),
                          "pgMajors": pgs, "actualDispatchRequests": len(rows), "coverageAssociations": len(added)*len(pgs),
                          "coverageIsNotSeparateDispatch": True},
        "allCumulativeFdws": stage3,
        "stage3AddedFdws": fdw_rows,
        "dispatchOrder": rows,
        "knownGapStatus": known, "knownDefinitionBlockingDefects": blocking,
        "runtimeLicensesMeasuredByThisPack": False,
        "existingStopChecks": {
            "shared": STOP_MARKERS["workflow"] + STOP_MARKERS["probe"][:6] + ["download digest mismatch"],
            "duckdbScope": STOP_MARKERS["probe"][6:12],
            "zipScope": STOP_MARKERS["probe"][12:],
            "licenseCommands": license_commands,
            "failureScope": "whole cumulative PG frame",
            "actualResultOwnedByMuse": True,
        },
        "outputPolicy": cfg["outputPolicy"],
    }


def build_pack(repo):
    texts = {name: read_pinned(repo, name) for name in SOURCES}
    return derive_pack(texts["workflow"], texts["registeredWorkflow"], json.loads(texts["input"]),
                       texts["probe"], json.loads(texts["priorDispatchOrder"]))


def render(pack):
    return json.dumps(pack, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--staging-repo", type=Path, required=True, help="Local staging Git repo containing the pinned commits")
    args = cli.parse_args()
    print(render(build_pack(args.staging_repo.resolve())), end="")
