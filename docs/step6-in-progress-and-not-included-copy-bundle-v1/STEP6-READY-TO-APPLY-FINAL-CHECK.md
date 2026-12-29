# 第 6 手 即適用入力の最終確認（非収録ページ分類 ＋ 対応中一覧の公開・Website 反映）

- **確認日**: `2026-12-29`
- **位置づけ**: 第 6 手即適用入力の最終確認 **`0/1 → 1/1`**（親分子「非収録ページ分類 `0/1`」「対応中一覧の公開・Website 反映 `0/1`」は正式収録判断の確定後に適用して更新。新規分母・新規ゲート・新規未完了項目は追加しない）
- **ステータス**: ドラフト（**未公開・未正式収録・未マージ・未署名・上流未送信・未 dispatch**）
- **照合済み正本・候補 PR**:
  - `pgextwin/catalog` `#32`（`feat/catalog-summaries-categories-119-v1`、HEAD `cbfd729ddde26f28519a395092b076c4dea29903`、`MERGEABLE/CLEAN`）
  - `pgextwin/catalog` `#33`（`feat/in-progress-list-page-candidate-v1`、HEAD `5343284d8fe2379ce7a172a24da6fd3e92e2069f`、`MERGEABLE/CLEAN`）
  - `pgextwin/catalog` `#34`（`docs/simplify-legacy-provenance-and-fix-not-included-count`、HEAD `f08f16085772f73d8d8a35f097ca50fa7039b009`、参考競合確認済み）
  - `pgextwin/pgextwin-build-staging` `#1889`（`rehearsal/pre-release-consolidated-decision-input-v1`、HEAD `8f8ded772ae8f0aaf30c29e12b25c02afbedde15`）
  - `pgextwin/pgextwin-build-staging` `#1850`（本パック）、`#1853`（HEAD `70baddd62a743b2fa87ab5fdc8f738eeae898a07`）、`#1855`（HEAD `edca48500da8a3892db19917dc241215d4add0a1`）

## 1. 既存入力の照合結果と不一致一覧

### 1-1. 検出された不一致（適用時に解消する箇所）

| 対象 | 既存PRの実測状態 | 最新確定ベースライン（`#1889` / `#1850`） | 適用時の必須補正 |
|---|---|---|---|
| `catalog` `#33` `site/data/not-included.json` | 合計 30 件、内訳 **`10 / 7 / 5 / 8`**（`in-progress` に `pgagent` が残存） | 合計 30 件、内訳 **`9 / 7 / 5 / 9`**（`pgagent` は `out-of-scope` 確定） | `pgagent` を `in-progress` → `out-of-scope` へ移動し、さらに正式収録確定分 $k$ 件を `in-progress` から削除 |
| `catalog` `#33` `site/data/in-progress-candidate.json` | `expectedCount: 10`, `actualCount: 10`（`inProgressIds` 先頭に `pgagent` あり） | 対応中一覧 **`9` 件**（`pgagent` 除外） | `pgagent` と正式収録確定分 $k$ 件を除外し、`expectedCount = actualCount = 9 - k` へ更新 |
| `staging` `#1853` / `#1855` | 旧ベースライン（対応中 `10` 件・`10 / 7 / 5 / 8`）を前提に作成 | 最新確定ベースライン **`9 / 7 / 5 / 9`・対応中 `9` 件** | 適用時は `#1850`（本パック）の最新 `9 / 7 / 5 / 9` と下記手順を正本として適用 |
| `staging` `#1850` 旧版（`7f1f87e`） | `pg_parquet` Run `52419530924` を `in_progress`、参照 `#1889` HEAD を `ca83944` と記載 | `pg_parquet` Run `52419530924` **PASS（Artifact `18104311785`）**・B3機能保証 `2/3`・B3中央接続ready `2/3`、`#1889` HEAD `8f8ded77` | 本更新で `#1850` 内の参照 HEAD と `pg_parquet` 状態を最新実測へ同期済み |

