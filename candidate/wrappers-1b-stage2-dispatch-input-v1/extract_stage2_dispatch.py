#!/usr/bin/env python3
"""Mechanically extract stage2 workflow_dispatch inputs from staging PR #2133."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

SOURCE_REF = "origin/pr-2133"
SOURCE_PR = 2133
SOURCE_BRANCH = "candidate/wrappers-1b-staged-measurement-v1"
WORKFLOW_PATH = ".github/workflows/wrappers-win32-probe.yml"
DISPATCH_PG_ORDER = ["18", "17", "16", "15"]

STAGE1_COMPLETED_RUNS = {
    "15": {"runId": 53066015244, "conclusion": "success"},
    "16": {"runId": 53066026972, "conclusion": "success"},
    "17": {"runId": 53066038308, "conclusion": "success"},
    "18": {"runId": 53065656182, "conclusion": "success"},
}

# Verified against upstream supabase/wrappers v0.6.4 (1f5b3f6905bd5b2c5d0299957c374994297cf373)
# wrappers/Cargo.toml + Cargo.lock + crates.io feature/license metadata for x86_64-pc-windows-msvc.
CDLA_PERMISSIVE_BLOCKED_FDWS = {
    "bigquery_fdw": "gcp-bigquery-client 0.25.1 (default rust-tls -> reqwest/rustls-tls) -> webpki-roots 1.0.3 (CDLA-Permissive-2.0)",
    "mysql_fdw": "mysql_async 0.36.1 (default-rustls -> rustls-tls) -> webpki-roots 0.26.11 -> 1.0.3 (CDLA-Permissive-2.0)",
    "mongodb_fdw": "mongodb 3.7.0 (rustls-tls) -> webpki-roots 1.0.3 (CDLA-Permissive-2.0)",
}


def git_show(ref_and_path: str) -> str:
    return subprocess.check_output(["git", "show", ref_and_path], text=True)


def parse_handler_overrides(probe_ps1: str) -> dict[str, str]:
    match = re.search(r"\$handlerName=@\{([^}]+)\}", probe_ps1)
    if not match:
        raise ValueError("Could not locate $handlerName map in probe.ps1")
    overrides: dict[str, str] = {}
    for pair in match.group(1).split(";"):
        pair = pair.strip()
        if not pair:
            continue
        k, v = pair.split("=", 1)
        overrides[k.strip()] = v.strip().strip("'\"")
    return overrides


def parse_accept_licenses(probe_ps1: str) -> list[str]:
    match = re.search(r"\$accept=@\(([^)]+)\)", probe_ps1)
    if not match:
        raise ValueError("Could not locate $accept list in probe.ps1")
    return [item.strip().strip("'\"") for item in match.group(1).split(",") if item.strip()]


def parse_workflow_inputs(workflow_yml: str) -> list[str]:
    keys: list[str] = []
    in_inputs = False
    for line in workflow_yml.splitlines():
        if re.match(r"^    inputs:\s*$", line):
            in_inputs = True
            continue
        if in_inputs:
            if re.match(r"^[^\s]|^  [^\s]", line):
                break
            m = re.match(r"^      ([A-Za-z0-9_]+):\s*$", line)
            if m:
                keys.append(m.group(1))
    return keys


def build_pack() -> dict:
    source_head = subprocess.check_output(["git", "rev-parse", SOURCE_REF], text=True).strip()
    inp = json.loads(git_show(f"{SOURCE_REF}:candidate/wrappers-1b-staged/input.json"))
    probe_ps1 = git_show(f"{SOURCE_REF}:candidate/wrappers-1b-staged/probe.ps1")
    workflow_yml = git_show(f"{SOURCE_REF}:{WORKFLOW_PATH}")

    stage1_fdws = list(inp["stages"]["stage1"]["fdws"])
    stage2_fdws = list(inp["stages"]["stage2"]["fdws"])
    stage3_fdws = list(inp["stages"]["stage3"]["fdws"])
    pg_majors = sorted(inp["postgresql"].keys(), key=int)
    handler_overrides = parse_handler_overrides(probe_ps1)
    accept_licenses = parse_accept_licenses(probe_ps1)
    workflow_input_keys = parse_workflow_inputs(workflow_yml)

    cdla_in_accept = "CDLA-Permissive-2.0" in accept_licenses
    llvm_in_accept = "Apache-2.0 WITH LLVM-exception" in accept_licenses

    fdw_rows = []
    for idx, fdw in enumerate(stage2_fdws, start=1):
        prefix = handler_overrides.get(fdw, fdw)
        origin = "stage1_baseline" if fdw in stage1_fdws else "stage2_added"
        cdla_reason = CDLA_PERMISSIVE_BLOCKED_FDWS.get(fdw)
        cdla_blocks = (cdla_reason is not None) and (not cdla_in_accept)
        fdw_rows.append(
            {
                "index": idx,
                "fdw": fdw,
                "originStage": origin,
                "pgSlots": pg_majors,
                "handler": f"{prefix}_handler",
                "validator": f"{prefix}_validator",
                "knownGapImpact": {
                    "cdlaPermissive20": {
                        "blocksStage2": cdla_blocks,
                        "dependencyPath": cdla_reason,
                    },
                    "apache20WithLlvmException": {
                        "blocksStage2": False,
                        "note": "No stage2 FDW pulls wasmtime/cranelift; stage3 wasm_fdw only.",
                    },
                    "duckdbLicenseOriginal": {
                        "blocksStage2": False,
                        "note": "duckdb_fdw is in stage3 only; zero stage2 FDWs depend on duckdb.",
                    },
                },
            }
        )

    dispatch_order = []
    for step, pg in enumerate(DISPATCH_PG_ORDER, start=1):
        if pg not in inp["postgresql"]:
            raise ValueError(f"PG{pg} missing from #2133 input.json")
        probe_feature = f"stage2-pg{pg}"
        dispatch_order.append(
            {
                "order": step,
                "pgMajor": int(pg),
                "pgBinaryVersion": inp["postgresql"][pg]["version"],
                "role": "canary_first" if step == 1 else "remaining_slot",
                "workflow": WORKFLOW_PATH,
                "ref": SOURCE_BRANCH,
                "inputs": {
                    "expected_commit": source_head,
                    "probe_feature": probe_feature,
                },
                "expectedArtifact": f"wrappers-{probe_feature}-receipt",
                "expectedCommitNote": "Update expected_commit to PR #2133 post-fix 40-hex HEAD once dot commits the CDLA-Permissive-2.0 fix.",
            }
        )

    return {
        "schema": "pgextwin.wrappers-1b-stage2-dispatch-input/v1",
        "candidateOnly": True,
        "formalInclusion": False,
        "publication": False,
        "signature": False,
        "addsNewDenominatorsOrGates": False,
        "sourcePr": {
            "number": SOURCE_PR,
            "branch": SOURCE_BRANCH,
            "headAtExtraction": source_head,
            "modifiedByThisPr": False,
            "upstreamRepo": inp["upstreamRepo"],
            "upstreamTag": inp["tag"],
            "upstreamCommit": inp["commit"],
        },
        "stage1CompletedEvidence": {
            "headSha": source_head,
            "runs": STAGE1_COMPLETED_RUNS,
        },
        "workflow": {
            "path": WORKFLOW_PATH,
            "ref": SOURCE_BRANCH,
            "inputKeys": workflow_input_keys,
        },
        "stage2Summary": {
            "totalFdws": len(stage2_fdws),
            "stage1BaselineCount": len(stage1_fdws),
            "stage2AddedCount": len(stage2_fdws) - len(stage1_fdws),
            "pgSlots": pg_majors,
            "stage3OnlyFdws": [f for f in stage3_fdws if f not in stage2_fdws],
        },
        "stage2Fdws": fdw_rows,
        "dispatchOrder": dispatch_order,
        "knownGapsImpactOnStage2": {
            "cdlaPermissive20": {
                "presentInProbeAcceptAtHead": cdla_in_accept,
                "blocksStage2": (not cdla_in_accept),
                "blockingFdws": list(CDLA_PERMISSIVE_BLOCKED_FDWS.keys()),
                "blockingCount": len(CDLA_PERMISSIVE_BLOCKED_FDWS),
                "effect": "Because stage2 builds all 14 FDWs together in one cargo-about/cargo-deny run, any of these 3 FDWs stops the entire stage2 run at the licenses stage until CDLA-Permissive-2.0 is added to probe.ps1.",
            },
            "apache20WithLlvmException": {
                "presentInProbeAcceptAtHead": llvm_in_accept,
                "blocksStage2": False,
                "blockingFdws": [],
                "blockingCount": 0,
                "effect": "Does not stop stage2 (stage3 wasm_fdw only; wasi is target-gated and offers OR Apache-2.0 OR MIT).",
            },
            "duckdbLicenseOriginal": {
                "blocksStage2": False,
                "blockingFdws": [],
                "blockingCount": 0,
                "effect": "Does not stop stage2 (duckdb_fdw is in stage3 only).",
            },
        },
        "blockersAndConfirmationNeeded": [
            "At PR #2133 HEAD 75f352a4e4581d35367777623591fb152ac5c56c, probe.ps1 L148 $accept lacks 'CDLA-Permissive-2.0', which stops stage2 on bigquery_fdw, mysql_fdw, and mongodb_fdw during cargo-about/cargo-deny.",
            "Do not dispatch stage2 against 75f352a4e4581d35367777623591fb152ac5c56c; wait for dot's fix commit on PR #2133 and replace expected_commit with #2133's new 40-hex HEAD.",
        ],
    }


def render_readme(pack: dict) -> str:
    head = pack["sourcePr"]["headAtExtraction"]
    lines = [
        "# wrappers 1B stage2 workflow_dispatch 直接入力（#2133 現行定義からの機械抽出）",
        "",
        f"- 抽出元PR: `pgextwin/pgextwin-build-staging#{pack['sourcePr']['number']}`（branch `{pack['sourcePr']['branch']}`、抽出時点HEAD `{head}`、`#2133` 自体は未編集）",
        f"- stage1 実測完了前提（`headSha` `{head}`）: PG15 `53066015244` / PG16 `53066026972` / PG17 `53066038308` / PG18 `53065656182`（全4件 `success`）",
        "- 境界: `candidateOnly=true`, `formalInclusion=false`, `publication=false`, `signature=false`, 新規分母・ゲート・未完了項目追加なし",
        "",
        "## 1. stage2 対象FDW一覧・PG枠・既知不足3件の停止影響（全14件）",
        "",
        "| # | FDW | 区分 | PG枠 | `CDLA-Permissive-2.0` | `Apache-2.0 WITH LLVM-exception` | `duckdb LICENSE 原本` |",
        "| :-: | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for row in pack["stage2Fdws"]:
        origin_ja = "stage1土台" if row["originStage"] == "stage1_baseline" else "stage2追加"
        pgs = "PG" + "-".join([row["pgSlots"][0], row["pgSlots"][-1]])
        cdla = "**停止** (`webpki-roots`)" if row["knownGapImpact"]["cdlaPermissive20"]["blocksStage2"] else "影響なし"
        lines.append(f"| {row['index']} | `{row['fdw']}` | {origin_ja} | {pgs} | {cdla} | 影響なし | 影響なし |")

    lines.extend(
        [
            "",
            "### 既知不足3件の stage2 停止判定サマリ",
            "",
            "- **`CDLA-Permissive-2.0`**: **stage2 を停止させる（直接要因3件: `bigquery_fdw`, `mysql_fdw`, `mongodb_fdw`）**。`stage2` は14件一括で `cargo-about` / `cargo-deny` を実行するため、未修正のままでは `licenses` 段階で全枠失敗する。",
            "  - `bigquery_fdw`: `gcp-bigquery-client 0.25.1` (`rust-tls` → `reqwest/rustls-tls`) → `webpki-roots 1.0.3`",
            "  - `mysql_fdw`: `mysql_async 0.36.1` (`default-rustls` → `rustls-tls`) → `webpki-roots 0.26.11` → `1.0.3`",
            "  - `mongodb_fdw`: `mongodb 3.7.0` (`rustls-tls`) → `webpki-roots 1.0.3`",
            "- **`Apache-2.0 WITH LLVM-exception`**: **stage2 では停止なし（0件）**。該当クレート（`wasmtime` / `cranelift-*`）は `stage3` の `wasm_fdw` のみ。",
            "- **`duckdb LICENSE 原本`**: **stage2 では停止なし（0件）**。`duckdb_fdw` は `stage3` のみ。",
            "",
            "## 2. `workflow_dispatch` 直接入力値・dispatch順序",
            "",
            f"- `workflow`: `{pack['workflow']['path']}`",
            f"- `ref`: `{pack['workflow']['ref']}`",
            "- 入力キー（`wrappers-win32-probe.yml` 定義）: `expected_commit`, `probe_feature`",
            "",
            "| 順序 | PG枠 | `workflow` | `ref` | `expected_commit`（抽出時点値） | `probe_feature` | 想定receipt artifact |",
            "| :-: | :--- | :--- | :--- | :--- | :--- | :--- |",
        ]
    )
    for item in pack["dispatchOrder"]:
        role = "（先頭カナリア）" if item["order"] == 1 else ""
        lines.append(
            f"| {item['order']}{role} | PG{item['pgMajor']} (`{item['pgBinaryVersion']}`) | `{item['workflow']}` | `{item['ref']}` | `{item['inputs']['expected_commit']}` | `{item['inputs']['probe_feature']}` | `{item['expectedArtifact']}` |"
        )

    lines.extend(
        [
            "",
            "## 3. 詰まり・要確認事項",
            "",
            f"1. **dispatch前ブロッカー**: 抽出時点の `#2133` HEAD (`{head}`) では `probe.ps1` L148 `$accept` に `CDLA-Permissive-2.0` が未追加のため、このまま `stage2` を dispatch すると `bigquery_fdw` / `mysql_fdw` / `mongodb_fdw` の `webpki-roots` で `licenses` 段階が必ず失敗します。",
            "2. **`expected_commit` の更新必須**: dot による `#2133` 修正コミット反映後、上記表の `expected_commit` は `#2133` の**修正後最新40桁HEAD**へ差し替えてから `stage2-pg18` → `stage2-pg17` → `stage2-pg16` → `stage2-pg15` の順で単一枠 dispatch してください。",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    out_dir = Path(__file__).resolve().parent
    pack = build_pack()
    (out_dir / "stage2-dispatch-input.json").write_text(
        json.dumps(pack, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (out_dir / "README.md").write_text(render_readme(pack), encoding="utf-8")


if __name__ == "__main__":
    main()
