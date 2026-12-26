#!/usr/bin/env python3
"""Offline eligibility, frame/pack, guard, and diagnostic observation tests for the
61 reviewed NOTICE ordinary slots (PR #815 supply-61.csv).

No network access, no workflow dispatch, no approval synthesis, formalBindingCount=0.
"""
import contextlib
import copy
import importlib.util
import io
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time
import types
import zipfile
from unittest.mock import patch

BASE = pathlib.Path(__file__).resolve().parent
ROOT = BASE.parents[1]


def mod(name):
    p = BASE / (name + ".py")
    s = importlib.util.spec_from_file_location(name.replace("-", "_"), p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


n61 = mod("notice-61-inputs")
prep = mod("prepare-seq1-dispatch")
q = prep.q
w = prep.w
pc = mod("private-context")
hi = mod("host-intake-9")


def packet(v):
    return q.canonical(v) + b"\n"


def expect_reject(fn, expected_substr=None):
    try:
        fn()
    except (ValueError, KeyError, TypeError, w.Hold, pc.Hold) as exc:
        if expected_substr is not None and expected_substr not in str(exc):
            raise AssertionError(f"Expected '{expected_substr}', got '{exc}'") from exc
        return str(exc)
    raise AssertionError(f"Unexpected acceptance (expected reject: {expected_substr})")


def make_base_fixtures(slot, row, route, head, now):
    manifest_obj, _ = n61.manifest(ROOT)
    pre = {
        "branch_head": head,
        "branch_ref": "refs/heads/candidate/final-296-v1",
        "branch_prior_runs": 12,
        "same_head_workflow_slot_prior_runs": 0,
        "same_head_workflow_slot": {
            "head": head,
            "workflow": ".github/workflows/single-slot-final.yml",
            "slot": slot,
        },
        "active_or_queued_runs": 0,
        "secrets": 0,
        "variables": 0,
        "environments": 0,
        "candidate_not_merged_to_main": True,
        "attempt": 1,
        "guard_expected": True,
        "observed_epoch": now,
    }
    live = {
        "repository": "pgextwin/private-prep",
        "repository_visibility": "private",
        "repository_id": 987654321,
        "windows_x64": True,
        "guards_independently_reviewed": True,
        "live_preflight_record": pre,
    }
    sdk = {
        "schema": "pgextwin.static-local-original-receipt/v1",
        "status": "EXACT_STATIC_LOCAL_BYTES_ONLY",
        "key": f"sdk:{route['major']}",
        "platformObserved": "Windows",
        "originalDeleted": True,
        "bytesUploaded": False,
        "formalBindingCount": 0,
        "actual": {
            "archive": {
                "bytes": row["sdk_expected"]["bytes"],
                "sha256": row["sdk_expected"]["sha256"],
            },
            "entryCount": row["sdk_expected"]["entryCount"],
        },
    }
    iso = {
        "schema": "pgextwin.private-pgport-live/v1",
        "status": "PGPORT_LIVE_SCOPE_OBSERVED_NOT_FORMAL",
        "repo": "pgextwin/private-prep",
        "port": 15432,
        "formalBindingCount": 0,
        "netshObserved": True,
        "actualBindObserved": True,
        "actualPgStarted": True,
        "actualPgStopped": True,
        "ownedLoopbackObserved": True,
        "cleanupSafe": True,
    }
    approval = {
        "schema": "pgextwin.final-candidate-private-approval/v1",
        "slot_key": slot,
        "mode": "BUILD_COMPARE",
        "scope": row["planned_scope"],
        "workflow_head": head,
        "workflow_ref": "refs/heads/candidate/final-296-v1",
        "repository_id": 987654321,
        "candidate_input_manifest_sha256": None,
        "approved": True,
        "attempt": 1,
        "recorded_epoch": now,
        "source_intake_mode": route["mode"],
        "allow_pinned_source_get": True,
        "source_git_url": route["source_url"],
        "source_commit": route["source_commit"],
        "allow_pinned_winflex_get": False,
        "winflex_url": None,
        "winflex_sha256": None,
        "allow_pinned_curl_get": False,
        "curl_url": None,
        "curl_sha256": None,
        "allow_pinned_plpgsql_tool_wheels_get": False,
        "plpgsql_tool_wheels": None,
        "allow_pinned_provider_artifact_get": False,
        "allow_pinned_record_artifact_get": False,
        "allow_pinned_timeseries_provider_artifact_get": False,
        "allow_pinned_get": True,
        "sdk_url": route["sdk_url"],
        "sdk_sha256": route["sdk_sha256"],
        "private_dispatch_inputs_only": True,
        "private_diagnostic_output_only": True,
        "no_other_external_get_or_public_output": True,
        "no_formal_actions": True,
    }
    kind = route["adapter_external_fetch_kind"]
    if kind == "meson-ninja-pypi-wheels":
        approval["allow_pinned_meson_ninja_get"] = True
        approval["meson_ninja_pins"] = manifest_obj["mesonNinjaPins"]
    elif kind == "h3-core-cmake-fetchcontent":
        approval["allow_pinned_h3_core_fetch_get"] = True
        approval["h3_core_pin"] = manifest_obj["h3CorePin"]
    return live, sdk, iso, approval


def synthetic_diagnostic_zip(slot, row, route, head):
    manifest_obj, _ = n61.manifest(ROOT)
    em = manifest_obj["extensions"][route["extension"]]
    ext_dir = ROOT / "build/extensions" / route["extension"]
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr(
            "PACKAGE-INFO.json",
            packet({
                "schema": "pgextwin.unsigned-diagnostic-package/v1",
                "extension": route["extension"],
                "upstreamCommit": route["source_commit"],
                "postgresql": {
                    "major": route["major"],
                    "version": row["pg_version"],
                    "distribution": "EDB binaries",
                    "archiveSha256": row["sdk_expected"]["sha256"],
                },
                "candidateHead": head,
                "formalBindingCount": 0,
                "runtimeExecuted": False,
            }),
        )
        for dest, rel in sorted(em["noticeZipDestinations"].items()):
            z.writestr(dest, (ext_dir / rel).read_bytes())
    return buf.getvalue()


def check_main_eligibility_gate(slot, mode, head):
    """Run single-slot-final.py main() up through the slot/mode eligibility gate."""
    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)
        fake_ctx = {
            "root": ROOT,
            "temp": tmp,
            "run": "999999",
            "repo": "pgextwin/private-prep",
            "id": 987654321,
            "ref": "refs/heads/candidate/final-296-v1",
            "head": head,
        }
        fake_pc = types.SimpleNamespace(context=lambda expected: fake_ctx)
        orig_module = w.module

        def patched_module(path):
            if pathlib.Path(path).name == "private-context.py":
                return fake_pc
            return orig_module(path)

        argv = [
            "single-slot-final.py",
            "--expected-commit", head,
            "--slot", slot,
            "--mode", mode,
            "--sdk-preflight", "v1:probe",
            "--allow-pinned-get", "true",
        ]
        # Remove GITHUB_EVENT_PATH so eligible slots fail AFTER eligibility at
        # PRIVATE_INPUT_RECEIPTS (proving they cleared the eligibility HOLD).
        env_backup = os.environ.pop("GITHUB_EVENT_PATH", None)
        try:
            with patch.object(sys, "argv", argv), patch.object(w, "module", side_effect=patched_module), contextlib.redirect_stdout(io.StringIO()):
                rc = w.main()
        finally:
            if env_backup is not None:
                os.environ["GITHUB_EVENT_PATH"] = env_backup
        rb = json.loads((tmp / "pgextwin-single-slot-final-999999/readback.json").read_text(encoding="utf-8"))
        return rc, rb