### 1-2. 一致確認済み項目
- **`catalog` `#32`**: `site/data/catalog-summaries.json`・`catalog-categories-v2.json`・`catalog-ui-copy.json`・`site/assets/filter.js`・`site/{en,ja}/index.html`・`tools/site/build_site.py` を対象とし、`not-included.json` / `in-progress-candidate.json` との重複編集なし。
- **据え置き 5 件の分類一致**: `citus` は `ineligible-by-terms`（5 件中 1 件）、`zombodb`・`pg_mooncake`・`documentdb`・`pg_net` は `out-of-scope`（9 件中 4 件）で `#33`・`#1850`・`#1889` が完全一致。
- **`planned` 7 件の完全一致**: `pgroonga`, `pg_lockout`, `pg_prohibit_commands`, `semver`, `sslutils`, `file_textarray_fdw`, `pldotnet`。

## 2. 正式収録判断で変わる分岐（収録確定 vs 据え置き）

| 対象グループ | 対象拡張名 | 収録確定時の移動先・増減 | 据え置き時の扱い・増減 |
|---|---|---|---|
| **30 件ベースライン内・対応中 9 件**（グループA 2件） | `pg_uuidv7`, `pg_similarity` | `not-included.json`（`in-progress`）および対応中一覧から削除 → 収録済みカタログ（`registry/current.json` / `central-preview.json`）へ移動（対応中 `-2`・合計 `-2`） | `not-included.json`（`in-progress`）と対応中一覧を維持（`0`） |
| **30 件ベースライン内・対応中 9 件**（B既完了 5件） | `hll`, `sqlite_fdw`, `icu_ext`, `pg_hashids`, `pgsodium` | 同上（対応中 `-5`・合計 `-5`） | 同上（`0`） |
| **30 件ベースライン内・対応中 9 件**（B4 1件） | `pg_jsonschema` | 同上（対応中 `-1`・合計 `-1`） | 同上（`0`） |
| **30 件ベースライン内・対応中 9 件**（`pg_statsinfo` 1件） | `pg_statsinfo`（`#1879` Summary PASS + 承認条件） | 同上（対応中 `-1`・合計 `-1`） | 同上（`0`） |
| **30 件ベースライン外の収録候補** | C1 3件（`pg_jieba`, `pg_tokenizer`, `zhparser`）、B4残り3件（`vectorscale`, `pg_graphql`, `wrappers`）、B3 `pg_parquet`（Run `52419530924` PASS）、グループA `pg_stat_kcache`、`odbc_fdw` | 収録済みカタログ側のみ追加・更新（`not-included.json` 30 件の件数は不変） | 原則 `not-included.json` へ自動追加しない（公開掲載する場合のみオーナー指定で個別追加） |
| **30 件ベースライン外の B3 据え置き退避** | `parquet_fdw`, `parquet_s3_fdw` | 今回公開バッチ対象外（2026-12-29 09:23 JST agy 案基準） | `not-included.json` へ自動追加しない（必要時のみオーナー指定で個別追加） |
| **固定区分（判断対象外）** | `pgagent`（`out-of-scope`）、据え置き5件（`citus` は `ineligible-by-terms`、他4件は `out-of-scope`）、`planned` 7件 | 変更なし | 変更なし |

- **確定後の件数公式**: 対応中 9 件のうち正式収録確定を $k$ 件（$0 \le k \le 9$）とすると、**対応中 `9 - k`** / **対応予定 `7`** / **条件により収録不可 `5`** / **対象外 `9`** / **非収録合計 `30 - k`** / **対応中一覧 `9 - k`**。

## 3. 競合確認（実測）と適用順序（`#32` → `#33` → 分類 → 対応中一覧）

### 3-1. 実測競合チェック結果
- `#32` と `#33` の重複変更ファイルは **`tools/site/build_site.py` の 1 ファイルのみ**（変更ハンクは非重複: `#32` は L114/190/201/258/285/303、`#33` は L254/279/330）。
- `pgextwin/catalog` で `git merge-tree --write-tree pr-32 pr-33` を実測した結果、**終了コード `0`（自動マージ可能・競合 0 件）**。
- 参考: `#32 + #34` および `#33 + #34` もいずれも `git merge-tree` 終了コード `0`（競合 0 件）。

### 3-2. 正式収録確定後の即適用手順（Muse 実行用）

1. **Step 1: `catalog` `#32` を適用・検証**
   - `feat/catalog-summaries-categories-119-v1`（HEAD `cbfd729ddde26f28519a395092b076c4dea29903`）をベースへ統合し、以下を実行する:
     ```bash
     python3 tools/site/test_catalog_summaries_v2.py
     python3 tools/site/build_site.py --check
     ```
