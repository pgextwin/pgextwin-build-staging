"""Synthetic only. All GitHub calls in these tests are stubbed."""
import base64
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import catalog
import install
import muse
import slot_wave as w

NOW = 10_000
HEAD = "a" * 40
SDK = "1" * 64
SLOTS = ["example|15", "example|16"]
RUN = 123456789


class Intake:
    @staticmethod
    def read_files(envelope, slot):
        values = w.parse(envelope)
        w.need(set(values) == {"private-frame.json", "approval.json"}, "unexpected original")
        return {k: base64.b64decode(v, validate=True) for k, v in values.items()}


def fixture(i=0, age=0, observed=NOW, slots=SLOTS, **overrides):
    slot = slots[i]
    frame = w.dump(dict(slot_key=slot, scope="test", mode="BUILD_COMPARE", candidate_source_head=HEAD,
                        sdk=dict(sha256=SDK), provider_inputs=[],
                        workflow=dict(path=w.WORKFLOW, head=HEAD, ref=w.REF, repository=w.REPO,
                                      repository_id=w.ID, one_slot_no_matrix=False,
                                      wave_slots=slots, wave_limit=5, verified_dispatch_input_names=w.INPUTS),
                        live_preflight_record=dict(attempt=1, branch_head=HEAD, branch_ref=w.REF,
                                                   observed_epoch=observed)))
    ticket = dict(schema="pgextwin.final-candidate-private-approval/v1", approved=True, slot_key=slot,
                  scope="test", mode="BUILD_COMPARE", candidate_input_manifest_sha256=w.sha(frame),
                  workflow_head=HEAD, workflow_ref=w.REF, repository_id=w.ID, attempt=1,
                  allow_pinned_get=True, sdk_sha256=SDK, recorded_epoch=NOW-age, no_formal_actions=True,
                  private_diagnostic_output_only=True, no_other_external_get_or_public_output=True,
                  private_dispatch_inputs_only=True)
    ticket.update(overrides)
    return {"private-frame.json": frame, "approval.json": w.dump(ticket) + b"\n"}


def packets():
    return [w.packet(fixture(i), HEAD, SLOTS, i, NOW) for i in range(2)]


def artifact(with_inner=False, inner_bytes=b"PK\x05\x06" + b"\x00" * 18):
    exp = dict(slot=SLOTS[1], frame="f", approval="a", recipe="r", sdk=SDK, scope="test", envelope="e")
    pkg_sha = w.sha(inner_bytes) if with_inner else "2" * 64
    rb = dict(repo=w.REPO, ref=w.REF, attempt=1, run=str(RUN), commit=HEAD, formalBindingCount=0,
              schema="pgextwin.final-private-build-readback/v1", slot=SLOTS[1], scope="test",
              mode="BUILD_COMPARE", workspaceRemoved=True, driverWorkspaceRemoved=True,
              egressRulesRemoved=True, taskRemoved=True,
              result=dict(buildExit=0, cleanupSafe=True, normalServerStopOrNotStarted=True,
                          runtimeExecuted=False, status="BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY"),
              stage=dict(packageSha256=pkg_sha, packageBytes=len(inner_bytes),
                         candidateInputManifestSha256="f", effectiveRecipeSha256="r",
                         sdkSha256=SDK, preflight=dict(approvalRecordSha256="a")),
              sameRunInputs=dict(actualSdkOriginalDeleted=True,
                                 privateEventInputReceipt=dict(actual_envelope_sha256="e")))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("readback.json", w.dump(rb))
        if with_inner:
            z.writestr("unsigned-inner.zip", inner_bytes)
    data = out.getvalue()
    meta = dict(id=12, name=f"wave-{RUN}-a1-1", expired=False, size_in_bytes=len(data),
                digest="sha256:" + w.sha(data), workflow_run=dict(id=RUN))
    return data, meta, exp


