#!/usr/bin/env python3
"""Cutover-ready direct-apply bundle for the 21 not-yet-live non-included items.

Builds on PR #1621 (ee8d9a3af00ba1ef30e28575ea68e86b551d1f5d) and reconciles
pgextwin/catalog-clean-candidate (PR #2 c7a910f2a86abe5ce05bb61d12b92b31d9bc92f3)
with live pgextwin/catalog (main 69cebbe314d2f0ae44406d215c6184c30ded020b,
schemaVersion=1) so all 21 items (42 EN/JA displays) can be applied immediately
upon cutover approval without manual copy editing.
"""

from __future__ import annotations

import argparse
import copy
import difflib
import json
import sys
from pathlib import Path
from urllib.parse import urlparse

DIR = Path(__file__).resolve().parent
JSON_PATH = DIR / "not-included-21-direct-apply.json"
PATCH_PATH = DIR / "catalog-live-not-included.patch"

SOURCE_ANCHORS = {
    "catalogCleanCandidateRepo": "pgextwin/catalog-clean-candidate",
    "catalogCleanCandidatePr": 2,
    "catalogCleanCandidateHead": "c7a910f2a86abe5ce05bb61d12b92b31d9bc92f3",
    "catalogLiveRepo": "pgextwin/catalog",
    "catalogLiveMainHead": "69cebbe314d2f0ae44406d215c6184c30ded020b",
    "candidateAuditPr": 1621,
    "candidateAuditHead": "ee8d9a3af00ba1ef30e28575ea68e86b551d1f5d",
}

LIVE_EXISTING_CLI_UNSUPPORTED_IDS = [
    "pgroonga",
    "pg_lockout",
    "pg_prohibit_commands",
    "pgagent",
    "edb_language_pack",
    "asp_bluefin",
    "postgresql_minor_updates",
    "edb_commercial_tools",
]

LAST_REVIEWED_ON = "2026-12-21"

