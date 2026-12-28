# 第6手 `pgextwin/catalog` Website 適用パッチ直接入力パック（Draft）

- **進捗**: 第6手 適用パッチ直接入力 `0/2件 → 2/2件`（実公開・実反映は `対応中一覧 0/1件`・`非収録ページ4分類 0/1件` のまま）
- **対象リポジトリ（適用先）**: `pgextwin/catalog`（検証済みベース `main`: `75b7d405f459c2a9afac62feb8b08974f950b27c`）
- **安全ガード**: `draftOnly: true` / `published: false` / `merged: false` / `formallyIncluded: false` / `signed: false` / `sendUpstream: false`
- **公開範囲**: 公開可能項目（`id`・表示名・分類・理由・最終確認日・公式リンク）のみ。私的マスタ・未マスクID・実在しないURLは一切含まない。

## 1. 正本リファレンス（重複文案を量産しない前提）

| 役割 | 正本PR | ブランチ / HEAD | 用途 |
| --- | --- | --- | --- |
| 文面正本（EN/JA） | `pgextwin/pgextwin-build-staging#1850` | `rehearsal/step6-in-progress-and-not-included-copy-bundle-v1` / `6d0b175da9c9e1386978e73d120f5567f1c1ba3d` | 非収録30件4分類・対応中10件の公開文面正本（本パックでは30件の重複再掲を行わない） |
| 差分正本（Unified Diff） | `pgextwin/catalog#33` | `feat/in-progress-list-page-candidate-v1` / `5343284d8fe2379ce7a172a24da6fd3e92e2069f` | `catalog` Website へそのまま適用できる10ファイル差分（`+679 / -120`） |
| 先行推奨PR | `pgextwin/catalog#32` | `feat/catalog-summaries-categories-119-v1` / `cbfd729ddde26f28519a395092b076c4dea29903` | 推奨マージ順 `#32 → #33`（両順とも競合0確認済み） |

## 2. 適用パッチ直接入力 2件の構成

1. **`STEP6-PATCH-01`（対応中一覧 10件の公開・Website反映 適用パッチ直接入力）**
   - 対象件数: 10件（`pgagent`, `pg_uuidv7`, `hll`, `pg_jsonschema`, `sqlite_fdw`, `icu_ext`, `pg_hashids`, `pg_statsinfo`, `pg_similarity`, `pgsodium`）
   - 言語: EN / JA
   - 適用先パス（5ファイル）:
     - `site/data/in-progress-candidate.json` (`+66 / -0`)
     - `docs/website/in-progress-candidate/en/in-progress.html` (`+43 / -0`)
     - `docs/website/in-progress-candidate/ja/in-progress.html` (`+43 / -0`)
     - `tools/site/render_in_progress_candidate.py` (`+128 / -0`)
     - `tools/site/test_in_progress_candidate.py` (`+69 / -0`)
   - 補足: 現パッチは候補配置 `docs/website/in-progress-candidate/{en,ja}/in-progress.html`（相対パス `../../../../site/...`）を生成する。本番URL `site/{en,ja}/in-progress.html` への昇格とナビゲーション導線追加はオーナー承認後の本番公開ステップで実施する。

2. **`STEP6-PATCH-02`（非収録ページ4分類 30件反映 適用パッチ直接入力）**
   - 対象件数: 30件（`in-progress` 10 / `planned` 7 / `ineligible-by-terms` 5 / `out-of-scope` 8）
   - 言語: EN / JA
   - 適用先パス（5ファイル）:
     - `site/data/not-included.json` (`+106 / -30`)
     - `site/en/not-included.html` (`+44 / -43`)
     - `site/ja/not-included.html` (`+44 / -43`)
     - `tools/site/build_site.py` (`+21 / -4`)
     - `tools/site/test_not_included_classification.py` (`+115 / -0`)

## 3. 同梱パッチファイルと事前ドライラン検証結果

- **パッチファイル**: `docs/step6-catalog-apply-patch-direct-input-v1/catalog-pr33-step6.patch`
- **SHA-256**: `593b77a2ee2baf2d79144206224bc64ac955638c74816de4ca031844cade5bd1`
- **サイズ**: 1,137行 / 106,748 bytes（10ファイル、`+679 / -120`）
- **事前ドライラン結果（`pgextwin/catalog` `main@75b7d405f459c2a9afac62feb8b08974f950b27c`）**:
  - `git apply --check`: **PASS**（exit 0）
  - `python3 tools/site/build_site.py --check`: **PASS**（`site=check PASS files=53`）
  - `python3 -m unittest discover -s tools/site -p 'test_*.py' -v`: **PASS**（7/7 tests OK）

## 4. `pgextwin/catalog` への直接適用手順

オーナー承認後、`pgextwin/catalog` のローカル作業ツリー（`main` 最新または `PR #32` マージ後）で以下を実行する。

```bash
# 1. パッチ整合性確認（SHA-256）
sha256sum catalog-pr33-step6.patch
# 期待値: 593b77a2ee2baf2d79144206224bc64ac955638c74816de4ca031844cade5bd1

# 2. 事前適用チェック（ドライラン）
git apply --check catalog-pr33-step6.patch

# 3. パッチ適用
git apply catalog-pr33-step6.patch

# 4. サイト生成物・候補ページ整合性チェック
python3 tools/site/build_site.py --check
python3 tools/site/render_in_progress_candidate.py --check

# 5. 自動テスト実行
python3 -m unittest discover -s tools/site -p 'test_*.py' -v
```

## 5. EN / JA 対応マトリクス（30件 = 10 / 7 / 5 / 8）