class WaveTests(unittest.TestCase):
    def test_correct_raw_ticket_and_boundary(self):
        row, files = w.select(w.encode(packets()), 1, Intake, NOW + 900)
        self.assertEqual(files, fixture(1))
        self.assertEqual(row["sdk_preflight"],
                         f'v1:test:{HEAD}:{NOW}:{w.sha(files["approval.json"])}:{SDK}')

    def test_queue_expiry(self):
        with self.assertRaisesRegex(ValueError, "expired"):
            w.select(w.encode(packets()), 0, Intake, NOW + 901)

    def test_preflight_independently_stale_and_future(self):
        for files in [fixture(observed=NOW-301), fixture(age=301), fixture(age=-1)]:
            with self.assertRaises(ValueError):
                w.packet(files, HEAD, SLOTS, 0, NOW)

    def test_capsule_tamper(self):
        rows = packets()
        rows[0]["sdk_preflight"] = rows[1]["sdk_preflight"]
        with self.assertRaisesRegex(ValueError, "capsule mismatch"):
            w.select(w.encode(rows), 0, Intake, NOW)

    def test_wrong_grant_or_approval(self):
        for bad in [dict(allow_pg_cron_artifact=True), dict(allow_pinned_provider_artifact_get=True),
                    dict(allow_pinned_get=False), dict(approved=False),
                    dict(candidate_input_manifest_sha256="b"*64), dict(slot_key=SLOTS[1])]:
            with self.assertRaises(ValueError):
                w.packet(fixture(**bad), HEAD, SLOTS, 0, NOW)

    def test_duplicate_width_and_exclusions(self):
        for slots in [[SLOTS[0]] * 2, [], [f"ex{i}|15" for i in range(6)], ["q3c|15"],
                      ["timeseries|17"], ["pgfr_record|16"]]:
            with self.assertRaises(ValueError):
                w.roster(slots)

    def test_rerun(self):
        for val in (True, 2, "1"):
            with self.assertRaisesRegex(ValueError, "attempt"):
                w.packet(fixture(attempt=val), HEAD, SLOTS, 0, NOW)

    def test_no_original_or_unreviewed_field(self):
        for field in ("allow_pg_ivm_artifact", "private_input_envelope"):
            rows = packets()
            rows[0][field] = '{"original":"e30="}'
            with self.assertRaises(ValueError):
                w.select(w.encode(rows), 0, Intake, NOW)

    def test_bad_lane_isolated(self):
        inputs = w.encode(packets())
        entries = w.parse(inputs["packets"])
        entries[0][1] = "broken"
        inputs["packets"] = w.dump(entries).decode()
        with self.assertRaises(ValueError):
            w.select(inputs, 0, Intake, NOW)
        self.assertEqual(w.select(inputs, 1, Intake, NOW)[0]["slot"], SLOTS[1])

    def test_body_and_drift(self):
        good = dict(state="open", body="Private build authorized")
        muse.policy(good, w.sha(w.dump(good)))
        for body in ("no workflow_dispatch", "dispatch prohibited", "NO_GO_HOLD",
                     "do not dispatch", "実行禁止", "workflow_dispatch 未実施"):
            info = dict(good, body=body)
            with self.assertRaises(ValueError):
                muse.policy(info, w.sha(w.dump(info)))
        with self.assertRaises(ValueError):
            muse.policy(good, "0"*64)

    def test_hold_pack(self):
        with patch.object(catalog, "metadata", return_value=({}, {})), tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "metadata/final-private-prep"
            folder.mkdir(parents=True)
            muse.write(folder / "slot-plan.json", dict(actions=[]))
            with self.assertRaisesRegex(ValueError, "HOLD"):
                muse.admission(dict(slots=[], verdict="NO_GO_HOLD"), 1, Path(tmp), HEAD, SLOTS)

    def test_proposal_and_admission(self):
        key = SLOTS[0]
        values = dict.fromkeys(w.SINGLE)
        values.update(slot=key, expected_commit="b"*40)
        row = dict(slot=key, seq=46, pinsMatch=True, pr=1, blockers=["route"], inputs=values,
                   receiptFields={"actual_workflow_run_id": None})
        recipe = dict(pg_major=15, pg_version="15.20", extension="example", recipe_path="manifest",
                      upstream_commit="c"*40, effective_recipe_sha256="4"*64, manifest_sha256=w.sha(b"test"),
                      expected_sdk_bytes=1234, expected_sdk_sha256=SDK)
        with patch.object(catalog, "metadata", return_value=({key: 46}, {key: recipe})), tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "build").mkdir()
            (root / "build/manifest").write_bytes(b"test")
            folder = root / "metadata/final-private-prep"
            folder.mkdir(parents=True)
            muse.write(folder / "slot-plan.json", dict(actions=[]))
            pack = catalog.proposal(root, [row], [key], HEAD)
            with self.assertRaisesRegex(ValueError, "HOLD"):
                muse.admission(pack, 2, root, HEAD, [key])
            pack["status"] = "READY"
            pack["slots"][0].update(ready=True, verdict="READY", blockerIds=[])
            muse.admission(pack, 2, root, HEAD, [key])
            with self.assertRaises(ValueError):
                muse.admission(pack, 2, root, "c"*40, [key])
            pack["slots"][0]["workflowDispatchInputs"]["allow_pg_cron_artifact"] = {"value": True}
            with self.assertRaisesRegex(ValueError, "workflow inputs"):
                muse.admission(pack, 2, root, HEAD, [key])

    def test_live_commit_cap_and_busy_branch(self):
        info = dict(state="open", body="Private build authorized")
        state = dict(slots=SLOTS, candidate=".", head=HEAD, base="b"*40, pr=3, digest=w.sha(w.dump(info)))
        with patch.object(muse, "review", return_value=info), patch.object(muse, "current_pack"), \
                patch.object(muse, "admission"):
            for count, busy, error in [(6, False, "commit cap"), (5, True, "busy"), (5, False, None)]:
                replies = [dict(private=True, id=w.ID, full_name=w.REPO), dict(behind_by=0, ahead_by=count),
                           *[dict(total_count=0) for _ in range(3)], dict(state="active", path=w.WORKFLOW),
                           dict(total_count=8, workflow_runs=[]),
                           dict(total_count=7 if busy else 8), dict(object=dict(sha=HEAD))]
                with patch.object(muse, "api", side_effect=replies):
                    if error:
                        with self.assertRaisesRegex(ValueError, error):
                            muse.live(state)
                    else:
                        self.assertEqual(muse.live(state), 8)

    def test_same_head_multi_wave_ledger_and_duplicate_reject(self):
        info = dict(state="open", body="Private build authorized")
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp) / "ledger.json"
            state1 = dict(slots=SLOTS, candidate=".", head=HEAD, base="b"*40, pr=3,
                          digest=w.sha(w.dump(info)), ledger=str(ledger))
            muse.record_ledger(state1)
            # Disjoint wave on the same HEAD is accepted when branch is idle.
            state2 = dict(state1, slots=["otherext|15", "otherext|16"])
            replies = [dict(private=True, id=w.ID, full_name=w.REPO), dict(behind_by=0, ahead_by=1),
                       *[dict(total_count=0) for _ in range(3)], dict(state="active", path=w.WORKFLOW),
                       dict(total_count=9, workflow_runs=[]), dict(total_count=9), dict(object=dict(sha=HEAD))]
            with patch.object(muse, "review", return_value=info), patch.object(muse, "current_pack"), \
                    patch.object(muse, "admission"), patch.object(muse, "api", side_effect=replies):
                self.assertEqual(muse.live(state2), 9)
            # Re-dispatching an already-dispatched slot at the same HEAD is rejected.
            dup = dict(state1, slots=["otherext|15", SLOTS[0]])
            with patch.object(muse, "review", return_value=info), patch.object(muse, "current_pack"), \
                    patch.object(muse, "admission"):
                with self.assertRaisesRegex(ValueError, "already dispatched"):
                    muse.live(dup)

    def test_diagnostic_pair_and_inner_zip_tamper(self):
        inner = b"PK\x05\x06" + b"\x00" * 18
        data, meta, exp = artifact(with_inner=True, inner_bytes=inner)
        rep = muse.readback(data, meta, RUN, HEAD, exp)
        self.assertEqual(rep["status"], "DIAGNOSTIC_PAIR_COLLECTED")
        self.assertEqual(rep["actual_final_package_inner_sha256"], w.sha(inner))
        self.assertIsNone(rep["actual_final_package_outer_sha256"])
        # Tampered inner ZIP bytes fail closed.
        out = io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(data)) as zin, zipfile.ZipFile(out, "w") as zout:
            zout.writestr("readback.json", zin.read("readback.json"))
            zout.writestr("unsigned-inner.zip", b"tampered" + b"\x00" * 14)
        bad_data = out.getvalue()
        bad_meta = dict(meta, size_in_bytes=len(bad_data), digest="sha256:" + w.sha(bad_data))
        with self.assertRaisesRegex(ValueError, "inner package mismatch"):
            muse.readback(bad_data, bad_meta, RUN, HEAD, exp)
        # Unexpected extra archive member fails closed.
        out2 = io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(data)) as zin, zipfile.ZipFile(out2, "w") as zout:
            zout.writestr("readback.json", zin.read("readback.json"))
            zout.writestr("postgresql-15.20-4-windows-x64-binaries.zip", b"orig")
        extra_data = out2.getvalue()
        extra_meta = dict(meta, size_in_bytes=len(extra_data), digest="sha256:" + w.sha(extra_data))
        with self.assertRaisesRegex(ValueError, "readback or diagnostic pair only"):
            muse.readback(extra_data, extra_meta, RUN, HEAD, exp)

    def test_notice61_manifest_admission_and_tier_isolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            meta = root / "metadata/final-private-prep"
            meta.mkdir(parents=True)
            (root / "build").mkdir()
            (root / "build/m.json").write_bytes(b"manifest")
            msha = w.sha(b"manifest")
            slots_61 = []
            others = []
            recipes = {}
            index = {}
            for i in range(61):
                ext = "orafce" if i < 5 else ("h3" if i < 10 else f"ext{i//5}")
                pg = 15 + (i % 5)
                key = f"{ext}|{pg}"
                kind = "meson-ninja-pypi-wheels" if ext == "orafce" else (
                    "h3-core-cmake-fetchcontent" if ext == "h3" else None)
                slots_61.append(dict(slot_key=key, extension=ext, pg_major=pg, source_commit="c"*40,
                                     sdk_sha256=SDK, sdk_bytes=123, adapter_external_fetch_kind=kind))
                others.append(dict(slot_key=key, extension=ext, knownAdditionalHOLD=None))
                recipes[key] = dict(pg_major=pg, pg_version=f"{pg}.0", extension=ext, recipe_path="m.json",
                                    upstream_commit="c"*40, manifest_sha256=msha, expected_sdk_sha256=SDK,
                                    expected_sdk_bytes=123, effective_recipe_sha256="4"*64)
                index[key] = 46 + i
            exts = {s["extension"]: dict(manifest=dict(sha256=msha)) for s in slots_61}
            muse.write(meta / "slot-plan.json", dict(actions=[], otherSlots=others))
            muse.write(meta / "notice-61-slot-manifest.json",
                       dict(schema="pgextwin.notice-61-single-slot-manifest/v1", formalBindingCount=0,
                            extensions=exts, slots=slots_61))
            with patch.object(catalog, "metadata", return_value=(index, recipes)):
                # Clean tier wave accepted.
                muse.notice61_admission(root, HEAD, [s["slot_key"] for s in slots_61[10:15]])
                # Wave 2 Meson/Ninja homogeneous wave accepted.
                muse.notice61_admission(root, HEAD, [s["slot_key"] for s in slots_61[0:5]])
                # Wave 3 H3 homogeneous wave accepted.
                muse.notice61_admission(root, HEAD, [s["slot_key"] for s in slots_61[5:10]])
                # Mixing clean + Meson/Ninja in one wave rejected.
                with self.assertRaisesRegex(ValueError, "mix"):
                    muse.notice61_admission(root, HEAD, [slots_61[0]["slot_key"], slots_61[10]["slot_key"]])
                # Slot outside NOTICE-61 rejected.
                with self.assertRaisesRegex(ValueError, "outside NOTICE-61"):
                    muse.notice61_admission(root, HEAD, ["unreviewed|15"])

    def test_install_drift_rejected(self):
        with self.assertRaisesRegex(ValueError, "Private driver drift"):
            install.render("def unrelated(): pass")
        with self.assertRaisesRegex(ValueError, "private frame helper drift"):
            install.prepare("def unrelated(): pass")

    def test_receipt_provenance(self):
        data, meta, exp = artifact()
        self.assertIsNone(muse.readback(data, meta, RUN, HEAD, exp)["actual_final_package_inner_sha256"])
        for raw, expected in ((data+b"x", exp), (data, dict(exp, approval="wrong"))):
            with self.assertRaises(ValueError):
                muse.readback(raw, meta, RUN, HEAD, expected)

    def test_collect_partial(self):
        data, meta, exp = artifact()
        run = dict(run_attempt=1, head_sha=HEAD, head_branch=w.BRANCH, event="workflow_dispatch",
                   path=w.WORKFLOW, run_number=42, id=RUN, status="completed", conclusion="failure")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            muse.directory(root, exp["slot"]).mkdir()
            muse.write(root / "run.json", RUN)
            muse.write(root / "pending.json", dict(head=HEAD, lanes=[dict(slot=SLOTS[0]), exp]))
            with patch.object(muse, "api", side_effect=[run, dict(artifacts=[meta]), data]):
                self.assertEqual(muse.collect(root), 2)
            self.assertTrue((muse.directory(root, exp["slot"]) / "summary.json").exists())
            with patch.object(muse, "api", return_value=dict(run, run_attempt=2)):
                with self.assertRaisesRegex(ValueError, "attempt"):
                    muse.collect(root)

    def test_ambiguous_dispatch_never_reposted(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(muse, "live"), patch.object(muse, "checkout"), \
                patch.object(muse, "prepare", return_value=(b"test", [])), \
                patch.object(muse, "api", side_effect=TimeoutError) as post:
            root = Path(tmp)
            muse.write(root / "state.json", dict(candidate=tmp, head=HEAD))
            muse.send(root, False)
            post.assert_not_called()
            with self.assertRaises(TimeoutError):
                muse.send(root, True)
            with self.assertRaises(FileExistsError):
                muse.send(root, True)
            post.assert_called_once()


if __name__ == "__main__":
    unittest.main()