ITEMS_21: list[dict] = [
    {
        "id": "semver",
        "displayName": {"en": "semver", "ja": "semver"},
        "officialUrl": "https://github.com/theory/pg-semver",
        "officialLabel": {
            "en": "pg-semver GitHub repository",
            "ja": "pg-semver 公式 GitHub リポジトリ",
        },
        "reason": {
            "en": "A Windows/MSVC declaration fix and integer-range handling remain unresolved upstream.",
            "ja": "Windows/MSVCでの宣言と整数境界の上流修正待ちです。",
        },
        "lastReviewedOn": LAST_REVIEWED_ON,
    },
    {
        "id": "pg_uuidv7",
        "displayName": {"en": "pg_uuidv7", "ja": "pg_uuidv7"},
        "officialUrl": "https://github.com/fboulnois/pg_uuidv7",
        "officialLabel": {
            "en": "pg_uuidv7 GitHub repository",
            "ja": "pg_uuidv7 公式 GitHub リポジトリ",
        },
        "reason": {
            "en": "The reviewed release provides source distributions. Windows deliverables for the target majors have not been verified. PostgreSQL's built-in UUIDv7 function does not necessarily replace the whole extension.",
            "ja": "審査したリリースにはソース配布がありますが、対象PGメジャーのWindows配布物は検証できていません。PG18以降の組み込み関数は拡張機能全体の代替とは限りません。",
        },
        "lastReviewedOn": LAST_REVIEWED_ON,
    },
    {
        "id": "hll",
        "displayName": {"en": "postgresql-hll", "ja": "postgresql-hll"},
        "officialUrl": "https://github.com/citusdata/postgresql-hll",
        "officialLabel": {
            "en": "postgresql-hll GitHub repository",
            "ja": "postgresql-hll 公式 GitHub リポジトリ",
        },
        "reason": {
            "en": "A source release is available, but Windows builds, aggregation behavior and bundled notices such as MurmurHash have not been verified.",
            "ja": "審査したソース版は対象にできますが、Windowsでのビルド・集計動作とMurmurHash等の同梱通知を照合していません。",
        },
        "lastReviewedOn": LAST_REVIEWED_ON,
    },
    {
        "id": "pg_jsonschema",
        "displayName": {"en": "pg_jsonschema", "ja": "pg_jsonschema"},
        "officialUrl": "https://github.com/supabase/pg_jsonschema",
        "officialLabel": {
            "en": "pg_jsonschema GitHub repository",
            "ja": "pg_jsonschema 公式 GitHub リポジトリ",
        },
        "reason": {
            "en": "The reviewed pgrx configuration has no PostgreSQL 19 feature, and official Windows coverage has not been established.",
            "ja": "審査した版のpgrx構成にPG19機能がなく、公式成果物のWindows対象範囲も確認できません。",
        },
        "lastReviewedOn": LAST_REVIEWED_ON,
    },
    {
        "id": "periods",
        "displayName": {"en": "periods", "ja": "periods"},
        "officialUrl": "https://github.com/xocolatl/periods",
        "officialLabel": {
            "en": "periods GitHub repository",
            "ja": "periods 公式 GitHub リポジトリ",
        },
        "reason": {
            "en": "Upstream source tag v1.2.3 lists PostgreSQL 18 in its Linux test matrix. Windows compatibility, the btree_gist dependency and PostgreSQL 19 support are not yet verified.",
            "ja": "上流のソースタグv1.2.3にはPG18向けLinux検証の記載がありますが、Windowsでの動作とbtree_gist依存、PG19対応は未確認です。",
        },
        "lastReviewedOn": LAST_REVIEWED_ON,
    },
    {
        "id": "sqlite_fdw",
        "displayName": {"en": "sqlite_fdw", "ja": "sqlite_fdw"},
        "officialUrl": "https://github.com/pgspider/sqlite_fdw",
        "officialLabel": {
            "en": "sqlite_fdw GitHub repository",
            "ja": "sqlite_fdw 公式 GitHub リポジトリ",
        },
        "reason": {
            "en": "Upstream PostgreSQL 18/19 support is not established for the reviewed version; Windows builds and SQLite provenance are also unverified.",
            "ja": "審査版でPG18/19の上流対応が確定せず、WindowsビルドとSQLite依存の来歴も未検証です。",
        },
        "lastReviewedOn": LAST_REVIEWED_ON,
    },
    {
        "id": "icu_ext",
        "displayName": {"en": "icu_ext", "ja": "icu_ext"},
        "officialUrl": "https://github.com/dverite/icu_ext",
        "officialLabel": {
            "en": "icu_ext GitHub repository",
            "ja": "icu_ext 公式 GitHub リポジトリ",
        },
        "reason": {
            "en": "Upstream v1.11.0 documents PostgreSQL 19 compatibility. The Windows ICU library, data, notices and ABI remain unverified.",
            "ja": "上流v1.11.0にはPG19対応が明記されています。Windowsで使用するICUのライブラリ・データ・通知と互換性は未確認です。",
        },
        "lastReviewedOn": LAST_REVIEWED_ON,
    },
    {
        "id": "pg_hashids",
        "displayName": {"en": "pg_hashids", "ja": "pg_hashids"},
        "officialUrl": "https://github.com/iCyberon/pg_hashids",
        "officialLabel": {
            "en": "pg_hashids GitHub repository",
            "ja": "pg_hashids 公式 GitHub リポジトリ",
        },
        "reason": {
            "en": "The reviewed untagged 1.3 source is distinct from the upstream v1.2.1 tag. Bundled Hashids C carries a separate MIT notice, and Windows builds for the target PostgreSQL majors remain unverified.",
            "ja": "審査した未タグの1.3ソースと上流タグv1.2.1は区別しています。組み込みHashids Cには別のMIT通知があり、対象PGメジャーのWindowsビルドは未確認です。",
        },
        "lastReviewedOn": LAST_REVIEWED_ON,
    },
    {
        "id": "sslutils",
        "displayName": {"en": "sslutils", "ja": "sslutils"},
        "officialUrl": "https://github.com/EnterpriseDB/sslutils",
        "officialLabel": {
            "en": "sslutils GitHub repository",
            "ja": "sslutils 公式 GitHub リポジトリ",
        },
        "reason": {
            "en": "This Windows build is not included in the next catalog while the rights holder clarifies the difference between the root license and the C source notice.",
            "ja": "ルートのライセンスとCソースの表記が一致しないため、この版のWindowsバイナリは次の構成に収録しません。再配布条件は権利者に確認中です。",
        },
        "lastReviewedOn": LAST_REVIEWED_ON,
    },
    {
        "id": "file_textarray_fdw",
        "displayName": {"en": "file_textarray_fdw", "ja": "file_textarray_fdw"},
        "officialUrl": "https://github.com/adunstan/file_text_array_fdw",
        "officialLabel": {
            "en": "file_text_array_fdw GitHub repository",
            "ja": "file_text_array_fdw 公式 GitHub リポジトリ",
        },
        "reason": {
            "en": "The PostgreSQL 15–19 source branches declare the PostgreSQL License in META.json, but the full terms for the reviewed versions are not established. An upstream reply is pending and Windows packages remain unverified.",
            "ja": "PG15～19向けソースのMETA.jsonにはPostgreSQL Licenseとありますが、対象版のライセンス本文が確認できず、上流の回答を待っています。Windows配布物も未検証です。",
        },
        "lastReviewedOn": LAST_REVIEWED_ON,
    },
    {
        "id": "pldotnet",
        "displayName": {"en": "PL/.NET", "ja": "PL/.NET"},
        "officialUrl": "https://github.com/Brick-Abode/pldotnet",
        "officialLabel": {
            "en": "PL/.NET GitHub repository",
            "ja": "PL/.NET 公式 GitHub リポジトリ",
        },
        "reason": {
            "en": "The published RC documents Linux packaging and explicitly says it is not packaged for Windows.",
            "ja": "公開RCの上流配布はLinux向けで、Windowsパッケージは未提供と明記されています。",
        },
        "lastReviewedOn": LAST_REVIEWED_ON,
    },
    {
        "id": "timescaledb_toolkit",
        "displayName": {"en": "TimescaleDB Toolkit", "ja": "TimescaleDB Toolkit"},
        "officialUrl": "https://github.com/timescale/timescaledb-toolkit",
        "officialLabel": {
            "en": "TimescaleDB Toolkit GitHub repository",
            "ja": "TimescaleDB Toolkit 公式 GitHub リポジトリ",
        },
        "reason": {
            "en": "The Toolkit uses the Timescale License, which distinguishes unmodified standalone distribution and derivative works. The planned Windows build and packaging have not been cleared.",
            "ja": "ToolkitのTimescale Licenseは未改変の単体配布と派生物を区別します。想定する独自Windowsビルド・変更・梱包に適用できる条件は確認できていません。",
        },
        "lastReviewedOn": LAST_REVIEWED_ON,
    },
    {
        "id": "plpgsql_sec",
        "displayName": {"en": "plpgsql_sec", "ja": "plpgsql_sec"},
        "officialUrl": "https://www.cybertec-postgresql.com/en/products/plpgsql_sec-encrypt-source-code/",
        "officialLabel": {
            "en": "CYBERTEC plpgsql_sec product page",
            "ja": "CYBERTEC plpgsql_sec 公式ページ",
        },
        "reason": {
            "en": "The four CYBERTEC Windows ZIPs for PG15–18 were retrieved. Terms covering those binaries and compatibility with Community PostgreSQL have not been established.",
            "ja": "CYBERTECのPG15–18向け公式Windows ZIPは実取得済みですが、対象バイトの適用条件とCommunity PostgreSQL互換性を確認できていません。",
        },
        "lastReviewedOn": LAST_REVIEWED_ON,
    },
    {
        "id": "pg_statsinfo",
        "displayName": {"en": "pg_statsinfo", "ja": "pg_statsinfo（NTT）"},
        "officialUrl": "https://github.com/ossc-db/pg_statsinfo",
        "officialLabel": {
            "en": "pg_statsinfo GitHub repository",
            "ja": "pg_statsinfo 公式 GitHub リポジトリ",
        },
        "reason": {
            "en": "Upstream 18.0 lists PG18 and RHEL/Rocky Linux. Its agent and OS measurements are unverified on native Windows.",
            "ja": "上流18.0の要件はPG18とRHEL/Rocky Linuxです。Windows向け常駐プロセスとOS統計取得は未検証です。",
        },
        "lastReviewedOn": LAST_REVIEWED_ON,
    },
    {
        "id": "documentdb",
        "displayName": {"en": "DocumentDB", "ja": "DocumentDB"},
        "officialUrl": "https://github.com/documentdb/documentdb",
        "officialLabel": {
            "en": "DocumentDB GitHub repository",
            "ja": "DocumentDB 公式 GitHub リポジトリ",
        },
        "reason": {
            "en": "Vendor packages target Linux PG17/18; Docker is the Windows evaluation route. A native Community PostgreSQL ABI and dependency set have not been demonstrated.",
            "ja": "ベンダー現行パッケージはLinux PG17/18向けで、Windowsでの評価手段はDockerです。標準Windows PostgreSQLに追加する独立DLLの依存とABIは未実証です。",
        },
        "lastReviewedOn": LAST_REVIEWED_ON,
    },
    {
        "id": "citus",
        "displayName": {"en": "Citus", "ja": "Citus（Microsoft）"},
        "officialUrl": "https://github.com/citusdata/citus",
        "officialLabel": {
            "en": "Citus GitHub repository",
            "ja": "Citus 公式 GitHub リポジトリ",
        },
        "reason": {
            "en": "The current Citus distribution instructions use PG19 Linux packages or Docker. Native Windows coordinator/worker support has not been demonstrated.",
            "ja": "公式のCitus 15配布手順はPG19のLinuxパッケージまたはDockerであり、標準Windowsの分散構成は実証できていません。",
        },
        "lastReviewedOn": LAST_REVIEWED_ON,
    },
    {
        "id": "pg_similarity",
        "displayName": {"en": "pg_similarity", "ja": "pg_similarity"},
        "officialUrl": "https://github.com/eulerto/pg_similarity",
        "officialLabel": {
            "en": "pg_similarity GitHub repository",
            "ja": "pg_similarity 公式 GitHub リポジトリ",
        },
        "reason": {
            "en": "Release 1.0 does not compile with PG19 headers. An untagged upstream revision builds but fails one of the five upstream regressions.",
            "ja": "公開タグ1.0はPG19ヘッダーでコンパイルできず、未タグの上流HEADでも公式回帰5件中1件が失敗しました。",
        },
        "lastReviewedOn": LAST_REVIEWED_ON,
    },
    {
        "id": "pg_mooncake",
        "displayName": {"en": "pg_mooncake", "ja": "pg_mooncake"},
        "officialUrl": "https://github.com/Mooncake-Labs/pg_mooncake",
        "officialLabel": {
            "en": "pg_mooncake GitHub repository",
            "ja": "pg_mooncake 公式 GitHub リポジトリ",
        },
        "reason": {
            "en": "The reference for v0.3 uses a Linux PG18 container. Native standard Windows binaries and ABI for Moonlink, pg_duckdb and the DuckDB-side extension are not verified.",
            "ja": "公式v0.3はPG18のLinuxコンテナ経路です。Moonlink、pg_duckdbおよびDuckDB用拡張が標準Windows上で連携する原本・ABIを確認できません。",
        },
        "lastReviewedOn": LAST_REVIEWED_ON,
    },
    {
        "id": "pgsodium",
        "displayName": {"en": "pgsodium", "ja": "pgsodium"},
        "officialUrl": "https://github.com/michelp/pgsodium/blob/v3.1.11/LICENSE",
        "officialLabel": {
            "en": "pgsodium GitHub (v3.1.11 LICENSE)",
            "ja": "pgsodium 公式 GitHub（v3.1.11 LICENSE）",
        },
        "reason": {
            "en": "The v3.1.11 ZIP contains source. A standard Windows module and libsodium ABI are not verified. Supabase flags it for deprecation on its platform.",
            "ja": "v3.1.11のZIPはソースで、標準Windows上のlibsodiumとの動作経路は未確認です。Supabaseは同社環境で非推奨化予定と案内しています。",
        },
        "lastReviewedOn": LAST_REVIEWED_ON,
    },
    {
        "id": "vectors",
        "displayName": {"en": "pgvecto.rs (vectors)", "ja": "pgvecto.rs（vectors）"},
        "officialUrl": "https://github.com/tensorchord/pgvecto.rs",
        "officialLabel": {
            "en": "pgvecto.rs GitHub repository",
            "ja": "pgvecto.rs 公式 GitHub リポジトリ",
        },
        "reason": {
            "en": "Version 0.4.0 explicitly rejects compilation outside Linux, macOS, and FreeBSD and uses Unix sockets for process communication. It does not support native Windows. Upstream points to VectorChord as its successor.",
            "ja": "v0.4.0はLinux・macOS・FreeBSD以外でコンパイルを明示的に拒否し、プロセス間通信もUnixソケットに依存するため、ネイティブWindows非対応です。上流は後継のVectorChordを案内しています。",
        },
        "lastReviewedOn": LAST_REVIEWED_ON,
    },
    {
        "id": "pg_net",
        "displayName": {"en": "pg_net", "ja": "pg_net"},
        "officialUrl": "https://github.com/supabase/pg_net",
        "officialLabel": {
            "en": "pg_net GitHub repository",
            "ja": "pg_net 公式 GitHub リポジトリ",
        },
        "reason": {
            "en": "Version 0.20.5 implements event loops for Linux, macOS, and some BSD systems only. Native Windows compilation stops.",
            "ja": "v0.20.5はLinux、macOS、一部BSD向けのイベント処理のみを実装し、ネイティブWindowsではコンパイルが停止します。",
        },
        "lastReviewedOn": LAST_REVIEWED_ON,
    },
]


