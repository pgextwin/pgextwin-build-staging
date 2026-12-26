#!/usr/bin/env python3
"""Exact 61 reviewed NOTICE ordinary-slot diagnostic BUILD_COMPARE routes.
Derived from pgextwin/pgextwin-build-staging PR #815 (HEAD 6d60d56d0a1049c262ad175a58ea599df2e3166e)
supply-61.csv. No acquisition without fresh genuine per-slot approval, no runtime witness,
no ordinary finalizer, and no formal binding (formalBindingCount=0).
"""
import argparse, importlib.util, io, json, pathlib, zipfile
BASE = pathlib.Path(__file__).resolve().parent
ROOT = BASE.parents[1]
MANIFEST_REL = pathlib.Path("metadata/final-private-prep/notice-61-slot-manifest.json")
MANIFEST_BYTES = 112470
MANIFEST_SHA256 = "8661519e577c95dcfb92556015a16fbb9e01bd3c9c10e9234bc503002b7a8295"
SLOTS = (
    "h3|15", "h3|16", "h3|17", "h3|18", "h3|19",
    "hypopg|15", "hypopg|16", "hypopg|17", "hypopg|18", "hypopg|19",
    "odbc_fdw|15", "odbc_fdw|16", "odbc_fdw|17", "odbc_fdw|18", "odbc_fdw|19",
    "orafce|15", "orafce|16", "orafce|17", "orafce|18", "orafce|19",
    "pg_cron|19",
    "pg_show_plans|15", "pg_show_plans|16", "pg_show_plans|17", "pg_show_plans|18", "pg_show_plans|19",
    "pg_squeeze|15", "pg_squeeze|16", "pg_squeeze|17", "pg_squeeze|18", "pg_squeeze|19",
    "pg_stat_monitor|15", "pg_stat_monitor|16", "pg_stat_monitor|17", "pg_stat_monitor|18", "pg_stat_monitor|19",
    "pglogical|15", "pglogical|16", "pglogical|17", "pglogical|18", "pglogical|19",
    "pgmq|15", "pgmq|16", "pgmq|17", "pgmq|18", "pgmq|19",
    "pgq|15", "pgq|16", "pgq|17", "pgq|18", "pgq|19",
    "pldebugger|15", "pldebugger|16", "pldebugger|17", "pldebugger|18", "pldebugger|19",
    "set_user|15", "set_user|16", "set_user|17", "set_user|18", "set_user|19",
)
MESON_NINJA_SLOTS = tuple(s for s in SLOTS if s.startswith(("orafce|", "pg_stat_monitor|")))
H3_SLOTS = tuple(s for s in SLOTS if s.startswith("h3|"))


