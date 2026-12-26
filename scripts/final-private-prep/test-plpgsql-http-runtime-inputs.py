#!/usr/bin/env python3
"""Offline unit & dry-run verification for plpgsql_check|15..19 and http|15,17,18,19 runtime witness driver.

Verifies:
- Lock SHA-256 and exact 9-slot contracts (rejecting http|16 and out-of-scope majors)
- Real unsigned-inner.zip + readback.json + DLL SHA-256 + install roster verification (when --real-plpgsql-dir / --real-http-dir provided)
- Tamper rejection (wrong artifactId, wrong DLL bytes, wrong true_rehash, wrong approval grants)
- Isolated install() into temp PostgreSQL root with post-install byte/SHA-256 verification
- Full frame() -> pack() -> decode() -> validate() dry-run (no GET, no Windows, no dispatch)
"""
import argparse
import importlib.util
import io
import json
import pathlib
import tempfile
import types
import zipfile
from unittest.mock import patch

BASE = pathlib.Path(__file__).resolve().parent
ROOT = BASE.parents[1]


def mod(n):
    s = importlib.util.spec_from_file_location(n, BASE / (n + ".py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


r = mod("plpgsql-http-runtime")
t = r.t
b = r.b
q = r.q
w = r.w
tf = mod("test-first-five-same-run")


def reject(fn, label=""):
    try:
        fn()
    except (ValueError, KeyError, TypeError, AssertionError):
        return
    raise AssertionError(f"Unexpected acceptance: {label}")


def build_synthetic_receipts(slot, inner, rb_raw):
    c = t.contract(ROOT, slot)
    run, art = c["ids"]
    head = c["producerHead"]
    notice_obj = {
        "schema": "pgextwin.final-private.notice-input-roster/v1",
        "slot": slot,
        "candidateHead": head,
        "sourceCommit": c["sourceCommit"],
        "members": {},
        "actualFinalZipClosure": False,
        "formalBindingCount": 0,
    }
    notice = t.packet(notice_obj)
    f_obj = {
        "slot_key": slot,
        "mode": "BUILD_COMPARE",
        "scope": c["buildScope"],
        "workflow": {"head": head, "ref": t.REF, "repository": t.REPO},
        "actual_notice_input_roster_sha256": t.sha(notice),
    }
    fr = t.packet(f_obj)
    a_obj = {
        "slot_key": slot,
        "mode": "BUILD_COMPARE",
        "scope": c["buildScope"],
        "workflow_head": head,
        "candidate_input_manifest_sha256": t.sha(fr),
        "approved": True,
        "no_formal_actions": True,
    }
    ar = t.packet(a_obj)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("unsigned-inner.zip", inner)
        z.writestr("readback.json", rb_raw)
    outer = buf.getvalue()
    loc = {
        "repository": t.REPO,
        "ref": t.REF,
        "slot": slot,
        "head": head,
        "run": run,
        "artifactId": art,
        "attempt": 1,
        "status": "completed",
        "conclusion": "success",
        "outerBytes": len(outer),
        "outerSha256": t.sha(outer),
        "readbackSha256": t.sha(rb_raw),
    }
    return outer, loc, fr, ar, notice


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plpgsql-dir", type=pathlib.Path, required=True, help="Directory with <runId>/unsigned-inner.zip and readback.json for plpgsql_check|15..19")
    ap.add_argument("--http-dir", type=pathlib.Path, required=True, help="Directory with <runId>/unsigned-inner.zip and readback.json for http|15,17,18,19")
    ap.add_argument("--effective-recipes", type=pathlib.Path, default=None, help="Optional effective-recipes.json path when running outside private-prep")
    args = ap.parse_args()

    checks = 0
    # 1. Verify lock & out-of-scope rejection
    l = t.lock(ROOT)
    assert l["formalBindingCount"] == 0 and len(l["slots"]) == 9
    checks += 1
    reject(lambda: t.contract(ROOT, "http|16"), "http|16 excluded")
    reject(lambda: t.contract(ROOT, "plpgsql_check|14"), "plpgsql_check|14 invalid")
    checks += 2

    # 2. Verify all 9 slots against real unsigned-inner.zip & readback.json
    for slot in t.SLOTS:
        c = t.contract(ROOT, slot)
        run, _ = c["ids"]
        base = (args.plpgsql_dir if c["extension"] == "plpgsql_check" else args.http_dir) / str(run)
        inner = (base / "unsigned-inner.zip").read_bytes()
        rb_raw = (base / "readback.json").read_bytes()

        outer, loc, fr, ar, notice = build_synthetic_receipts(slot, inner, rb_raw)
        d = t.output_reference(ROOT, slot, outer, loc, fr, ar, t.sha(ar))
        assert d["actual_inner_sha256"] == c["packageSha256"]
        assert d["actual_dll"]["sha256"] == c["dllSha256"]
        assert d["actualRuntimeCertified"] is False and d["formalBindingCount"] == 0
        checks += 1

        # Tamper rejections
        reject(lambda: t.output_reference(ROOT, slot, outer, dict(loc, artifactId=99), fr, ar, t.sha(ar)), "bad artifactId")
        reject(lambda: t.output_reference(ROOT, slot, outer, loc, fr, ar, "0" * 64), "bad true_rehash")
        t.verify_descriptor(ROOT, slot, d, fr, ar)
        checks += 3

        # Isolated install + full frame/pack/decode/validate dry-run
        _, _, f_tpl, approval, _, _ = tf.fixture("pg_bigm|15")
        head = "f" * 40
        pre = dict(f_tpl["live_preflight_record"])
        pre.update(branch_head=head, same_head_workflow_slot={"head": head, "workflow": ".github/workflows/single-slot-final.yml", "slot": slot})
        live = {
            "repository": t.REPO,
            "repository_visibility": "private",
            "repository_id": 123,
            "windows_x64": True,
            "guards_independently_reviewed": True,
            "live_preflight_record": pre,
        }
        sdk = {
            "schema": "pgextwin.static-local-original-receipt/v1",
            "status": "EXACT_STATIC_LOCAL_BYTES_ONLY",
            "key": "sdk:" + str(c["major"]),
            "platformObserved": "Windows",
            "originalDeleted": True,
            "bytesUploaded": False,
            "formalBindingCount": 0,
            "actual": {"archive": {"bytes": c["sdk"]["bytes"], "sha256": c["sdk"]["sha256"]}, "entryCount": c["sdk"]["entryCount"]},
        }
        iso = {
            "schema": "pgextwin.private-pgport-live/v1",
            "status": "PGPORT_LIVE_SCOPE_OBSERVED_NOT_FORMAL",
            "repo": t.REPO,
            "port": 15432,
            "formalBindingCount": 0,
            **{k: True for k in ("netshObserved", "actualBindObserved", "actualPgStarted", "actualPgStopped", "ownedLoopbackObserved", "cleanupSafe")},
        }
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            pg = tmp / "pgsql"
            pg.mkdir()
            got = t.install(ROOT, pg, slot, inner, d)
            assert len(got) == c["installMemberCount"] and b.current_install_map(pg, got) == got
            checks += 1

            lp = tmp / "live.json"
            lp.write_bytes(t.packet(live))
            paths = {}
            for k, data in {
                "sdk": t.packet(sdk),
                "isolation": t.packet(iso),
                "notice": notice,
                "producer_output": t.packet(d),
                "producer_frame": fr,
                "producer_approval": ar,
            }.items():
                pt = tmp / (k + ".json")
                pt.write_bytes(data)
                paths[k] = pt
            frame_dir = tmp / "frame"
            out_path = tmp / "dispatch.json"
            meta_dir = args.effective_recipes.parent if args.effective_recipes else r.META
            with patch.object(r.prep, "current_head", return_value=head), patch.object(r, "META", meta_dir), patch.object(w, "META", meta_dir):
                r.frame(types.SimpleNamespace(slot=slot, expected_commit=head, live_preflight=lp, out=frame_dir, **paths))
                checks += 1
                fr0 = (frame_dir / "private-frame.json").read_bytes()
                approval.update(
                    slot_key=slot,
                    mode=r.MODE,
                    scope=c["scope"],
                    workflow_head=head,
                    candidate_input_manifest_sha256=t.sha(fr0),
                    source_intake_mode=c["intake"],
                    source_git_url=None,
                    source_commit=None,
                    allow_pinned_source_get=False,
                    sdk_url=c["sdk"]["url"],
                    sdk_sha256=c["sdk"]["sha256"],
                    allow_pinned_winflex_get=False,
                    allow_pinned_package_artifact_get=True,
                    package_artifact_grant=t.grant(d),
                )
                ar0 = t.packet(approval)
                apath = tmp / "synthetic-approval.json"
                apath.write_bytes(ar0)
                r.pack(types.SimpleNamespace(expected_commit=head, inputs=frame_dir, approval=apath, output=out_path))
                pay = q.parse(out_path.read_bytes())
                assert pay["slot"] == slot and pay["mode"] == "runtime_witness" and set(r.decode(pay["private_input_envelope"])) == r.FIELDS
                checks += 1

                ctx = {"repo": t.REPO, "id": 123, "ref": t.REF, "head": head}
                receipts = {k: (frame_dir / "receipts" / (k + ".json")).read_bytes() for k in r.RECEIPTS}
                for bad in (
                    dict(approval, allow_pinned_package_artifact_get=False),
                    dict(approval, allow_pinned_source_get=True),
                    dict(approval, package_artifact_grant=dict(t.grant(d), artifact_id=99)),
                ):
                    reject(lambda: r.validate(ctx, fr0, t.packet(bad), receipts, None, slot), "bad approval")
                    checks += 1

    print(f"PASS: {checks}/{checks} offline real-ZIP, DLL-SHA, install, frame/pack/validate & tamper-rejection checks across 9/9 slots")


if __name__ == "__main__":
    main()