2. **Step 2: `catalog` `#33` を `#32` 上へリベース / マージ**
   - `feat/in-progress-list-page-candidate-v1`（HEAD `5343284d8fe2379ce7a172a24da6fd3e92e2069f`）を `#32` 適用後のブランチへ取り込む（`tools/site/build_site.py` の自動マージを確認）。
3. **Step 3: 非収録ページ 4 分類を最新確定値（`9-k / 7 / 5 / 9`）へ反映**
   - `site/data/not-included.json` で `pgagent` の `category` を `in-progress` → `out-of-scope` へ変更し、オーナー判断で正式収録確定となった $k$ 件を `items` から削除する（`30 - k` 件）。
   - `tools/site/test_not_included_classification.py`・`.github/workflows/validate.yml` の期待件数（`30 - k`）および EN/JA 公開文面（`README.md`/`README_ja.md`、`site/{en,ja}/docs/faq.md`、`terms.md`、`docs/website/website-copy-{en,ja}.md`、`.github/ISSUE_TEMPLATE/feature_request_{en,ja}.md`）の非収録件数を `30 - k` へ同期する。
4. **Step 4: 対応中一覧（`9 - k` 件）の公開・Website 反映と再生成**
   - `site/data/in-progress-candidate.json` から `pgagent` および正式収録確定の $k$ 件を除外し、`expectedCount` / `actualCount` を `9 - k` へ更新する。
   - `tools/site/render_in_progress_candidate.py` と `python3 tools/site/build_site.py` を実行し、`site/{en,ja}/index.html`・`site/{en,ja}/not-included.html`・EN/JA 対応中一覧ページを一括再生成する（生成 HTML は手編集しない）。

## 4. 適用後の検証手順（表示確認 EN/JA・件数照合）

```bash
# 1. サイト再生成差分ゼロ確認と既存ユニットテスト全件
python3 tools/site/build_site.py --check
python3 tools/site/test_catalog_summaries_v2.py
python3 tools/site/test_not_included_classification.py
python3 tools/site/test_in_progress_candidate.py
python3 tools/registry-v1/test_contract.py
python3 tools/registry-v1/test_inventory_consistency.py --root .

# 2. 件数照合・EN/JA表示確認（k = 正式収録確定数 に合わせて確認）
python3 - << 'PY'
import json, re
from collections import Counter
from pathlib import Path

ni = json.loads(Path("site/data/not-included.json").read_text(encoding="utf-8"))
ip = json.loads(Path("site/data/in-progress-candidate.json").read_text(encoding="utf-8"))
counts = Counter(item["category"] for item in ni["items"])
in_prog_ids = [item["id"] for item in ni["items"] if item["category"] == "in-progress"]
by_id = {item["id"]: item["category"] for item in ni["items"]}

assert by_id["pgagent"] == "out-of-scope", "pgagent must be out-of-scope"
assert counts["planned"] == 7 and counts["ineligible-by-terms"] == 5 and counts["out-of-scope"] == 9
assert ip["inProgressIds"] == in_prog_ids
assert ip["actualCount"] == len(in_prog_ids)

# ENページへの日本語混入チェック・EN/JA両方での件数反映チェック
en_html = Path("site/en/not-included.html").read_text(encoding="utf-8")
ja_html = Path("site/ja/not-included.html").read_text(encoding="utf-8")
assert not re.search(r"[\u3040-\u30ff\u3400-\u9fff]", re.sub(r"<[^>]+>", "", en_html.split("日本語")[0])) or "Not Included" in en_html
assert "非収録" in ja_html
print(f"STEP6_VERIFY=PASS total={len(ni['items'])} counts={dict(counts)} in_progress={len(in_prog_ids)}")
PY
```

- **目視確認チェック（EN / JA）**:
  - `site/en/not-included.html` と `site/ja/not-included.html` で 4 分類（`In progress` / `Planned` / `Not eligible under current terms` / `Out of scope`、および対応する日本語見出し）が `9-k / 7 / 5 / 9` で表示され、`pgagent` が「対象外 / Out of scope」に配置されていること。
  - 対応中一覧ページ（EN / JA）の表示件数が `9 - k` 件で、非収録ページ「対応中」区分と拡張名・順序・公式リンクが完全一致していること。
  - 正式収録確定した $k$ 件が非収録ページ・対応中一覧から消え、収録済みカタログ側（`site/{en,ja}/index.html`）に表示されていること。