def _mod(path):
    s = importlib.util.spec_from_file_location(path.stem, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


b = _mod(BASE / "bridge-first-inputs.py")
need = b.need
sha = b.sha
fact = b.fact
local = b.local
parse = b.parse
canon = b.canon
_CACHE = {}


def manifest(root=ROOT):
    key = str(pathlib.Path(root).resolve())
    if key in _CACHE:
        return _CACHE[key]
    p = pathlib.Path(root) / MANIFEST_REL
    raw = local(p)
    need(len(raw) == MANIFEST_BYTES and sha(raw) == MANIFEST_SHA256, "EXACT_NOTICE_61_MANIFEST")
    obj = parse(raw)
    need(
        obj.get("schema") == "pgextwin.notice-61-single-slot-manifest/v1"
        and obj.get("formalBindingCount") == 0
        and len(obj.get("slots", [])) == 61
        and tuple(x["slot_key"] for x in obj["slots"]) == SLOTS,
        "EXACT_NOTICE_61_MANIFEST_ROSTER",
    )
    by_slot = {x["slot_key"]: x for x in obj["slots"]}
    _CACHE[key] = (obj, by_slot)
    return obj, by_slot


def route(slot, root=ROOT):
    need(slot in SLOTS, "EXACT_NOTICE_61_REVIEWED_SLOT")
    _, by_slot = manifest(root)
    x = by_slot[slot]
    major = x["pg_major"]
    u, s = b.PROVIDER_SDK_PINS[major]
    need(x["sdk_url"] == u and x["sdk_sha256"] == s, "EXACT_NOTICE_61_SDK_PIN")
    return {
        "slot": slot,
        "extension": x["extension"],
        "major": major,
        "mode": x["source_intake_mode"],
        "source_url": x["source_git_url"],
        "source_commit": x["source_commit"],
        "source_tar_sha256": None,
        "sdk_url": u,
        "sdk_sha256": s,
        "needsWinflex": False,
        "adapter_external_fetch_kind": x["adapter_external_fetch_kind"],
    }


def slot_row(plan, specs, slot, root=ROOT):
    r = route(slot, root)
    obj, by_slot = manifest(root)
    x = by_slot[slot]
    ext_meta = obj["extensions"][x["extension"]]
    n = r["major"]
    # Verify disjointness from priority actions and exact match in otherSlots.
    need(not any(a["slot_key"] == slot for a in plan["actions"]), "NOTICE_61_DISJOINT_FROM_PRIORITY")
    matches = [o for o in plan["otherSlots"] if o["slot_key"] == slot]
    need(len(matches) == 1, "EXACT_NOTICE_61_ORDINARY_PLAN_SLOT")
    o = matches[0]
    sdk = specs["sdk:" + str(n)]
    need(
        o["extension"] == x["extension"]
        and o["pgMajor"] == n
        and o["pgVersion"] == sdk["version"] == x["pg_version"]
        and o["sourceCommit"] == x["source_commit"] == ext_meta["sourceCommit"]
        and o["ref"] == x["source_ref"] == ext_meta["ref"]
        and o["manifest"] == ext_meta["manifestPath"]
        and o["knownAdditionalHOLD"] is None
        and sdk["sha256"] == r["sdk_sha256"]
        and sdk["bytes"] == x["sdk_bytes"]
        and sdk["entryCount"] == x["sdk_entry_count"],
        "EXACT_NOTICE_61_PLAN_SOURCE_SDK",
    )
    return {
        "slot_key": slot,
        "extension": x["extension"],
        "pg_major": n,
        "pg_version": sdk["version"],
        "kind": "BUILD_COMPARE",
        "planned_scope": x["planned_scope"],
        "selected_SDK_edge": False,
        "candidate_source": {"upstreamCommit": x["source_commit"]},
        "sdk_expected": {
            "bytes": sdk["bytes"],
            "sha256": sdk["sha256"],
            "entryCount": sdk["entryCount"],
        },
        "depends_on_provider_slots": [],
    }


def extra_approved(a, slot, root=ROOT):
    obj, by_slot = manifest(root)
    need(slot in SLOTS, "EXACT_NOTICE_61_REVIEWED_SLOT")
    x = by_slot[slot]
    no_provider_artifacts = (
        a.get("allow_pinned_provider_artifact_get") in (None, False)
        and a.get("allow_pinned_record_artifact_get") in (None, False)
        and a.get("allow_pinned_timeseries_provider_artifact_get") in (None, False)
    )
    if not no_provider_artifacts:
        return False
    kind = x["adapter_external_fetch_kind"]
    if kind == "meson-ninja-pypi-wheels":
        return (
            a.get("allow_pinned_meson_ninja_get") is True
            and a.get("meson_ninja_pins") == obj["mesonNinjaPins"]
            and a.get("allow_pinned_h3_core_fetch_get") in (None, False)
            and a.get("h3_core_pin") is None
        )
    if kind == "h3-core-cmake-fetchcontent":
        return (
            a.get("allow_pinned_h3_core_fetch_get") is True
            and a.get("h3_core_pin") == obj["h3CorePin"]
            and a.get("allow_pinned_meson_ninja_get") in (None, False)
            and a.get("meson_ninja_pins") is None
        )
    return (
        a.get("allow_pinned_meson_ninja_get") in (None, False)
        and a.get("meson_ninja_pins") is None
        and a.get("allow_pinned_h3_core_fetch_get") in (None, False)
        and a.get("h3_core_pin") is None
    )


def planned_reference(root, slot):
    obj, by_slot = manifest(root)
    need(slot in SLOTS, "EXACT_NOTICE_61_REVIEWED_SLOT")
    x = by_slot[slot]
    em = obj["extensions"][x["extension"]]
    ext_dir = pathlib.Path(root) / "build/extensions" / x["extension"]
    m_raw = local(ext_dir / "extension.json")
    need(fact(m_raw) == em["manifest"], "EXACT_NOTICE_61_CANDIDATE_MANIFEST")
    m = parse(m_raw)
    need(
        m["name"] == x["extension"]
        and m["upstream"] == {
            "repository": em["repository"],
            "ref": em["ref"],
            "version": em["version"],
            "commit": em["sourceCommit"],
        }
        and m["build"] == {"distribution": em["distribution"]}
        and m["license"]["verifyAgainstUpstream"] is True,
        "EXACT_NOTICE_61_MANIFEST_IDENTITY",
    )
    adapter_fact = None
    if em["adapter"] is not None:
        need(m.get("adapter") == {"path": em["adapter"]["path"]}, "EXACT_NOTICE_61_ADAPTER_DECL")
        a_raw = local(ext_dir / em["adapter"]["path"])
        adapter_fact = fact(a_raw)
        need(
            adapter_fact == {"bytes": em["adapter"]["bytes"], "sha256": em["adapter"]["sha256"]},
            "EXACT_NOTICE_61_ADAPTER_BYTES",
        )
    else:
        need("adapter" not in m, "EXACT_NOTICE_61_SQL_ONLY_NO_ADAPTER")

    obs = {}
    for rel, expected in sorted(em["noticeFiles"].items()):
        raw = local(ext_dir / rel)
        need(
            fact(raw) == {"bytes": expected["bytes"], "sha256": expected["sha256"]},
            "EXACT_NOTICE_61_NOTICE_FILE_BYTES",
        )
        obs[rel] = {"origin": expected["origin"], **fact(raw)}

    ref = {
        "schema": "pgextwin.notice-61.planned-fixed-git-reference/v1",
        "status": "PLANNED_FIXED_COMMIT_NOT_ACQUIRED",
        "slot": slot,
        "sourceGitUrl": em["sourceGitUrl"],
        "sourceCommit": em["sourceCommit"],
        "candidateManifest": fact(m_raw),
        "noticeInputRoster": obs,
        "notice61ManifestSha256": MANIFEST_SHA256,
        "adapterExternalFetchKind": em["adapterExternalFetchKind"],
        "actualGitCheckoutVerified": False,
        "sourceArchive": None,
        "sourceRoster": None,
        "formalBindingCount": 0,
    }
    if adapter_fact is not None:
        ref["candidateAdapter"] = adapter_fact
    if em["adapterExternalFetchKind"] == "meson-ninja-pypi-wheels":
        ref["requiredMesonNinjaPins"] = obj["mesonNinjaPins"]
    elif em["adapterExternalFetchKind"] == "h3-core-cmake-fetchcontent":
        ref["requiredH3CorePin"] = obj["h3CorePin"]
    return ref


def source_reference(root, obj, slot):
    need(obj == planned_reference(root, slot), "EXACT_NOTICE_61_PLANNED_SOURCE_REFERENCE")
    return obj


def notice_reference(root, source, notice, slot):
    ref = source_reference(root, source, slot)
    obs = ref["noticeInputRoster"]
    need(
        notice["members"] == obs
        and notice["slot"] == slot
        and notice["sourceCommit"] == ref["sourceCommit"]
        and notice["actualFinalZipClosure"] is False,
        "EXACT_NOTICE_61_NOTICE_INPUT_ROSTER",
    )
    return obs


def acquire_source(root, work, prior, slot, git):
    source_reference(root, prior, slot)
    obj, by_slot = manifest(root)
    x = by_slot[slot]
    em = obj["extensions"][x["extension"]]
    up = pathlib.Path(work) / "upstream"
    up.mkdir(exist_ok=False)
    git(up, "init", "--quiet")
    git(
        up,
        "fetch",
        "--quiet",
        "--depth=1",
        "--no-tags",
        "--no-recurse-submodules",
        em["sourceGitUrl"],
        em["sourceCommit"],
        timeout=180,
    )
    git(up, "checkout", "--quiet", "--detach", em["sourceCommit"])
    tree, roster = b.verify_git_tree(up, em["sourceCommit"], git)
    ext_dir = pathlib.Path(root) / "build/extensions" / x["extension"]
    verified_upstream = {}
    for rel, info in sorted(em["noticeFiles"].items()):
        up_path = info.get("upstreamPath")
        if up_path is not None:
            need(up_path in roster, "ACTUAL_NOTICE_61_UPSTREAM_LICENSE_MISSING")
            up_bytes = local(up / up_path)
            marker = info.get("upstreamStartMarker")
            if marker is not None:
                offset = up_bytes.find(marker.encode("utf-8"))
                need(offset >= 0, "ACTUAL_NOTICE_61_UPSTREAM_START_MARKER_MISSING")
                sliced = up_bytes[offset:]
            else:
                sliced = up_bytes
            need(sliced == local(ext_dir / rel), "ACTUAL_NOTICE_61_UPSTREAM_LICENSE_BYTES")
            verified_upstream[rel] = {"upstreamPath": up_path, **fact(sliced)}
    return up, {
        "status": "ACTUAL_PINNED_GIT_TREE_CHECKOUT_MATCH",
        "actualGitCheckoutVerified": True,
        "actualCommit": em["sourceCommit"],
        "actualTree": tree,
        "matchedSourceFiles": len(roster),
        "sourceRosterSha256": sha(canon(roster)),
        "plannedSourceReferenceSha256": sha(canon(prior) + b"\n"),
        "verifiedUpstreamNoticeFiles": verified_upstream,
        "formalBindingCount": 0,
    }


def observe_diagnostic(root, slot, raw, source, readback):
    obj, by_slot = manifest(root)
    x = by_slot[slot]
    em = obj["extensions"][x["extension"]]
    s = readback["stage"]
    need(
        readback.get("schema") == "pgextwin.final-private-build-readback/v1"
        and readback.get("slot") == slot
        and readback.get("mode") == "BUILD_COMPARE"
        and readback.get("formalBindingCount") == 0
        and s.get("packageBytes") == len(raw)
        and s.get("packageSha256") == sha(raw)
        and source.get("actualGitCheckoutVerified") is True
        and source.get("actualCommit") == em["sourceCommit"],
        "ACTUAL_NOTICE_61_UNSIGNED_DIAGNOSTIC_IDENTITY",
    )
    ext_dir = pathlib.Path(root) / "build/extensions" / x["extension"]
    verified_members = {}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        need(z.testzip() is None, "ACTUAL_NOTICE_61_ZIP_CRC")
        names = set(z.namelist())
        need("PACKAGE-INFO.json" in names, "ACTUAL_NOTICE_61_DIAGNOSTIC_INFO_REQUIRED")
        info = parse(z.read("PACKAGE-INFO.json"))
        need(
            info == {
                "schema": "pgextwin.unsigned-diagnostic-package/v1",
                "extension": x["extension"],
                "upstreamCommit": em["sourceCommit"],
                "postgresql": {
                    "major": x["pg_major"],
                    "version": x["pg_version"],
                    "distribution": "EDB binaries",
                    "archiveSha256": s["sdkSha256"],
                },
                "candidateHead": readback["commit"],
                "formalBindingCount": 0,
                "runtimeExecuted": False,
            },
            "ACTUAL_NOTICE_61_DIAGNOSTIC_METADATA_IDENTITY",
        )
        for dest, rel in sorted(em["noticeZipDestinations"].items()):
            need(dest in names, "ACTUAL_NOTICE_61_ZIP_NOTICE_MEMBER_MISSING")
            actual_bytes = z.read(dest)
            expected_bytes = local(ext_dir / rel)
            need(actual_bytes == expected_bytes, "ACTUAL_NOTICE_61_ZIP_NOTICE_MEMBER_BYTES")
            verified_members[dest] = fact(actual_bytes)
        member_count = len(z.infolist())
    return {
        "status": "MATCH_NOTICE_61_DECLARED_NOTICE_MEMBERS_DIAGNOSTIC_ONLY",
        "slot": slot,
        "actualUnsignedInner": {"bytes": len(raw), "sha256": sha(raw)},
        "zipMemberCount": member_count,
        "verifiedNoticeMembers": verified_members,
        "diagnosticPackageMetadataVerified": True,
        "actualFinalNoticeClosure": False,
        "actualFinalMetadataBinding": False,
        "actualRuntimeCertified": False,
        "formalBindingCount": 0,
    }


def main():
    a = argparse.ArgumentParser()
    a.add_argument("op", choices=("source-reference",))
    a.add_argument("--slot", choices=SLOTS, required=True)
    a.add_argument("--out", type=pathlib.Path, required=True)
    v = a.parse_args()
    obj = planned_reference(ROOT, v.slot)
    raw = canon(obj) + b"\n"
    with v.out.open("xb") as f:
        f.write(raw)
    summary = {
        "slot": v.slot,
        "status": obj["status"],
        "sha256": sha(raw),
        "adapterExternalFetchKind": obj["adapterExternalFetchKind"],
        "formalBindingCount": 0,
    }
    if "requiredMesonNinjaPins" in obj:
        summary["requiredMesonNinjaPins"] = obj["requiredMesonNinjaPins"]
    if "requiredH3CorePin" in obj:
        summary["requiredH3CorePin"] = obj["requiredH3CorePin"]
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
