#!/usr/bin/env python3
"""Read only the exact verified BUILD_COMPARE artifact for plpgsql_check|15..19 and http|15,17,18,19.

No source GET, old ZIP substitution, approval synthesis, or formal admission.
Verifies exact unsigned-inner.zip SHA-256, readback.json SHA-256, target DLL SHA-256,
and install member roster before installing into an owned PostgreSQL root.
"""
import argparse
import importlib.util
import io
import json
import os
import pathlib
import re
import subprocess
import zipfile

BASE = pathlib.Path(__file__).resolve().parent
ROOT = BASE.parents[1]


def mod(n):
    path = BASE / (n + ".py")
    s = importlib.util.spec_from_file_location(n, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


b = mod("bridge-first-inputs")
need = b.need
local = b.local
sha = b.sha
pair = b.pair
fact = b.fact
parse = b.parse

REPO = "pgextwin/private-prep"
REF = "refs/heads/candidate/final-296-v1"
PLPGSQL_SLOTS = tuple(f"plpgsql_check|{n}" for n in (15, 16, 17, 18, 19))
HTTP_SLOTS = tuple(f"http|{n}" for n in (15, 17, 18, 19))
SLOTS = PLPGSQL_SLOTS + HTTP_SLOTS
LOCK = "2e9cdbe23b9d655dbad8663b38211d4bada8acb88306305d3ddfb698a3e7d76d"


def packet(d):
    return b.canon(d) + b"\n"


def lock(root):
    raw = local(root / "metadata/final-private-prep/plpgsql-http-runtime-fixed-inputs.json")
    need(sha(raw) == LOCK, "EXACT_REVIEWED_PLPGSQL_HTTP_RUNTIME_LOCK")
    return parse(raw)


def contract(root, slot):
    need(slot in SLOTS, "EXACT_NINE_PLPGSQL_HTTP_RUNTIME_SLOTS")
    l = lock(root)
    s = l["slots"][slot]
    major = int(s["pgMajor"])
    need(s["sdk"]["sha256"] == b.PROVIDER_SDK_PINS[major][1], "EXACT_SAME_MAJOR_SDK")
    return {
        "slot": slot,
        "extension": s["extension"],
        "major": major,
        "pgVersion": s["pgVersion"],
        "serverVersionNum": s["serverVersionNum"],
        "sdk": s["sdk"],
        "scope": s["runtimeScope"],
        "buildScope": s["buildScope"],
        "intake": s["intake"],
        "producerHead": s["producerHead"],
        "ids": (int(s["producerRun"]), int(s["producerArtifactId"])),
        "packageBytes": int(s["packageBytes"]),
        "packageSha256": s["packageSha256"],
        "readbackBytes": int(s["readbackBytes"]),
        "readbackSha256": s["readbackSha256"],
        "dllPath": s["dllPath"],
        "dllName": pathlib.Path(s["dllPath"]).name,
        "dllBytes": int(s["dllBytes"]),
        "dllSha256": s["dllSha256"],
        "installMemberCount": int(s["installMemberCount"]),
        "installRosterSha256": s["installRosterSha256"],
        "sourceCommit": s["upstreamCommit"],
    }


def slot_row(plan, specs, slot):
    c = contract(ROOT, slot)
    if c["extension"] == "http":
        rows = [r for r in plan["actions"] if r["slot_key"] == slot]
        need(len(rows) == 1, "EXACT_HTTP_RUNTIME_PLAN_SLOT")
        return rows[0]
    p_mod = mod("plpgsql-check-inputs")
    row = dict(p_mod.slot_row(plan, specs, slot))
    row["planned_runtime_scope"] = c["scope"]
    return row


def output_reference(root, slot, outer, locator, fr, ar, true_rehash):
    c = contract(root, slot)
    run, art = c["ids"]
    need(
        locator["repository"] == REPO
        and locator["ref"] == REF
        and locator["slot"] == slot
        and locator["head"] == c["producerHead"]
        and type(locator["run"]) is int
        and locator["run"] == run
        and type(locator["artifactId"]) is int
        and locator["artifactId"] == art
        and locator["attempt"] == 1
        and locator["status"] == "completed"
        and locator["conclusion"] == "success"
        and pair(outer) == [locator["outerBytes"], locator["outerSha256"]]
        and 0 < len(outer) <= 16 * 1024 * 1024,
        "EXACT_PRODUCER_BUILD_LOCATOR",
    )
    with zipfile.ZipFile(io.BytesIO(outer)) as z:
        need(
            len(z.infolist()) == 2
            and set(z.namelist()) == {"unsigned-inner.zip", "readback.json"}
            and all(not i.is_dir() and not (i.flag_bits & 1) for i in z.infolist())
            and sum(i.file_size for i in z.infolist()) <= 16 * 1024 * 1024
            and z.testzip() is None,
            "EXACT_PRODUCER_OUTER_ARCHIVE",
        )
        inner = z.read("unsigned-inner.zip")
        rb = z.read("readback.json")

    d = parse(rb)
    f = parse(fr)
    a = parse(ar)
    s = d["stage"]
    res = d["result"]
    need(
        sha(rb) == c["readbackSha256"] == locator["readbackSha256"]
        and len(rb) == c["readbackBytes"]
        and sha(inner) == c["packageSha256"]
        and len(inner) == c["packageBytes"]
        and d["repo"] == REPO
        and d["ref"] == REF
        and d["commit"] == c["producerHead"]
        and d["run"] == str(run)
        and d["attempt"] == 1
        and d["slot"] == slot
        and d["schema"] == "pgextwin.final-private-build-readback/v1"
        and d["mode"] == "BUILD_COMPARE"
        and d["formalBindingCount"] == 0
        and res["status"] == "BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY"
        and res["runtimeExecuted"] is False
        and res["buildExit"] == 0
        and res["cleanupSafe"] is True
        and res["normalServerStopOrNotStarted"] is True
        and all(d[k] is True for k in ("workspaceRemoved", "driverWorkspaceRemoved", "taskRemoved", "egressRulesRemoved")),
        "ACTUAL_PRODUCER_BUILD_SUCCEEDED",
    )
    need(
        f["slot_key"] == a["slot_key"] == slot
        and f["mode"] == a["mode"] == "BUILD_COMPARE"
        and f["scope"] == a["scope"] == c["buildScope"]
        and f["workflow"]["head"] == a["workflow_head"] == c["producerHead"]
        and a["candidate_input_manifest_sha256"] == sha(fr)
        and a["approved"] is True
        and a["no_formal_actions"] is True
        and sha(ar) == true_rehash,
        "ACTUAL_PRODUCER_APPROVAL_MATCH",
    )
    cmp, _ = b.generation_comparator(root)
    installed = cmp.inspect_bytes(inner)["install_members"]
    need(
        len(installed) == c["installMemberCount"]
        and cmp.canonical(installed) == c["installRosterSha256"]
        and c["dllPath"] in installed
        and installed[c["dllPath"]] == [c["dllBytes"], c["dllSha256"]],
        "ACTUAL_PRODUCER_DLL_AND_INSTALL_ROSTER",
    )
    return {
        "schema": "pgextwin.plpgsql-http.actual-private-build-output/v1",
        "status": "ACTUAL_NEW_BUILD_OUTPUT_NOT_RUNTIME_CERTIFIED",
        "slot_key": slot,
        "extension": c["extension"],
        "producer_repository": REPO,
        "producer_head": c["producerHead"],
        "producer_run": run,
        "producer_attempt": 1,
        "producer_artifact_id": art,
        "producer_outer_bytes": len(outer),
        "producer_outer_sha256": sha(outer),
        "actual_inner_bytes": len(inner),
        "actual_inner_sha256": sha(inner),
        "actual_install_member_count": len(installed),
        "actual_install_roster_sha256": cmp.canonical(installed),
        "actual_producer_readback_sha256": sha(rb),
        "producer_frame_sha256": sha(fr),
        "true_producer_approval_rehash": true_rehash,
        "producer_effective_recipe_sha256": s["effectiveRecipeSha256"],
        "actual_dll": {"path": c["dllPath"], "bytes": c["dllBytes"], "sha256": c["dllSha256"]},
        "notice_input_roster_sha256": f["actual_notice_input_roster_sha256"],
        "privately_preserved": True,
        "producer_normal_cleanup": True,
        "formalBindingCount": 0,
        "actualRuntimeCertified": False,
    }


def verify_descriptor(root, slot, d, fr, ar):
    c = contract(root, slot)
    f = parse(fr)
    a = parse(ar)
    need(
        d["schema"] == "pgextwin.plpgsql-http.actual-private-build-output/v1"
        and d["status"] == "ACTUAL_NEW_BUILD_OUTPUT_NOT_RUNTIME_CERTIFIED"
        and d["slot_key"] == slot
        and d["extension"] == c["extension"]
        and d["producer_repository"] == REPO
        and d["producer_head"] == c["producerHead"]
        and (d["producer_run"], d["producer_artifact_id"]) == c["ids"]
        and d["producer_attempt"] == 1
        and d["actual_inner_bytes"] == c["packageBytes"]
        and d["actual_inner_sha256"] == c["packageSha256"]
        and d["actual_install_member_count"] == c["installMemberCount"]
        and d["actual_install_roster_sha256"] == c["installRosterSha256"]
        and d["actual_producer_readback_sha256"] == c["readbackSha256"]
        and d["actual_dll"] == {"path": c["dllPath"], "bytes": c["dllBytes"], "sha256": c["dllSha256"]}
        and d["producer_frame_sha256"] == sha(fr)
        and d["true_producer_approval_rehash"] == sha(ar)
        and d["notice_input_roster_sha256"] == f["actual_notice_input_roster_sha256"]
        and d["privately_preserved"] is True
        and d["producer_normal_cleanup"] is True
        and d["formalBindingCount"] == 0
        and d["actualRuntimeCertified"] is False
        and f["slot_key"] == a["slot_key"] == slot
        and f["mode"] == a["mode"] == "BUILD_COMPARE"
        and f["scope"] == a["scope"] == c["buildScope"]
        and a["candidate_input_manifest_sha256"] == sha(fr)
        and a["approved"] is True
        and a["no_formal_actions"] is True,
        "EXACT_PLPGSQL_HTTP_PRODUCER_DESCRIPTOR",
    )
    need(
        all(
            type(d[k]) is str and re.fullmatch("[a-f0-9]{64}", d[k])
            for k in (
                "producer_outer_sha256",
                "actual_inner_sha256",
                "actual_install_roster_sha256",
                "actual_producer_readback_sha256",
                "producer_effective_recipe_sha256",
            )
        )
        and all(type(d[k]) is int and d[k] > 0 for k in ("producer_outer_bytes", "actual_inner_bytes")),
        "EXACT_DESCRIPTOR_DIGESTS",
    )
    return d


def grant(d):
    return {
        "slot_key": d["slot_key"],
        "repository": REPO,
        "run": d["producer_run"],
        "artifact_id": d["producer_artifact_id"],
        "head": d["producer_head"],
        "outer_bytes": d["producer_outer_bytes"],
        "outer_sha256": d["producer_outer_sha256"],
        "descriptor_sha256": sha(packet(d)),
    }


def approved(root, slot, a, d):
    c = contract(root, slot)
    return (
        a.get("slot_key") == slot
        and a.get("mode") == "BOUNDED_RUNTIME_WITNESS"
        and a.get("scope") == c["scope"]
        and a.get("source_intake_mode") == c["intake"]
        and a.get("allow_pinned_source_get") is False
        and a.get("source_git_url") is None
        and a.get("source_commit") is None
        and a.get("allow_pinned_winflex_get") is False
        and a.get("winflex_url") is None
        and a.get("allow_pinned_curl_get") in (None, False)
        and a.get("allow_pinned_get") is True
        and a.get("sdk_url") == c["sdk"]["url"]
        and a.get("sdk_sha256") == c["sdk"]["sha256"]
        and a.get("allow_pinned_package_artifact_get") is True
        and a.get("package_artifact_grant") == grant(d)
        and a.get("no_other_external_get_or_public_output") is True
        and a.get("no_formal_actions") is True
        and a.get("private_diagnostic_output_only") is True
    )


def acquire(root, slot, work, d, fr, ar, approval, token):
    need(
        approved(root, slot, approval, d)
        and os.environ.get("GITHUB_REPOSITORY") == REPO
        and os.environ.get("GITHUB_REF") == REF
        and os.environ.get("GITHUB_RUN_ATTEMPT") == "1",
        "EXACT_RUNTIME_ARTIFACT_APPROVAL",
    )
    verify_descriptor(root, slot, d, fr, ar)
    need(type(token) is str and bool(token.strip()), "PACKAGE_ARTIFACT_READ_TOKEN_REQUIRED")
    c = contract(root, slot)
    run, art = c["ids"]
    ghdir = work / "private-pkg-artifact-gh"
    ghdir.mkdir(exist_ok=False)
    e = {
        k: v
        for k, v in os.environ.items()
        if not any(t in k.upper() for t in ("TOKEN", "SECRET", "PASSWORD", "CREDENTIAL", "GH_", "GITHUB_", "ACTIONS_"))
    }
    e.update(
        {
            "GH_TOKEN": token,
            "GH_HOST": "github.com",
            "GH_CONFIG_DIR": str(ghdir),
            "GH_PROMPT_DISABLED": "1",
            "GH_NO_UPDATE_NOTIFIER": "1",
            "GH_NO_EXTENSION_UPDATE_NOTIFIER": "1",
        }
    )

    def get(path):
        r = subprocess.run(["gh", "api", "--hostname", "github.com", "--method", "GET", path], capture_output=True, env=e, timeout=120)
        need(r.returncode == 0, "PINNED_PACKAGE_ARTIFACT_GET_FAILED")
        return r.stdout

    path = f"/repos/pgextwin/private-prep/actions/artifacts/{art}"
    meta = parse(get(path))
    actual = meta["workflow_run"]
    need(
        meta["id"] == art
        and meta["expired"] is False
        and actual["id"] == run
        and actual["head_sha"] == c["producerHead"]
        and meta["name"] == f"single-slot-final-{run}-a1"
        and meta["size_in_bytes"] == d["producer_outer_bytes"],
        "EXACT_PACKAGE_ARTIFACT_METADATA",
    )
    outer = get(path + "/zip")
    need(pair(outer) == [d["producer_outer_bytes"], d["producer_outer_sha256"]], "EXACT_PACKAGE_ARTIFACT_BYTES")
    loc = {
        "repository": REPO,
        "ref": REF,
        "slot": slot,
        "head": c["producerHead"],
        "run": run,
        "artifactId": art,
        "attempt": 1,
        "status": "completed",
        "conclusion": "success",
        "outerBytes": len(outer),
        "outerSha256": sha(outer),
        "readbackSha256": d["actual_producer_readback_sha256"],
    }
    need(output_reference(root, slot, outer, loc, fr, ar, d["true_producer_approval_rehash"]) == d, "ACTUAL_PACKAGE_ARTIFACT_REJOIN")
    with zipfile.ZipFile(io.BytesIO(outer)) as z:
        inner = z.read("unsigned-inner.zip")
    return inner, {
        "status": "ACTUAL_PINNED_PACKAGE_BYTES",
        "producerArtifactId": art,
        "producerRun": run,
        "actualOuterSha256": sha(outer),
        "actualInnerSha256": sha(inner),
        "descriptorSha256": sha(packet(d)),
        "outerInMemoryOnly": True,
        "formalBindingCount": 0,
    }


def install(root, pg, slot, inner, d):
    c = contract(root, slot)
    cmp, _ = b.generation_comparator(root)
    actual = cmp.inspect_bytes(inner)["install_members"]
    need(
        pair(inner) == [d["actual_inner_bytes"], d["actual_inner_sha256"]]
        and cmp.canonical(actual) == d["actual_install_roster_sha256"]
        and len(actual) == c["installMemberCount"]
        and actual[c["dllPath"]] == [c["dllBytes"], c["dllSha256"]],
        "ACTUAL_PACKAGE_INSTALL_BYTES",
    )
    with zipfile.ZipFile(io.BytesIO(inner)) as z:
        for n, x in actual.items():
            dst = pg / n
            need(dst.resolve().is_relative_to(pg.resolve()) and not dst.exists() and not dst.is_symlink(), "FRESH_OWNED_INSTALL_MEMBER")
            dst.parent.mkdir(exist_ok=True, parents=True)
            raw = z.read(n)
            need(pair(raw) == x, "ACTUAL_INSTALL_MEMBER_BYTES")
            with dst.open("xb") as f:
                f.write(raw)
    need(b.current_install_map(pg, actual) == actual, "ACTUAL_INSTALLED_MEMBERS_VERIFIED")
    return actual


def main():
    a = argparse.ArgumentParser()
    a.add_argument("op", choices=("output-reference",))
    a.add_argument("--slot", choices=SLOTS, required=True)
    for n in ("outer", "locator", "frame", "approval", "out"):
        a.add_argument("--" + n, type=pathlib.Path, required=True)
    a.add_argument("--true-approval-rehash", required=True)
    v = a.parse_args()
    d = output_reference(ROOT, v.slot, local(v.outer), parse(local(v.locator)), local(v.frame), local(v.approval), v.true_approval_rehash)
    with v.out.open("xb") as f:
        f.write(packet(d))
    print(json.dumps({"status": d["status"], "requiredArtifactGrant": grant(d), "formalBindingCount": 0}))


if __name__ == "__main__":
    main()