def _safe_https_url(url: object) -> bool:
    if not isinstance(url, str) or not url.strip():
        return False
    parsed = urlparse(url)
    return parsed.scheme == "https" and bool(parsed.netloc)


def _format_live_item(item: dict) -> dict:
    """Convert canonical 21-item entry into live pgextwin/catalog schemaVersion=1 item.

    Live scripts/build_pages.py and scripts/sync_not_included_readme.py render
    displayName, officialUrl, officialLabel, and reason (without a separate
    lastReviewedOn column), so the verified review date is appended to reason
    while keeping lastReviewedOn as structured metadata.
    """
    rev = item["lastReviewedOn"]
    return {
        "id": item["id"],
        "displayName": dict(item["displayName"]),
        "officialUrl": item["officialUrl"],
        "officialLabel": dict(item["officialLabel"]),
        "reason": {
            "en": f"{item['reason']['en']} (Last checked: {rev})",
            "ja": f"{item['reason']['ja']}（最終確認日: {rev}）",
        },
        "lastReviewedOn": rev,
    }


def validate_items(items: list[dict]) -> list[str]:
    errors: list[str] = []
    if len(items) != 21:
        errors.append(f"Expected 21 items, got {len(items)}")
    seen: set[str] = set()
    live_set = set(LIVE_EXISTING_CLI_UNSUPPORTED_IDS)
    for item in items:
        iid = item.get("id", "")
        if not isinstance(iid, str) or not iid.strip():
            errors.append("Empty item id")
            continue
        if iid in seen:
            errors.append(f"Duplicate item id: {iid}")
        if iid in live_set:
            errors.append(f"Item id overlaps existing live 8: {iid}")
        seen.add(iid)
        if not _safe_https_url(item.get("officialUrl")):
            errors.append(f"Non-HTTPS officialUrl on {iid}: {item.get('officialUrl')!r}")
        if item.get("lastReviewedOn") != LAST_REVIEWED_ON:
            errors.append(f"Unexpected lastReviewedOn on {iid}: {item.get('lastReviewedOn')!r}")
        for field in ("displayName", "officialLabel", "reason"):
            val = item.get(field)
            if not isinstance(val, dict):
                errors.append(f"Missing bilingual dict {field} on {iid}")
                continue
            for lang in ("en", "ja"):
                text = val.get(lang)
                if not isinstance(text, str) or not text.strip():
                    errors.append(f"Empty {field}.{lang} on {iid}")
                elif any(tok in text for tok in ("TODO", "TBD", "FIXME", "{{", "}}")):
                    errors.append(f"Placeholder token in {field}.{lang} on {iid}")
    return errors