| 分類キー | JA 見出し | EN 見出し | 件数 | 対象 ID |
| --- | --- | --- | --- | --- |
| `in-progress` | 対応中 | In progress | 10 | `pgagent`, `pg_uuidv7`, `hll`, `pg_jsonschema`, `sqlite_fdw`, `icu_ext`, `pg_hashids`, `pg_statsinfo`, `pg_similarity`, `pgsodium` |
| `planned` | 対応予定（返事・リリース待ち） | Planned (awaiting upstream response or release) | 7 | `pgroonga`, `pg_lockout`, `pg_prohibit_commands`, `semver`, `sslutils`, `file_textarray_fdw`, `pldotnet` |
| `ineligible-by-terms` | 条件により収録不可 | Not eligible under current terms | 5 | `edb_language_pack`, `asp_bluefin`, `timescaledb_toolkit`, `plpgsql_sec`, `citus` |
| `out-of-scope` | 対象外 | Out of scope | 8 | `postgresql_minor_updates`, `edb_commercial_tools`, `periods`, `documentdb`, `pg_mooncake`, `vectors`, `pg_net`, `zombodb` |

- `site/en/not-included.html` と `site/ja/not-included.html` は上記4分類を同一順序で出力し、見出し・説明文・各項目理由を EN/JA 対で保持する（文面正本: `staging PR #1850`）。
- `docs/website/in-progress-candidate/en/in-progress.html` と `docs/website/in-progress-candidate/ja/in-progress.html` は `site/data/not-included.json` の `in-progress` 10件から機械的に描画され、言語切替リンク（`../ja/in-progress.html` ↔ `../en/in-progress.html`）を持つ。

## 6. リンク切れ確認方法（公開前必須チェック）

### 6.1 内部リンク（相対 `href`）存在確認

パッチ適用後の `pgextwin/catalog` ルートで実行する（`not-included.html` EN/JA 各8件、`in-progress.html` 候補 EN/JA 各7件の相対リンクが実ファイル／ディレクトリに解決することを確認）。

```bash
python3 - << 'EOF'
import re
from pathlib import Path

root = Path(".")
targets = [
    "site/en/not-included.html",
    "site/ja/not-included.html",
    "docs/website/in-progress-candidate/en/in-progress.html",
    "docs/website/in-progress-candidate/ja/in-progress.html",
]
broken = []
for rel in targets:
    page = root / rel
    html = page.read_text(encoding="utf-8")
    for href in re.findall(r'href="([^"]+)"', html):
        if href.startswith(("http://", "https://", "#", "mailto:")):
            continue
        clean = href.split("#", 1)[0].split("?", 1)[0]
        resolved = (page.parent / clean).resolve()
        if not resolved.exists():
            broken.append((rel, href, str(resolved)))
if broken:
    for item in broken:
        print("BROKEN_INTERNAL:", item)
    raise SystemExit(1)
print("INTERNAL_LINKS_OK")
EOF
```

### 6.2 外部公式リンク（`officialUrl` 30件 / 29固有URL）到達確認

公開直前にインターネット接続環境で実行し、HTTP 4xx/5xx や意図しないリダイレクトがないことを確認する。

```bash
python3 - << 'EOF'
import json, urllib.request, urllib.error
from pathlib import Path

data = json.loads(Path("site/data/not-included.json").read_text(encoding="utf-8"))
urls = sorted({item["officialUrl"] for item in data["items"] if item.get("officialUrl")})
failed = []
for url in urls:
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "pgextwin-link-check/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            print(f"{resp.status} {url}")
    except urllib.error.HTTPError as e:
        if e.code in (403, 405):
            try:
                req_get = urllib.request.Request(url, method="GET", headers={"User-Agent": "pgextwin-link-check/1.0"})
                with urllib.request.urlopen(req_get, timeout=15) as resp:
                    print(f"{resp.status} (GET) {url}")
                    continue
            except Exception as e2:
                failed.append((url, str(e2)))
        else:
            failed.append((url, f"HTTP {e.code}"))
    except Exception as e:
        failed.append((url, str(e)))
if failed:
    for u, err in failed:
        print("BROKEN_EXTERNAL:", u, err)
    raise SystemExit(1)
print(f"EXTERNAL_LINKS_OK ({len(urls)} unique URLs)")
EOF
```

## 7. 未検証事項

1. **`pgagent` の分類再確認**: 2026-12-29 00:11 JST に正式収録見送りが確定しているため、実反映前に `pgagent` を `in-progress`（対応中）から他分類へ移すべきかオーナー判断が必要。
2. **対応中一覧の本番URL昇格とナビゲーション配線**: 現パッチは候補パス `docs/website/in-progress-candidate/{en,ja}/in-progress.html` への出力であり、本番公開時の `site/{en,ja}/in-progress.html` 昇格・相対パス調整（`../../../../site/` → `../`）・`tools/site/build_site.py` 組み込み・ヘッダ/フッタ導線追加は未実施。
3. **外部公式リンク（29固有URL / 30件）の公開直前HTTP到達確認**: 本ドラフトPR作成時点で実HTTPアクセスによるリンク切れ確認は未実施（公開直前に第6.2節コマンドを実行要）。
4. **`lastReviewedOn` 日付の最新化判断**: `site/data/not-included.json` 内は `2026-12-21` と `2026-12-28` が混在しており、公開日に合わせた更新要否はオーナー判断待ち。
5. **`catalog PR #32` / `PR #33` マージ時の正式収録側件数との同期**: 推奨順 `#32 → #33` でマージする時点の正式収録件数・カタログ全体表記との整合確認はマージ実施時に必要。
6. **実公開・実マージ・正式収録・上流送信**: 本パックは `pgextwin/pgextwin-build-staging` のドラフトPRのみであり、実適用・公開・マージ・署名・上流送信は一切未実施。
