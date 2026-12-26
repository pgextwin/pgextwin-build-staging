#!/usr/bin/env python3
"""Read-only original archive join and pre-approval package pointers. No extraction or dispatch."""
import argparse
import importlib
import io
import json
from pathlib import Path
import stat
import types
import zipfile

s = importlib.import_module("bridge-scoped-inputs")
need, sha = s.need, s.w.sha
RB, INNER = "readback.json", "unsigned-inner.zip"


def members(raw, limits):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        need(len(z.infolist()) == len(limits) and set(z.namelist()) == set(limits), "EXACT_MEMBERS")
        result = {}
        for info in z.infolist():
            name = info.filename
            need(info.orig_filename == name and not info.flag_bits & 1
                 and stat.S_IFMT(info.external_attr >> 16) in (0, stat.S_IFREG)
                 and 0 < info.file_size <= limits[name], "BOUNDED_ORIGINAL")
            result[name] = z.read(info)
        return result


def triplet(batch, builder, metadata, paths):
    """Use independent Actions metadata for all three uploads, never re-ZIP a member."""
    tags = {"combined": "", "readback": "readback-", "package": "package-"}
    need(len(metadata) == 3 and len({x["id"] for x in metadata}) == 3, "THREE_ORIGINAL_IDS")
    run = metadata[0]["workflow_run"]
    need(batch.positive_int(run["id"]) and batch.positive_int(run["repository_id"])
         and run["head_repository_id"] == run["repository_id"] and batch.is_head(run["head_sha"]),
         "INDEPENDENT_RUN")
    by_name = {x["name"]: x for x in metadata}
    raw, ids = {}, {}
    for key, tag in tags.items():
        item = by_name[f"single-slot-final-{tag}{run['id']}-a1"]
        need(item["workflow_run"] == run and batch.positive_int(item["id"]), "DIFFERENT_RUN")
        ids[key] = item["id"]
        raw[key] = batch.read(paths[key], batch.MAX_JSON + batch.MAX_PACKAGE if key != "readback"
                              else batch.MAX_JSON)
        need(batch.int_eq(item["size_in_bytes"], len(raw[key]))
             and item["digest"] == "sha256:" + sha(raw[key]), "ARTIFACT_OUTER_DRIFT")
    pair = members(raw["combined"], {RB: batch.MAX_JSON, INNER: batch.MAX_PACKAGE})
    separate = members(raw["package"], {INNER: batch.MAX_PACKAGE})
    record = by_name[f"single-slot-final-readback-{run['id']}-a1"]
    d, digest = builder.receipt(raw["readback"], dict(artifactBytes=record["size_in_bytes"],
                                                     artifactSha256=record["digest"][7:]))
    need(pair[RB] == members(raw["readback"], {RB: batch.MAX_JSON})[RB]
         and pair[INNER] == separate[INNER], "ORIGINAL_MEMBER_DRIFT")
    stage = d["stage"]
    need(d["run"] == str(run["id"]) and d["commit"] == run["head_sha"]
         and d["ref"] == "refs/heads/" + run["head_branch"] and d["repo"] == s.REPO
         and batch.int_eq(d["attempt"], 1) and batch.int_eq(d["formalBindingCount"], 0)
         and stage["packageSha256"] == sha(pair[INNER])
         and batch.int_eq(stage["packageBytes"], len(pair[INNER])), "READBACK_PACKAGE_RUN")
    return dict(slot=d["slot"], run=run["id"], artifactIds=ids, readbackSha256=digest,
                packageSha256=sha(pair[INNER]), outerSha256={k: sha(v) for k, v in raw.items()},
                status="ORIGINAL_LAYOUT_ONLY", formalBindingCount=0)


def join_producer(batch, layout, folder, rollover_path):
    """Link the original combined locator to the split archives via unchanged #853."""
    code = batch.read(rollover_path.absolute(), batch.MAX_JSON)
    need(sha(code) == "52ac1ed0fd60f5c72bdc4b222853712636a47cd5b4c625b3cc4d7744633dbaf1",
         "UNCHANGED_853_REQUIRED")
    rollover = types.ModuleType("rollover")
    exec(compile(code, "prepare-bridge-producer-rollover.py", "exec"), rollover.__dict__)
    slot = layout["slot"]
    need(slot in skeleton(s.w.fixed_plan())["providers"], "BRIDGE_BUILD_ONLY")
    observed = rollover.original(s.ROOT, s.prep.q.bridge_helper(), s.prep.q, slot, folder)
    rollover.require_wire(observed)
    loc = observed["locator"]
    need(loc["run"] == layout["run"] and loc["artifactId"] == layout["artifactIds"]["combined"]
         and loc["outerSha256"] == layout["outerSha256"]["combined"]
         and loc["readbackSha256"] == layout["readbackSha256"], "DIFFERENT_ORIGINAL_PAIR")
    return dict(layout, status="ORIGINAL_853_AND_SPLIT_MEMBERS_ONLY")


def skeleton(plan):
    out = dict(providers={}, consumers={}, sdkReceipts={str(n): None for n in range(15, 19)})
    for row, mode in s.operations(plan):
        slot = row["slot_key"]
        entry = dict(package=None, genuineApprovalSha256=None, receiptFiles=dict.fromkeys(sorted(s.local.FILES)))
        if mode == s.BUILD:
            entry.update(producerFrame=None, producerApproval=None, producerRunRecord=None, producerReadbackZip=None)
            out["providers"][slot] = entry
        else:
            entry.update(frame=None, approval=None, readback=None, identity=None)
            if mode == s.OWN:
                entry.update(ownProducerReadback=None, ownProducerApproval=None, ownGenuineProducerApprovalSha256=None)
            out["consumers"][slot] = entry
    return out