def main():
    pos = 0
    neg = 0
    guard = 0
    now = int(time.time())
    head = "a" * 40
    plan = w.fixed_plan()
    _, _, _, specs = hi.contract()
    manifest_obj, _ = n61.manifest(ROOT)

    # 1. Roster & disjointness invariants
    priority_slots = {r["slot_key"] for r in plan["actions"]}
    q3_slots = set(mod("q3c-same-run-intake").SLOTS)
    plpgsql_slots = set(mod("plpgsql-check-inputs").SLOTS)
    notice_slots = set(n61.SLOTS)
    other_slots = {r["slot_key"] for r in plan["otherSlots"]}
    assert len(n61.SLOTS) == 61 and len(notice_slots) == 61
    assert len(priority_slots) == 45
    assert not (notice_slots & priority_slots)
    assert not (notice_slots & q3_slots)
    assert not (notice_slots & plpgsql_slots)
    assert notice_slots.issubset(other_slots)
    statviz_slots = set(mod("statviz-build-inputs").SLOTS)
    assert len(statviz_slots) == 5 and statviz_slots.issubset(other_slots)
    assert not statviz_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots)
    dbms_metadata_slots = set(mod("dbms-metadata-build-inputs").SLOTS)
    assert len(dbms_metadata_slots) == 5 and dbms_metadata_slots.issubset(other_slots)
    assert not dbms_metadata_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots)
    permissions_slots = set(mod("permissions-build-inputs").SLOTS)
    assert len(permissions_slots) == 5 and permissions_slots.issubset(other_slots)
    assert not permissions_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots)
    track_settings_slots = set(mod("track-settings-build-inputs").SLOTS)
    assert len(track_settings_slots) == 5 and track_settings_slots.issubset(other_slots)
    assert not track_settings_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots)
    faceting_slots = set(mod("faceting-build-inputs").SLOTS)
    assert len(faceting_slots) == 5 and faceting_slots.issubset(other_slots)
    assert not faceting_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots)
    index_advisor_slots = set(mod("index-advisor-build-inputs").SLOTS)
    assert len(index_advisor_slots) == 5 and index_advisor_slots.issubset(other_slots)
    assert not index_advisor_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots)
    jobmon_slots = set(mod("jobmon-build-inputs").SLOTS)
    assert len(jobmon_slots) == 5 and jobmon_slots.issubset(other_slots)
    assert not jobmon_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots)
    plan_filter_slots = set(mod("plan-filter-build-inputs").SLOTS)
    assert len(plan_filter_slots) == 4 and plan_filter_slots.issubset(other_slots)
    assert not plan_filter_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots)
    failover_slots = set(mod("failover-slots-build-inputs").SLOTS)
    assert len(failover_slots) == 4 and failover_slots.issubset(other_slots)
    assert not failover_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots)
    bigm_ordinary_slots = set(mod("bigm-ordinary-build-inputs").SLOTS)
    assert len(bigm_ordinary_slots) == 4 and bigm_ordinary_slots.issubset(other_slots)
    assert not bigm_ordinary_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots)
    variables_slots = set(mod("variables-build-inputs").SLOTS)
    assert len(variables_slots) == 4 and variables_slots.issubset(other_slots)
    assert not variables_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots | bigm_ordinary_slots)
    textsearch_slots = set(mod("textsearch-build-inputs").SLOTS)
    assert len(textsearch_slots) == 3 and textsearch_slots.issubset(other_slots)
    assert not textsearch_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots | bigm_ordinary_slots | variables_slots)
    store_plans_slots = set(mod("store-plans-build-inputs").SLOTS)
    assert len(store_plans_slots) == 4 and store_plans_slots.issubset(other_slots)
    assert not store_plans_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots | bigm_ordinary_slots | variables_slots | textsearch_slots)
    safeupdate_slots = set(mod("safeupdate-build-inputs").SLOTS)
    assert len(safeupdate_slots) == 5 and safeupdate_slots.issubset(other_slots)
    assert not safeupdate_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots | bigm_ordinary_slots | variables_slots | textsearch_slots | store_plans_slots)
    wal2json_slots = set(mod("wal2json-build-inputs").SLOTS)
    assert len(wal2json_slots) == 5 and wal2json_slots.issubset(other_slots)
    assert not wal2json_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots | bigm_ordinary_slots | variables_slots | textsearch_slots | store_plans_slots | safeupdate_slots)
    tdigest_slots = set(mod("tdigest-build-inputs").SLOTS)
    assert len(tdigest_slots) == 5 and tdigest_slots.issubset(other_slots)
    assert not tdigest_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots | bigm_ordinary_slots | variables_slots | textsearch_slots | store_plans_slots | safeupdate_slots | wal2json_slots)
    background_slots = set(mod("background-build-inputs").SLOTS)
    assert len(background_slots) == 5 and background_slots.issubset(other_slots)
    assert not background_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots | bigm_ordinary_slots | variables_slots | textsearch_slots | store_plans_slots | safeupdate_slots | wal2json_slots | tdigest_slots)
    pgtt_slots = set(mod("pgtt-build-inputs").SLOTS)
    assert len(pgtt_slots) == 5 and pgtt_slots.issubset(other_slots)
    assert not pgtt_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots | bigm_ordinary_slots | variables_slots | textsearch_slots | store_plans_slots | safeupdate_slots | wal2json_slots | tdigest_slots | background_slots)
    wait_sampling_slots = set(mod("wait-sampling-build-inputs").SLOTS)
    assert len(wait_sampling_slots) == 5 and wait_sampling_slots.issubset(other_slots)
    assert not wait_sampling_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots | bigm_ordinary_slots | variables_slots | textsearch_slots | store_plans_slots | safeupdate_slots | wal2json_slots | tdigest_slots | background_slots | pgtt_slots)
    pgbouncer_fdw_slots = set(mod("pgbouncer-fdw-build-inputs").SLOTS)
    assert len(pgbouncer_fdw_slots) == 5 and pgbouncer_fdw_slots.issubset(other_slots)
    assert not pgbouncer_fdw_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots | bigm_ordinary_slots | variables_slots | textsearch_slots | store_plans_slots | safeupdate_slots | wal2json_slots | tdigest_slots | background_slots | pgtt_slots | wait_sampling_slots)
    pgtap_slots = set(mod("pgtap-build-inputs").SLOTS)
    assert len(pgtap_slots) == 5 and pgtap_slots.issubset(other_slots)
    assert not pgtap_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots | bigm_ordinary_slots | variables_slots | textsearch_slots | store_plans_slots | safeupdate_slots | wal2json_slots | tdigest_slots | background_slots | pgtt_slots | wait_sampling_slots | pgbouncer_fdw_slots)
    pgaudit_slots = set(mod("pgaudit-build-inputs").SLOTS)
    assert len(pgaudit_slots) == 5 and pgaudit_slots.issubset(other_slots)
    assert not pgaudit_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots | bigm_ordinary_slots | variables_slots | textsearch_slots | store_plans_slots | safeupdate_slots | wal2json_slots | tdigest_slots | background_slots | pgtt_slots | wait_sampling_slots | pgbouncer_fdw_slots | pgtap_slots)
    vector_slots = set(mod("vector-build-inputs").SLOTS)
    assert len(vector_slots) == 5 and vector_slots.issubset(other_slots)
    assert not vector_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots | bigm_ordinary_slots | variables_slots | textsearch_slots | store_plans_slots | safeupdate_slots | wal2json_slots | tdigest_slots | background_slots | pgtt_slots | wait_sampling_slots | pgbouncer_fdw_slots | pgtap_slots | pgaudit_slots)
    qualstats_slots = set(mod("pg-qualstats-build-inputs").SLOTS)
    assert len(qualstats_slots) == 5 and qualstats_slots.issubset(other_slots)
    assert not qualstats_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots | bigm_ordinary_slots | variables_slots | textsearch_slots | store_plans_slots | safeupdate_slots | wal2json_slots | tdigest_slots | background_slots | pgtt_slots | wait_sampling_slots | pgbouncer_fdw_slots | pgtap_slots | pgaudit_slots | vector_slots)
    ip4r_slots = set(mod("ip4r-build-inputs").SLOTS)
    assert len(ip4r_slots) == 5 and ip4r_slots.issubset(other_slots)
    assert not ip4r_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots | bigm_ordinary_slots | variables_slots | textsearch_slots | store_plans_slots | safeupdate_slots | wal2json_slots | tdigest_slots | background_slots | pgtt_slots | wait_sampling_slots | pgbouncer_fdw_slots | pgtap_slots | pgaudit_slots | vector_slots | qualstats_slots)
    incremental_slots = set(mod("incremental-build-inputs").SLOTS)
    assert len(incremental_slots) == 5 and incremental_slots.issubset(other_slots)
    assert not incremental_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots | bigm_ordinary_slots | variables_slots | textsearch_slots | store_plans_slots | safeupdate_slots | wal2json_slots | tdigest_slots | background_slots | pgtt_slots | wait_sampling_slots | pgbouncer_fdw_slots | pgtap_slots | pgaudit_slots | vector_slots | qualstats_slots | ip4r_slots)
    credcheck_slots = set(mod("credcheck-build-inputs").SLOTS)
    assert len(credcheck_slots) == 5 and credcheck_slots.issubset(other_slots)
    assert not credcheck_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots | bigm_ordinary_slots | variables_slots | textsearch_slots | store_plans_slots | safeupdate_slots | wal2json_slots | tdigest_slots | background_slots | pgtt_slots | wait_sampling_slots | pgbouncer_fdw_slots | pgtap_slots | pgaudit_slots | vector_slots | qualstats_slots | ip4r_slots | incremental_slots)
    system_stats_slots = set(mod("system-stats-build-inputs").SLOTS)
    assert len(system_stats_slots) == 5 and system_stats_slots.issubset(other_slots)
    assert not system_stats_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots | bigm_ordinary_slots | variables_slots | textsearch_slots | store_plans_slots | safeupdate_slots | wal2json_slots | tdigest_slots | background_slots | pgtt_slots | wait_sampling_slots | pgbouncer_fdw_slots | pgtap_slots | pgaudit_slots | vector_slots | qualstats_slots | ip4r_slots | incremental_slots | credcheck_slots)
    pgsentinel_slots = set(mod("pgsentinel-build-inputs").SLOTS)
    assert len(pgsentinel_slots) == 4 and pgsentinel_slots.issubset(other_slots)
    assert not pgsentinel_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots | bigm_ordinary_slots | variables_slots | textsearch_slots | store_plans_slots | safeupdate_slots | wal2json_slots | tdigest_slots | background_slots | pgtt_slots | wait_sampling_slots | pgbouncer_fdw_slots | pgtap_slots | pgaudit_slots | vector_slots | qualstats_slots | ip4r_slots | incremental_slots | credcheck_slots | system_stats_slots)
    pguint_slots = set(mod("pguint-build-inputs").SLOTS)
    assert len(pguint_slots) == 5 and pguint_slots.issubset(other_slots)
    assert not pguint_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots | bigm_ordinary_slots | variables_slots | textsearch_slots | store_plans_slots | safeupdate_slots | wal2json_slots | tdigest_slots | background_slots | pgtt_slots | wait_sampling_slots | pgbouncer_fdw_slots | pgtap_slots | pgaudit_slots | vector_slots | qualstats_slots | ip4r_slots | incremental_slots | credcheck_slots | system_stats_slots | pgsentinel_slots)
    pgsentinel15_slots = set(mod("pgsentinel-pg15-build-inputs").SLOTS)
    assert len(pgsentinel15_slots) == 1 and pgsentinel15_slots.issubset(other_slots)
    assert not pgsentinel15_slots.intersection(priority_slots | q3_slots | plpgsql_slots | notice_slots | statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots | bigm_ordinary_slots | variables_slots | textsearch_slots | store_plans_slots | safeupdate_slots | wal2json_slots | tdigest_slots | background_slots | pgtt_slots | wait_sampling_slots | pgbouncer_fdw_slots | pgtap_slots | pgaudit_slots | vector_slots | qualstats_slots | ip4r_slots | incremental_slots | credcheck_slots | system_stats_slots | pgsentinel_slots | pguint_slots)
    hint_early_slots=set(mod("hint-early-build-inputs").SLOTS)
    assert len(hint_early_slots)==2 and hint_early_slots.issubset(other_slots) and hint_early_slots.isdisjoint(priority_slots | q3_slots | notice_slots)
    pllua_slots=set(mod("pllua-build-inputs").SLOTS)
    assert len(pllua_slots)==1 and pllua_slots.issubset(other_slots) and pllua_slots.isdisjoint(priority_slots | q3_slots | notice_slots | hint_early_slots)
    unreviewed_slots = sorted(other_slots - notice_slots - q3_slots - plpgsql_slots - statviz_slots - dbms_metadata_slots - permissions_slots - track_settings_slots - faceting_slots - index_advisor_slots - jobmon_slots - plan_filter_slots - failover_slots - bigm_ordinary_slots - variables_slots - textsearch_slots - store_plans_slots - safeupdate_slots - wal2json_slots - tdigest_slots - background_slots - pgtt_slots - wait_sampling_slots - pgbouncer_fdw_slots - pgtap_slots - pgaudit_slots - vector_slots - qualstats_slots - ip4r_slots - incremental_slots - credcheck_slots - system_stats_slots - pgsentinel_slots - pguint_slots - pgsentinel15_slots - hint_early_slots - pllua_slots)
    assert len(unreviewed_slots) == 34
    assert manifest_obj["formalBindingCount"] == 0
    guard += 1

    # 2. Positive tests across ALL 61/61 reviewed NOTICE slots
    max_envelope = 0
    max_payload = 0
    for slot in n61.SLOTS:
        r = n61.route(slot, ROOT)
        plan2, row = prep.row_plan(slot)
        assert row["slot_key"] == slot and row["kind"] == "BUILD_COMPARE"
        assert row["depends_on_provider_slots"] == []
        assert row["selected_SDK_edge"] is False
        source = n61.planned_reference(ROOT, slot)
        assert source["actualGitCheckoutVerified"] is False and source["formalBindingCount"] == 0
        live, sdk, iso, approval = make_base_fixtures(slot, row, r, head, now)

        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            lp = tmp / "live.json"; lp.write_bytes(packet(live))
            sr = tmp / "source.json"; sr.write_bytes(packet(source))
            sp = tmp / "sdk.json"; sp.write_bytes(packet(sdk))
            ip = tmp / "iso.json"; ip.write_bytes(packet(iso))
            frame_dir = tmp / "frame"
            with patch.object(prep, "current_head", return_value=head), contextlib.redirect_stdout(io.StringIO()):
                prep.make_frame(types.SimpleNamespace(
                    slot=slot, expected_commit=head, live_preflight=lp,
                    source_reference=sr, sdk_receipt=sp, isolation_receipt=ip,
                    out=frame_dir, winflex_receipt=None, curl_receipt=None,
                    provider_reference=None, producer_frame=None, producer_approval=None,
                ))
                fr = (frame_dir / "private-frame.json").read_bytes()
                m = q.parse(fr)
                approval["candidate_input_manifest_sha256"] = n61.sha(fr)
                ap = tmp / "approval.json"; ap.write_bytes(packet(approval))
                out = tmp / "dispatch.json"
                prep.pack(types.SimpleNamespace(
                    slot=slot, expected_commit=head, inputs=frame_dir,
                    approval=ap, output=out,
                ))
                payload_bytes = out.read_bytes()
                payload = q.parse(payload_bytes)
                assert payload["slot"] == slot and payload["mode"] == "build_compare"
                assert payload["allow_pinned_get"] is True
                env_files = q.read_files(payload["private_input_envelope"], slot)
                assert set(env_files) == q.fields_for(slot)
                assert len(env_files) == 6
                max_envelope = max(max_envelope, len(payload["private_input_envelope"]))
                max_payload = max(max_payload, len(payload_bytes))

                # Verify semantic inputs & allow_* flags
                v = w.validate_single_slot_frame(
                    plan2, row, "BUILD_COMPARE", m, n61.sha(fr), approval, n61.sha(ap.read_bytes())
                )
                iv = v["input_values"]
                assert iv["allow_build_only"] is True
                assert iv["allow_runtime_witness"] is False
                assert iv["allow_edb_get"] is True
                assert iv["allow_source_get"] is True
                assert iv["allow_winflex_get"] is False
                assert iv["allow_prior_artifact"] is False
                assert iv["allow_public_output"] is False
                assert v["formalBindingCount"] == 0
                assert v["actualDispatchPerformed"] is False

        # Verify main() clears the eligibility gate (reaches PRIVATE_INPUT_RECEIPTS, not HOLD_EXACT_ONE_REVIEWED_PRIORITY_SLOT)
        rc, rb = check_main_eligibility_gate(slot, "build_compare", head)
        assert rc == 2 and rb["phase"] == "PRIVATE_INPUT_RECEIPTS" and rb["reason"] != "EXACT_ONE_REVIEWED_PRIORITY_SLOT"

        # Verify observe_diagnostic positive check on synthetic unsigned-inner.zip
        dg = synthetic_diagnostic_zip(slot, row, r, head)
        src_obs = {"actualGitCheckoutVerified": True, "actualCommit": r["source_commit"]}
        rb_obs = {
            "schema": "pgextwin.final-private-build-readback/v1",
            "slot": slot,
            "mode": "BUILD_COMPARE",
            "formalBindingCount": 0,
            "commit": head,
            "stage": {
                "packageSha256": n61.sha(dg),
                "packageBytes": len(dg),
                "sdkSha256": row["sdk_expected"]["sha256"],
            },
        }
        obs = n61.observe_diagnostic(ROOT, slot, dg, src_obs, rb_obs)
        assert obs["status"] == "MATCH_NOTICE_61_DECLARED_NOTICE_MEMBERS_DIAGNOSTIC_ONLY"
        assert obs["actualFinalNoticeClosure"] is False and obs["formalBindingCount"] == 0
        pos += 1

    # 3. Negative: ALL 34/34 still-unreviewed slots MUST HOLD with EXACT_ONE_REVIEWED_PRIORITY_SLOT
    for bad_slot in unreviewed_slots:
        rc, rb = check_main_eligibility_gate(bad_slot, "build_compare", head)
        assert rc == 2 and rb["reason"] == "EXACT_ONE_REVIEWED_PRIORITY_SLOT", (bad_slot, rb)
        neg += 1

    # The fifty-four reviewed ordinary routes reach genuine-input checks, never success without inputs.
    for admitted_slot in sorted(statviz_slots | dbms_metadata_slots | permissions_slots | track_settings_slots | faceting_slots | index_advisor_slots | jobmon_slots | plan_filter_slots | failover_slots | bigm_ordinary_slots | variables_slots | textsearch_slots | store_plans_slots | safeupdate_slots | wal2json_slots | tdigest_slots | background_slots | pgtt_slots | wait_sampling_slots | pgbouncer_fdw_slots | pgtap_slots | pgaudit_slots | vector_slots | qualstats_slots | ip4r_slots | incremental_slots | credcheck_slots | system_stats_slots | pgsentinel_slots | pguint_slots | pgsentinel15_slots | hint_early_slots | pllua_slots):
        rc, rb = check_main_eligibility_gate(admitted_slot, "build_compare", head)
        assert rc == 2 and rb["phase"] == "PRIVATE_INPUT_RECEIPTS" and rb["reason"] != "EXACT_ONE_REVIEWED_PRIORITY_SLOT", (admitted_slot, rb)
        neg += 1

    # Bogus slots also HOLD
    for bogus in ("nonexistent|15", "pgmq|20", "pgmq|14", "h3|99", ""):
        rc, rb = check_main_eligibility_gate(bogus, "build_compare", head)
        assert rc == 2 and rb["reason"] == "EXACT_ONE_REVIEWED_PRIORITY_SLOT", (bogus, rb)
        neg += 1

    # 4. Negative: runtime_witness rejected for ALL 61/61 NOTICE slots
    for slot in n61.SLOTS:
        rc, rb = check_main_eligibility_gate(slot, "runtime_witness", head)
        assert rc == 2 and rb["reason"] == "EXACT_NOTICE_61_BUILD_ONLY_MODE", (slot, rb)
        neg += 1

    # 5. Negative: Guard enforcement (stale capsule/approval, attempt>1, tampered SHA, allow_* flags, formal=0)
    for sample_slot in ("pgmq|15", "pg_cron|19", "orafce|15", "h3|15"):
        r = n61.route(sample_slot, ROOT)
        plan2, row = prep.row_plan(sample_slot)
        source = n61.planned_reference(ROOT, sample_slot)
        live, sdk, iso, approval = make_base_fixtures(sample_slot, row, r, head, now)
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            lp = tmp / "live.json"; lp.write_bytes(packet(live))
            sr = tmp / "source.json"; sr.write_bytes(packet(source))
            sp = tmp / "sdk.json"; sp.write_bytes(packet(sdk))
            ip = tmp / "iso.json"; ip.write_bytes(packet(iso))
            frame_dir = tmp / "frame"
            with patch.object(prep, "current_head", return_value=head), contextlib.redirect_stdout(io.StringIO()):
                prep.make_frame(types.SimpleNamespace(
                    slot=sample_slot, expected_commit=head, live_preflight=lp,
                    source_reference=sr, sdk_receipt=sp, isolation_receipt=ip,
                    out=frame_dir, winflex_receipt=None, curl_receipt=None,
                    provider_reference=None, producer_frame=None, producer_approval=None,
                ))
            fr = (frame_dir / "private-frame.json").read_bytes()
            m = q.parse(fr)
            fsha = n61.sha(fr)
            approval["candidate_input_manifest_sha256"] = fsha
            c_ctx = {
                "repo": "pgextwin/private-prep",
                "id": 987654321,
                "ref": "refs/heads/candidate/final-296-v1",
                "head": head,
            }

            # 5a. Stale approval (>900s)
            stale_a = dict(approval, recorded_epoch=now - 901)
            expect_reject(lambda: w.validate_single_slot_frame(plan2, row, "BUILD_COMPARE", m, fsha, stale_a, n61.sha(packet(stale_a))), "stale preflight/approval")
            neg += 1

            # 5b. Stale preflight (>900s)
            stale_m = copy.deepcopy(m)
            stale_m["live_preflight_record"]["observed_epoch"] = now - 901
            stale_mf = packet(stale_m)
            a_for_stale_m = dict(approval, candidate_input_manifest_sha256=n61.sha(stale_mf))
            expect_reject(lambda: w.validate_single_slot_frame(plan2, row, "BUILD_COMPARE", stale_m, n61.sha(stale_mf), a_for_stale_m, n61.sha(packet(a_for_stale_m))), "stale preflight/approval")
            neg += 1

            # 5c. Attempt > 1 in approval
            att2_a = dict(approval, attempt=2)
            expect_reject(lambda: w.validate_single_slot_frame(plan2, row, "BUILD_COMPARE", m, fsha, att2_a, n61.sha(packet(att2_a))))
            neg += 1

            # 5d. Attempt > 1 in preflight
            att2_m = copy.deepcopy(m)
            att2_m["live_preflight_record"]["attempt"] = 2
            att2_mf = packet(att2_m)
            a_att2_m = dict(approval, candidate_input_manifest_sha256=n61.sha(att2_mf))
            expect_reject(lambda: w.validate_single_slot_frame(plan2, row, "BUILD_COMPARE", att2_m, n61.sha(att2_mf), a_att2_m, n61.sha(packet(a_att2_m))))
            neg += 1

            # 5e. Tampered sdk_preflight capsule (wrong approval hash in capsule)
            (frame_dir / "approval.json").write_bytes(packet(approval))
            bad_capsule = f"v1:{row['planned_scope']}:{head}:{now}:{'0'*64}:{row['sdk_expected']['sha256']}"
            expect_reject(
                lambda: w.frame_inputs(c_ctx, row, "BUILD_COMPARE", plan2, types.SimpleNamespace(allow_pinned_get="true", sdk_preflight=bad_capsule), frame_dir.resolve()),
                "EXACT_GENUINE_SINGLE_SLOT_CAPSULE",
            )
            neg += 1

            # 5f. allow_pinned_get=false rejected
            v_ok = w.validate_single_slot_frame(plan2, row, "BUILD_COMPARE", m, fsha, approval, n61.sha(packet(approval)))
            good_capsule = v_ok["input_values"]["sdk_preflight"]
            expect_reject(
                lambda: w.frame_inputs(c_ctx, row, "BUILD_COMPARE", plan2, types.SimpleNamespace(allow_pinned_get="false", sdk_preflight=good_capsule), frame_dir.resolve()),
                "EXACT_OWNER_APPROVED_SDK_GET_ONLY",
            )
            neg += 1

            # 5g. Disallowed allow_*_artifact / winflex / curl / wheels / formal flags rejected
            bad_variants = [
                dict(approval, allow_pinned_winflex_get=True),
                dict(approval, allow_pinned_curl_get=True),
                dict(approval, allow_pinned_plpgsql_tool_wheels_get=True),
                dict(approval, allow_pinned_provider_artifact_get=True),
                dict(approval, allow_pinned_record_artifact_get=True),
                dict(approval, allow_pinned_timeseries_provider_artifact_get=True),
                dict(approval, no_formal_actions=False),
                dict(approval, no_other_external_get_or_public_output=False),
                dict(approval, source_commit="0" * 40),
            ]
            if r["adapter_external_fetch_kind"] == "meson-ninja-pypi-wheels":
                bad_variants.append(dict(approval, allow_pinned_meson_ninja_get=False))
                bad_variants.append(dict(approval, meson_ninja_pins=list(reversed(manifest_obj["mesonNinjaPins"]))))
            elif r["adapter_external_fetch_kind"] == "h3-core-cmake-fetchcontent":
                bad_variants.append(dict(approval, allow_pinned_h3_core_fetch_get=False))
                bad_variants.append(dict(approval, h3_core_pin={**manifest_obj["h3CorePin"], "sha256": "0" * 64}))
            else:
                bad_variants.append(dict(approval, allow_pinned_meson_ninja_get=True, meson_ninja_pins=manifest_obj["mesonNinjaPins"]))
                bad_variants.append(dict(approval, allow_pinned_h3_core_fetch_get=True, h3_core_pin=manifest_obj["h3CorePin"]))
            for bad_a in bad_variants:
                expect_reject(lambda b_a=bad_a: w.validate_single_slot_frame(plan2, row, "BUILD_COMPARE", m, fsha, b_a, n61.sha(packet(b_a))))
                neg += 1

    # 6. Negative: private-context.py rejects GITHUB_RUN_ATTEMPT=2
    with patch.object(pc.os, "name", "nt"), patch.dict(
        pc.os.environ,
        {
            "RUNNER_OS": "Windows",
            "GITHUB_REPOSITORY": "pgextwin/private-prep",
            "GITHUB_EVENT_NAME": "workflow_dispatch",
            "GITHUB_RUN_ATTEMPT": "2",
            "GITHUB_REF": "refs/heads/candidate/final-296-v1",
            "GITHUB_SHA": head,
        },
        clear=False,
    ):
        expect_reject(lambda: pc.context(head), "EXACT_PRIVATE_CANDIDATE_REF_ATTEMPT")
        neg += 1

    # 7. Workflow guard invariants (single-slot-final.yml + central-extension-attested.yml)
    wf_single = (ROOT / ".github/workflows/single-slot-final.yml").read_text(encoding="utf-8")
    wf_central = (ROOT / ".github/workflows/central-extension-attested.yml").read_text(encoding="utf-8")
    assert "workflow_dispatch:" in wf_single and "options: [build_compare, runtime_witness]" in wf_single
    assert "github.run_attempt == 1" in wf_central
    assert "group: final-296-private-diagnostic" in wf_central
    assert "cancel-in-progress: false" in wf_central
    assert "persist-credentials: false" in wf_central
    assert "github.ref == 'refs/heads/candidate/final-296-v1'" in wf_central
    assert "github.event.repository.private == true" in wf_central
    guard += 1

    # 8. Verify upstreamStartMarker slice logic (pldebugger) on synthetic bytes
    pld_notice = (ROOT / "build/extensions/pldebugger/licenses/UPSTREAM-LICENSE-NOTICE").read_bytes()
    synthetic_readme = b"# pldebugger\n\nSome intro text.\n\n" + pld_notice
    marker = manifest_obj["extensions"]["pldebugger"]["noticeFiles"]["licenses/UPSTREAM-LICENSE-NOTICE"]["upstreamStartMarker"]
    idx = synthetic_readme.find(marker.encode("utf-8"))
    assert idx > 0 and synthetic_readme[idx:] == pld_notice
    guard += 1

    total = pos + neg + guard
    print(
        f"NOTICE_61_ELIGIBILITY_TESTS_OK total={total} positive={pos}/61 negative={neg} guards={guard} "
        f"unreviewed_hold=34/34 ordinary_missing_inputs_hold=146/146 runtime_rejected=61/61 max_envelope_chars={max_envelope} max_payload_bytes={max_payload} "
        f"formalBindingCount=0; no GET/run/approval/dispatch"
    )


if __name__ == "__main__":
    main()