def build_bundle() -> dict:
    return {
        "bundleVersion": 1,
        "scope": "not_included_21_cutover_direct_apply",
        "sourceAnchors": SOURCE_ANCHORS,
        "metrics": {
            "liveDisplayedBefore": 8,
            "liveDisplayedDenominator": 29,
            "livePageCutoverBefore": 0,
            "livePageCutoverDenominator": 21,
            "cutoverDirectApplyReadyItems": len(ITEMS_21),
            "cutoverDirectApplyReadyDisplays": len(ITEMS_21) * 2,
            "liveCliUnsupportedAfterCutover": len(LIVE_EXISTING_CLI_UNSUPPORTED_IDS) + len(ITEMS_21),
        },
        "schemaAndCutoverFindings": [
            {
                "id": "missing_official_label_in_candidate",
                "severity": "fixed_in_bundle",
                "detail": (
                    "pgextwin/catalog-clean-candidate:site/data/not-included.json uses a flat items[] "
                    "array without officialLabel.{en,ja}, whereas live pgextwin/catalog "
                    "(schemaVersion=1, scripts/build_pages.py:validate_not_included_config) requires "
                    "officialLabel.{en,ja} on every item. Populated for all 21/21 items (42 labels)."
                ),
            },
            {
                "id": "last_reviewed_date_visibility_in_live_templates",
                "severity": "fixed_in_bundle",
                "detail": (
                    "Live scripts/build_pages.py and scripts/sync_not_included_readme.py render "
                    "reason.{en,ja} without a separate lastReviewedOn column. liveSchemaItems "
                    "preserve lastReviewedOn='2026-12-21' and append '(Last checked: 2026-12-21)' / "
                    "'（最終確認日: 2026-12-21）' to reason.{en,ja}."
                ),
            },
            {
                "id": "sslutils_live_index_overlap_sequencing",
                "severity": "cutover_sequencing_constraint",
                "detail": (
                    "sslutils is currently present in live pgextwin/catalog:index.json. "
                    "Applying catalog-live-not-included.patch must occur atomically with the "
                    "Phase B cutover that removes sslutils from index.json so "
                    "scripts/sync_not_included_readme.py:validate_against_catalog passes "
                    "(the other 20 items have 0 overlap with current live index.json)."
                ),
            },
            {
                "id": "candidate_preview_en_ja_nav_links",
                "severity": "integrated_from_pr_1621",
                "detail": (
                    "pgextwin/catalog-clean-candidate:site/{en,ja}/index.html lacked EN<->JA nav links "
                    "(../ja/index.html and ../en/index.html); already patched in PR #1621 "
                    "(ee8d9a3af00ba1ef30e28575ea68e86b551d1f5d)."
                ),
            },
        ],
        "targetPlacements": [
            {
                "repo": "pgextwin/catalog",
                "path": "site/data/not-included.json",
                "role": "single_source_of_truth",
                "schemaVersion": 1,
                "targetTier": "cli-unsupported",
                "action": "append_21_items_via_patch_or_apply_live_json",
                "itemCountBefore": 8,
                "itemCountAfter": 29,
                "patchFile": "catalog-live-not-included.patch",
            },
            {
                "repo": "pgextwin/catalog",
                "path": "site/en/index.html",
                "role": "auto_rendered_en_page",
                "generator": "python3 scripts/build_pages.py",
                "displaysAdded": 21,
            },
            {
                "repo": "pgextwin/catalog",
                "path": "site/ja/index.html",
                "role": "auto_rendered_ja_page",
                "generator": "python3 scripts/build_pages.py",
                "displaysAdded": 21,
            },
            {
                "repo": "pgextwin/catalog",
                "path": "README.md",
                "role": "auto_synced_en_readme",
                "generator": "python3 scripts/sync_not_included_readme.py --write",
                "displaysAdded": 21,
            },
            {
                "repo": "pgextwin/catalog",
                "path": "README_ja.md",
                "role": "auto_synced_ja_readme",
                "generator": "python3 scripts/sync_not_included_readme.py --write",
                "displaysAdded": 21,
            },
            {
                "repo": "pgextwin/catalog",
                "path": "tests/test_not_included.py",
                "role": "regression_count_assertion",
                "note": "Update notIncludedCliUnsupported expectation from 8 to 29 at cutover.",
            },
            {
                "repo": "pgextwin/catalog-clean-candidate",
                "path": "site/en/index.html",
                "role": "candidate_preview_en_page",
                "note": "21 items present; EN->JA nav link fix in PR #1621 candidate.patch.",
            },
            {
                "repo": "pgextwin/catalog-clean-candidate",
                "path": "site/ja/index.html",
                "role": "candidate_preview_ja_page",
                "note": "21 items present; JA->EN nav link fix in PR #1621 candidate.patch.",
            },
        ],
        "items": ITEMS_21,
        "liveSchemaItems": [_format_live_item(x) for x in ITEMS_21],
    }