def pointers(batch, bridge, builder, build, inputs, slot, mode):
    """Project only reviewed producer hashes and independently retained own bytes.
    Preservation and provenance assertions stay with the private operator.
    """
    row = next(row for row, kind in s.operations(build[3]) if kind == mode and row["slot_key"] == slot)
    producers = dict(inputs, consumers={})
    callback = batch.connected_reviewer(bridge, builder, build, producers)
    checked = batch.final_review(bridge, producers, callback)

    def provider(key):
        facts = checked["providerInputs"][key]
        need(facts["status"] == "ACTUAL_PROVIDER_INPUT_REVIEWABLE", "CONNECTED_PRODUCER_REQUIRED")
        return dict(actual_inner_sha256=facts["innerSha256"],
                    actual_install_roster_sha256=facts["installRosterSha256"],
                    actual_producer_readback_sha256=facts["producerReadbackSha256"],
                    true_producer_approval_rehash=facts["producerApprovalSha256"])

    result = {"provider_inputs": []}
    for key in row["depends_on_provider_slots"]:
        p = provider(key)
        result["provider_inputs"].append(dict(provider_slot_key=key,
            actual_final_inner_sha256=p["actual_inner_sha256"],
            actual_final_install_roster_sha256=p["actual_install_roster_sha256"],
            producer_readback_sha256=p["actual_producer_readback_sha256"],
            true_producer_approval_rehash=p["true_producer_approval_rehash"],
            producer_normal_cleanup=True, privately_preserved=None))
    if mode == s.RECORD:
        result["actual_final_package"] = dict(provider(slot), privately_preserved=None)
    elif mode == s.OWN:
        # These eight packages have independent ordinary producers, outside #622.
        # Require their separately reviewed digest tuple, never derive an approval from a runtime.
        v = inputs["consumers"][slot]
        inner = batch.read(v["package"], batch.MAX_PACKAGE)
        pr = batch.read(v["ownProducerReadback"], batch.MAX_JSON)
        ar = batch.read(v["ownProducerApproval"], batch.MAX_JSON)
        need(sha(ar) == v["ownGenuineProducerApprovalSha256"], "OWN_APPROVAL_DRIFT")
        pcmp = bridge[0]
        closed = pcmp.closed_roster(inner, allow_dirs=True)
        install = {k: val for k, val in closed.items() if pcmp.INSTALL.fullmatch(k)}
        need(install, "OWN_INSTALL_REQUIRED")
        result["actual_final_package"] = dict(actual_inner_sha256=sha(inner),
            actual_install_roster_sha256=batch.canon(install), actual_producer_readback_sha256=sha(pr),
            true_producer_approval_rehash=sha(ar), privately_preserved=None)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reviewer-662", type=Path, required=True)
    parser.add_argument("--reviewed-inputs", type=Path, required=True)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("skeleton")
    z = sub.add_parser("triplet")
    for key in ("artifacts", "combined", "readback", "package"):
        z.add_argument("--" + key, type=Path, required=True)
    z.add_argument("--original-853", type=Path)
    z.add_argument("--rollover-853", type=Path)
    p = sub.add_parser("pointers")
    p.add_argument("--files", type=Path, required=True)
    p.add_argument("--slot", required=True)
    p.add_argument("--mode", choices=[s.BUILD, s.RECORD, s.OWN], required=True)
    p.add_argument("--reviewed-own", type=Path)
    a = parser.parse_args()
    try:
        batch, builder, bridge, build, _ = s.local.contracts(a.reviewer_662, a.reviewed_inputs)

        def read(path):
            return batch.parse(batch.read(path.absolute(), batch.MAX_JSON))

        if a.action == "triplet":
            out = triplet(batch, builder, read(a.artifacts)["artifacts"],
                          {k: getattr(a, k).absolute() for k in ("combined", "readback", "package")})
            if a.original_853 or a.rollover_853:
                need(a.original_853 and a.rollover_853, "BOTH_853_ARGUMENTS_REQUIRED")
                out = join_producer(batch, out, a.original_853, a.rollover_853)
        elif a.action == "skeleton":
            out = skeleton(build[3])
        else:
            out = pointers(batch, bridge, builder, build, read(a.files), a.slot, a.mode)
            if a.mode == s.OWN:
                need(a.reviewed_own is not None, "INDEPENDENT_OWN_REVIEW_REQUIRED")
                own = read(a.reviewed_own)
                expected = dict(out["actual_final_package"])
                del expected["privately_preserved"]
                need(own == dict(slot_key=a.slot, **expected), "OWN_REVIEW_MISMATCH")
            print(json.dumps(dict(status="PRE_APPROVAL_POINTERS_ONLY", slot=a.slot, mode=a.mode,
                                  fields=out, formalBindingCount=0), sort_keys=True))
            return 0
        print(json.dumps(out, indent=2, sort_keys=True))
        return 0
    except (OSError, ValueError, TypeError, KeyError, IndexError, StopIteration, AttributeError, zipfile.BadZipFile):
        print(json.dumps(dict(status="HOLD_ORIGINALS_OR_REVIEW_REQUIRED", formalBindingCount=0)))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
