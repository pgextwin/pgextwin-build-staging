#!/usr/bin/env python3
"""Local-only synthetic regression for Q3C PG15-19 standard-route same-Run intake,
control-lock binding, dispatch pack generation, and fail-closed rejections.
No network GET, Windows run, approval creation, or workflow dispatch.
"""
import base64, copy, importlib.util, json, pathlib, shutil, subprocess, sys, tempfile, time, types

BASE = pathlib.Path(__file__).resolve().parent
REPO = BASE.parents[1]


def load_mod(path, name):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def check(cond, name):
    if not cond:
        raise AssertionError(name)


def reject(fn, name):
    try:
        fn()
    except (ValueError, KeyError, TypeError, AssertionError):
        return
    raise AssertionError(f"expected rejection: {name}")


def setup_synthetic_repo(tmp):
    """Build a self-contained synthetic private-prep worktree with all 35 Q3C
    build/ control files, reviewed metadata, and a real git commit HEAD."""
    root = tmp / "repo"
    root.mkdir()
    shutil.copytree(REPO / "scripts/final-private-prep", root / "scripts/final-private-prep")
    shutil.copytree(REPO / "metadata/final-private-prep", root / "metadata/final-private-prep")
    (root / ".github/workflows").mkdir(parents=True)
    for wf in ("single-slot-final.yml", "build-extension.yml", "central-extension-attested.yml"):
        shutil.copy2(REPO / ".github/workflows" / wf, root / ".github/workflows" / wf)

    # Materialize build/ with all 35 Q3C correspondingBuildFiles.
    manifest = json.loads((REPO / "build/extensions/q3c/corresponding-source.json").read_bytes())
    build_root = root / "build"
    for rel in manifest["correspondingBuildFiles"]:
        dst = build_root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        src = REPO / "build" / rel
        if src.is_file():
            shutil.copy2(src, dst)
        elif rel == "extensions/q3c/licenses/COPYING":
            # Synthetic placeholder only for local layout/notice check when not present in staging overlay.
            dst.write_bytes(b"COPYING-PLACEHOLDER\n")
        elif rel == "extensions/q3c/extension.json":
            notice_sha = "6d967ac8e2dc47bfc1bb59f4d90c274c965668ce35f1483cedd1245c0c79b74d"
            dst.write_text(json.dumps({
                "schemaVersion": 1,
                "name": "q3c",
                "upstream": {"repository": "segasai/q3c", "ref": "v2.0.6", "version": "2.0.6", "commit": "36a237667878cb8e8ece5fe98cc0d703cb056a28"},
                "license": {
                    "verifyAgainstUpstream": True,
                    "files": [
                        {"repositoryPath": "licenses/COPYING", "upstreamPath": "COPYING"},
                        {"repositoryPath": "licenses/NOTICE", "origin": "packaging", "sha256": notice_sha},
                    ],
                },
            }, indent=2) + "\n", encoding="utf-8")
        elif rel == "extensions/q3c/exports.json":
            dst.write_text(json.dumps({"functions": ["pgq3c_get_version"]}) + "\n", encoding="utf-8")
        else:
            dst.write_text(f"# synthetic {rel}\n", encoding="utf-8")

    # Align synthetic COPYING hash inside synthetic manifest only for local test isolation.
    # First verify the real repo manifest has the exact 69-file/35-file contract.
    check(len(manifest["upstreamFilesSHA256"]) == 69, "real manifest 69 upstream")
    check(len(manifest["correspondingBuildFiles"]) == 35, "real manifest 35 controls")
    q3_real = load_mod(BASE / "q3c-same-run-intake.py", "q3_real")
    copying_raw = (build_root / "extensions/q3c/licenses/COPYING").read_bytes()
    manifest["upstreamFilesSHA256"]["COPYING"] = q3_real.sha(copying_raw)
    (build_root / "extensions/q3c/corresponding-source.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    # Build synthetic 296-slot effective-recipes.json matching slot-plan.json + host-original-lock.json.
    plan = json.loads((root / "metadata/final-private-prep/slot-plan.json").read_bytes())
    lock = json.loads((root / "metadata/final-private-prep/host-original-lock.json").read_bytes())
    sdks = {s["key"]: s for s in lock["hostOriginalSpecs"] if s["kind"] == "sdk"}
    q3c_manifest_sha = q3_real.sha((build_root / "extensions/q3c/extension.json").read_bytes())
    slots = []
    for r in plan["actions"]:
        slots.append({
            "slot_key": r["slot_key"],
            "pg_major": r["pg_major"],
            "pg_version": r["pg_version"],
            "extension": r["extension"],
            "upstream_commit": r["candidate_source"]["upstreamCommit"],
            "expected_sdk_sha256": r["sdk_expected"]["sha256"],
            "expected_sdk_bytes": r["sdk_expected"]["bytes"],
            "effective_recipe_sha256": q3_real.sha(r["slot_key"].encode()),
            "manifest_sha256": "0" * 64,
            "recipe_path": f"extensions/{r['extension']}/extension.json",
        })
    for r in plan["otherSlots"]:
        s = sdks[f"sdk:{r['pgMajor']}"]
        slots.append({
            "slot_key": r["slot_key"],
            "pg_major": r["pgMajor"],
            "pg_version": r["pgVersion"],
            "extension": r["extension"],
            "upstream_commit": r["sourceCommit"],
            "expected_sdk_sha256": s["sha256"],
            "expected_sdk_bytes": s["bytes"],
            "effective_recipe_sha256": q3_real.sha(r["slot_key"].encode()),
            "manifest_sha256": q3c_manifest_sha if r["extension"] == "q3c" else "0" * 64,
            "recipe_path": r["manifest"],
        })
    check(len(slots) == 296, "synthetic 296 recipes")
    (root / "metadata/final-private-prep/effective-recipes.json").write_text(
        json.dumps({"schema": "pgextwin.private-prep-candidate-effective-recipe/v1", "slots": slots}, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    subprocess.run(["git", "init", "--quiet"], cwd=root, check=True)
    subprocess.run(["git", "config", "user.email", "test@example.invalid"], cwd=root, check=True)
    subprocess.run(["git", "config", "user.name", "test"], cwd=root, check=True)
    subprocess.run(["git", "add", "."], cwd=root, check=True)
    subprocess.run(["git", "commit", "--quiet", "-m", "synthetic"], cwd=root, check=True)
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    return root, head, sdks


def main():
    # 1. Verify roster candidate in staging repo has 35 entries and synced diagnostic hash.
    roster = json.loads((REPO / "metadata/final-private-prep/q3c-control-roster-candidate.json").read_bytes())
    manifest_real = json.loads((REPO / "build/extensions/q3c/corresponding-source.json").read_bytes())
    check(set(roster["buildFilesSHA256"]) == set(manifest_real["correspondingBuildFiles"]), "roster 35-file set match")
    check(
        roster["buildFilesSHA256"]["scripts/invoke-final-private-diagnostic.ps1"]
        == load_mod(BASE / "q3c-same-run-intake.py", "q3_sha").sha((REPO / "build/scripts/invoke-final-private-diagnostic.ps1").read_bytes()),
        "synced invoke-final-private-diagnostic.ps1 hash",
    )

    with tempfile.TemporaryDirectory(prefix="q3c-same-run-test-") as td:
        tmp = pathlib.Path(td)
        root, head, sdks = setup_synthetic_repo(tmp)
        q3 = load_mod(root / "scripts/final-private-prep/q3c-same-run-intake.py", "q3_syn")
        ssf = load_mod(root / "scripts/final-private-prep/single-slot-final.py", "ssf_syn")
        v3 = load_mod(root / "build/scripts/q3c-corresponding-source-v3.py", "v3_syn")
        join_mod = load_mod(root / "build/scripts/q3c-source-byte-join.py", "join_syn")
        prep = root / "scripts/final-private-prep/prepare-q3c-dispatch.py"

        # 2. Envelope unit tests.
        dummy = {n: base64.b64encode(b"{}").decode() for n in q3.FIELDS}
        check(set(q3.read_files(q3.canonical(dummy).decode())) == q3.FIELDS, "q3c 7-file envelope")
        reject(lambda: q3.read_files("{}"), "missing envelope fields")
        reject(lambda: q3.read_files(q3.canonical({**dummy, "raw.zip": "eA=="}).decode()), "extra raw member rejected")
        reject(lambda: q3.read_files("x" * (q3.ENVELOPE_LIMIT + 1)), "oversized envelope rejected")

        # 3. Run prepare-q3c-dispatch.py lock -> verify compatibility with q3c-corresponding-source-v3.py profile().
        lock_file = tmp / "q3c-control-lock.json"
        lock_out = json.loads(subprocess.check_output([
            sys.executable, str(prep), "lock",
            "--expected-commit", head,
            "--modification-date", "2026-12-25",
            "--out", str(lock_file),
        ], text=True))
        check(lock_out["controlFileCount"] == 35 and lock_out["candidateSourceHead"] == head, "lock command 35/35")
        m_v3, controls_v3, date_v3 = v3.profile(
            root / "build",
            root / "build/extensions/q3c/corresponding-source.json",
            lock_file,
            lock_out["q3cControlLockSha256"],
        )
        check(len(controls_v3) == 35 and date_v3 == "2026-12-25", "v3.profile accepts generated control lock")

        # 4. Prepare synthetic prior receipts (host-intake-9 sdk-15..19 + PGPORT live) & preflights, run batch frame + pack for all 5 slots.
        now = int(time.time())
        sdk_dir = tmp / "sdk-receipts"
        sdk_dir.mkdir()
        pre_dir = tmp / "preflights"
        pre_dir.mkdir()
        iso_file = tmp / "pgport-live.json"
        iso_file.write_text(json.dumps({
            "schema": "pgextwin.private-pgport-live/v1",
            "status": "PGPORT_LIVE_SCOPE_OBSERVED_NOT_FORMAL",
            "repo": "pgextwin/private-prep",
            "port": 15432,
            "netshObserved": True,
            "actualBindObserved": True,
            "actualPgStarted": True,
            "actualPgStopped": True,
            "ownedLoopbackObserved": True,
            "cleanupSafe": True,
            "formalBindingCount": 0,
        }) + "\n", encoding="utf-8")

        for major in q3.MAJORS:
            slot = f"q3c|{major}"
            slug = f"q3c-{major}"
            s = sdks[f"sdk:{major}"]
            (sdk_dir / f"sdk-{major}.json").write_text(json.dumps({
                "schema": "pgextwin.static-local-original-receipt/v1",
                "status": "EXACT_STATIC_LOCAL_BYTES_ONLY",
                "key": f"sdk:{major}",
                "platformObserved": "Windows",
                "originalDeleted": True,
                "bytesUploaded": False,
                "formalBindingCount": 0,
                "actual": {"sha256": s["sha256"], "bytes": s["bytes"]},
            }) + "\n", encoding="utf-8")
            (pre_dir / f"{slug}.json").write_text(json.dumps({
                "repository": "pgextwin/private-prep",
                "repository_visibility": "private",
                "repository_id": 1507035767,
                "windows_x64": True,
                "guards_independently_reviewed": True,
                "live_preflight_record": {
                    "branch_head": head,
                    "branch_ref": "refs/heads/candidate/final-296-v1",
                    "active_or_queued_runs": 0,
                    "branch_prior_runs": 5,
                    "same_head_workflow_slot_prior_runs": 0,
                    "same_head_workflow_slot": {"head": head, "workflow": ".github/workflows/single-slot-final.yml", "slot": slot},
                    "secrets": 0,
                    "variables": 0,
                    "environments": 0,
                    "candidate_not_merged_to_main": True,
                    "attempt": 1,
                    "guard_expected": True,
                    "observed_epoch": now,
                },
            }) + "\n", encoding="utf-8")

        inputs_dir = tmp / "inputs"
        frame_batch = json.loads(subprocess.check_output([
            sys.executable, str(prep), "frame", "--all-slots",
            "--expected-commit", head,
            "--control-lock", str(lock_file),
            "--live-preflight-dir", str(pre_dir),
            "--sdk-receipts-dir", str(sdk_dir),
            "--isolation-receipt", str(iso_file),
            "--out", str(inputs_dir),
        ], text=True))
        check(len(frame_batch["slots"]) == 5, "batch frame produced 5 slots")

        # 5. Synthesize per-slot approvals (test-only) and verify batch pack + join.validate_context() for all 5 slots.
        approvals_dir = tmp / "approvals"
        approvals_dir.mkdir()
        lock_obj = json.loads(lock_file.read_bytes())
        for item in frame_batch["slots"]:
            slot = item["slot"]
            slug = slot.replace("|", "-")
            frame_obj = json.loads((inputs_dir / slug / "private-frame.json").read_bytes())
            ctx = join_mod.validate_context(frame_obj, lock_obj)
            check(ctx["slotKey"] == slot and ctx["candidateSourceHead"] == head, f"join.validate_context {slot}")
            appr = {
                "schema": "pgextwin.final-candidate-private-approval/v1",
                "scope": item["scope"],
                "slot_key": slot,
                "mode": "BUILD_COMPARE",
                "workflow_head": head,
                "workflow_ref": "refs/heads/candidate/final-296-v1",
                "repository_id": 1507035767,
                "candidate_input_manifest_sha256": item["privateFrameSha256"],
                "approved": True,
                "attempt": 1,
                "recorded_epoch": now,
                "private_diagnostic_output_only": True,
                "no_formal_actions": True,
                "source_intake_mode": q3.MODE,
                "allow_pinned_source_get": True,
                "source_git_url": q3.SOURCE,
                "source_commit": q3.COMMIT,
                "allow_pinned_get": True,
                "sdk_url": item["sdkUrl"],
                "sdk_sha256": item["sdkSha256"],
                "private_dispatch_inputs_only": True,
                "no_other_external_get_or_public_output": True,
            }
            (approvals_dir / f"{slug}.approval.json").write_text(json.dumps(appr, sort_keys=True) + "\n", encoding="utf-8")

        dispatches_dir = tmp / "dispatches"
        pack_batch = json.loads(subprocess.check_output([
            sys.executable, str(prep), "pack", "--all-slots",
            "--expected-commit", head,
            "--inputs-dir", str(inputs_dir),
            "--approvals-dir", str(approvals_dir),
            "--output-dir", str(dispatches_dir),
        ], text=True))
        check(len(pack_batch["slots"]) == 5, "batch pack produced 5 dispatches")
        for item in pack_batch["slots"]:
            check(item["privateEnvelopeCharacters"] <= q3.ENVELOPE_LIMIT, f"envelope bound {item['slot']}")
            check(item["privateDispatchInputBytes"] <= 65535, f"payload bound {item['slot']}")
            payload = json.loads((dispatches_dir / f"{item['slot'].replace('|', '-')}.dispatch.json").read_bytes())
            check(payload["slot"] == item["slot"] and payload["mode"] == "build_compare" and payload["allow_pinned_get"] is True, f"dispatch shape {item['slot']}")
            check(set(q3.read_files(payload["private_input_envelope"])) == q3.FIELDS, f"envelope roundtrip {item['slot']}")

        # 6. Negative fail-closed cases on q3c|17.
        plan = ssf.fixed_plan()
        row17 = q3.slot_row(plan, sdks, "q3c|17")
        f17 = json.loads((inputs_dir / "q3c-17/private-frame.json").read_bytes())
        a17 = json.loads((approvals_dir / "q3c-17.approval.json").read_bytes())
        f17_sha = q3.sha((inputs_dir / "q3c-17/private-frame.json").read_bytes())
        a17_sha = q3.sha((approvals_dir / "q3c-17.approval.json").read_bytes())
        c = {"repo": "pgextwin/private-prep", "id": 1507035767, "ref": "refs/heads/candidate/final-296-v1", "head": head}
        v17 = ssf.validate_single_slot_frame(plan, row17, "BUILD_COMPARE", f17, f17_sha, a17, a17_sha)
        check(v17["input_values"]["allow_source_get"] is True and v17["input_values"]["allow_winflex_get"] is False, "q3c source=True winflex=False")

        bad = copy.deepcopy(f17)
        bad.pop("q3c_control_lock_sha256")
        reject(lambda: ssf.validate_single_slot_frame(plan, row17, "BUILD_COMPARE", bad, f17_sha, a17, a17_sha), "missing control lock sha")

        bad_a = copy.deepcopy(a17)
        bad_a["allow_pinned_winflex_get"] = True
        reject(lambda: ssf.validate_single_slot_frame(plan, row17, "BUILD_COMPARE", f17, f17_sha, bad_a, a17_sha), "unexpected winflex get rejected")

        bad_a2 = copy.deepcopy(a17)
        bad_a2["source_commit"] = "0" * 40
        reject(lambda: ssf.validate_single_slot_frame(plan, row17, "BUILD_COMPARE", f17, f17_sha, bad_a2, a17_sha), "wrong source commit rejected")

        bad_a3 = copy.deepcopy(a17)
        bad_a3["sdk_sha256"] = sdks["sdk:16"]["sha256"]
        reject(lambda: ssf.validate_single_slot_frame(plan, row17, "BUILD_COMPARE", f17, f17_sha, bad_a3, a17_sha), "cross-major SDK SHA rejected")

        bad_a4 = copy.deepcopy(a17)
        bad_a4["recorded_epoch"] = now - 901
        reject(lambda: ssf.validate_single_slot_frame(plan, row17, "BUILD_COMPARE", f17, f17_sha, bad_a4, a17_sha), "stale capsule rejected")

        # Control file drift must fail closed.
        drifted_file = root / "build/scripts/invoke-central-build.ps1"
        orig = drifted_file.read_bytes()
        try:
            drifted_file.write_bytes(orig + b"\n# drift\n")
            reject(lambda: q3.verify_control_lock(root, lock_file.read_bytes(), head), "control drift rejected")
        finally:
            drifted_file.write_bytes(orig)

        # Non-q3c otherSlots must still be rejected by slot_row.
        reject(lambda: q3.slot_row(plan, sdks, "hypopg|17"), "non-q3c otherSlot rejected")

        print(
            "Q3C_SAME_RUN_TESTS_OK slots=5/5 (PG15-19) "
            f"max_envelope_chars={max(x['privateEnvelopeCharacters'] for x in pack_batch['slots'])} "
            f"max_payload_bytes={max(x['privateDispatchInputBytes'] for x in pack_batch['slots'])} "
            "negatives=10/10; no GET/run/approval/dispatch"
        )


if __name__ == "__main__":
    main()