def apply_to_live_not_included(live_cfg: dict) -> dict:
    if live_cfg.get("schemaVersion") != 1 or not isinstance(live_cfg.get("tiers"), list):
        raise ValueError("Target JSON is not pgextwin/catalog schemaVersion=1 not-included.json")
    updated = copy.deepcopy(live_cfg)
    tier = next((t for t in updated["tiers"] if t.get("id") == "cli-unsupported"), None)
    if tier is None:
        raise ValueError("Missing cli-unsupported tier")
    existing_ids = {item["id"] for t in updated["tiers"] for item in t.get("items", [])}
    for entry in [_format_live_item(x) for x in ITEMS_21]:
        if entry["id"] in existing_ids:
            raise ValueError(f"Duplicate item id already present: {entry['id']}")
        tier["items"].append(entry)
        existing_ids.add(entry["id"])
    return updated


def build_live_patch(live_json_text: str) -> str:
    live_cfg = json.loads(live_json_text)
    updated_cfg = apply_to_live_not_included(live_cfg)
    updated_text = json.dumps(updated_cfg, ensure_ascii=False, indent=2) + "\n"
    diff_lines = list(
        difflib.unified_diff(
            live_json_text.splitlines(keepends=True),
            updated_text.splitlines(keepends=True),
            fromfile="a/site/data/not-included.json",
            tofile="b/site/data/not-included.json",
            n=3,
        )
    )
    return "".join(diff_lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Write not-included-21-direct-apply.json (and patch if --live-json is given)")
    parser.add_argument("--live-json", type=Path, help="Path to live pgextwin/catalog site/data/not-included.json for patch generation")
    parser.add_argument("--check", action="store_true", help="Validate bundle and committed files")
    parser.add_argument("--apply-live-json", type=Path, help="Apply 21 items in place to a live schemaVersion=1 not-included.json")
    args = parser.parse_args(argv)

    errors = validate_items(ITEMS_21)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    bundle = build_bundle()
    rendered_json = json.dumps(bundle, ensure_ascii=False, indent=2) + "\n"

    if args.write:
        JSON_PATH.write_text(rendered_json, encoding="utf-8")
        if args.live_json:
            patch_text = build_live_patch(args.live_json.read_text(encoding="utf-8"))
            PATCH_PATH.write_text(patch_text, encoding="utf-8")
        print(f"Wrote {JSON_PATH.name} (21 items / 42 EN+JA displays)")
        if args.live_json:
            print(f"Wrote {PATCH_PATH.name}")
        return 0

    if args.apply_live_json:
        src = json.loads(args.apply_live_json.read_text(encoding="utf-8"))
        out = apply_to_live_not_included(src)
        args.apply_live_json.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Applied 21 items to {args.apply_live_json}")
        return 0

    if args.check:
        if not JSON_PATH.exists():
            print(f"ERROR: Missing {JSON_PATH}", file=sys.stderr)
            return 1
        if JSON_PATH.read_text(encoding="utf-8") != rendered_json:
            print(f"ERROR: {JSON_PATH.name} is out of sync with generator", file=sys.stderr)
            return 1
        if not PATCH_PATH.exists():
            print(f"ERROR: Missing {PATCH_PATH}", file=sys.stderr)
            return 1
        patch_text = PATCH_PATH.read_text(encoding="utf-8")
        for item in ITEMS_21:
            if f'"id": "{item["id"]}"' not in patch_text:
                print(f"ERROR: Missing {item['id']} in {PATCH_PATH.name}", file=sys.stderr)
                return 1
        print("OK: 21 items / 42 EN+JA displays and patch verified.")
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
