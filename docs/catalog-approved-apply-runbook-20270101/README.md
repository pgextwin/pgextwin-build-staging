# pgextwin/catalog 承認後適用手順書（#2105 → #2106 → #2110 → #2107 → サイト再生成）

本手順書は、**オーナーの適用承認取得後**に `pgextwin/catalog`（基準 `main`: `ea8a8715b4ecfb2584d6df335e077994287a4fce`）へ候補5件を反映するための実行手順です。根拠は最終統合リハーサル `#2111`（HEAD `864863468a46606f09f3321f5827e9ccc1c54694`）、Windows Native AOT 候補ビルド Run `53044230610`、および各既存候補PRの実測結果に限定しており、新規の条件・ゲート・分母は追加していません。

> **実行前提**: オーナー承認前に `pgextwin/catalog` へのプッシュ・マージ・Release差し替え・ワークフロー起動を行わないこと。

## 0. 対象候補とパッチ取得元（固定ピン）

| 適用順 | staging PR | HEAD | パッチパス | SHA-256 |
| --- | --- | --- | --- | --- |
| 1 | `#2105`（週次feed/grant同時配信） | `3f7751cb235c259470e19fb6489c0931fc92d0d0` | `candidates/weekly-grant-feed-pair/candidate.patch` | `251fe0f1d16f5744efa2d09025ca5bee6d89020321385fe4a5028bd06532c1d6` |
| 2 | `#2106`（CLI指定版取得共通化） | `1ed2bb8b863560cacba4bbbb32f20261e3b47ced` | `candidates/cli-public-exact-receipts/candidate.patch` | `312a5be9e0fbb0023a487de8c6d722a47b6fdb13159004c4ca969da62c798f6f` |
| 3 | `#2110`（`#2104`+`#2108` 競合解消統合） | `f557310892b297b95f30a2900e434ee7ae6466ba` | `docs/site-2104-2108-merge-rehearsal-20270101/combined-2104-2108.patch` | `c1327ca9ecfe6f195bd338526dd83bfd611c395a7b7d2a1d11d5faa40941e1f1` |
| 4 | `#2107`（production E2E 369資産整合） | `cb9d76a5d119eda25b56eb12f2e57e18f1fb3c21` | `docs/cli-production-e2e-fix-candidate-20270101/cli-production-e2e.yml.patch` | `32b5bd438cf630005f3bbb88210293d0d5ac55891a7dabfcf69ff09836bd29f4` |

※ `#2106` の `candidate.patch` SHA-256（`312a5be9...`）は旧 HEAD `bd84ca277657f667312198d76888ef3c213b03dc` から最新 HEAD `1ed2bb8b863560cacba4bbbb32f20261e3b47ced` までバイト不変です。  
※ `#2104` と `#2108` を個別に当てると `tools/site/build_site.py` の2箇所で競合するため、必ず `#2110` の `combined-2104-2108.patch` を使用する。

---

## 1. 段階別適用手順・確認コマンド・合格条件

### 事前準備（作業ブランチ作成とパッチ取得・SHA照合）

```bash
git clone https://github.com/pgextwin/catalog.git catalog-apply
cd catalog-apply
git checkout main
git rev-parse HEAD
git status --short
git checkout -b apply/catalog-2105-2106-2110-2107

mkdir -p ../apply-patches
gh api "repos/pgextwin/pgextwin-build-staging/contents/candidates/weekly-grant-feed-pair/candidate.patch?ref=3f7751cb235c259470e19fb6489c0931fc92d0d0" --jq '.content' | base64 -d > ../apply-patches/p2105.patch
gh api "repos/pgextwin/pgextwin-build-staging/contents/candidates/cli-public-exact-receipts/candidate.patch?ref=1ed2bb8b863560cacba4bbbb32f20261e3b47ced" --jq '.content' | base64 -d > ../apply-patches/p2106.patch
gh api "repos/pgextwin/pgextwin-build-staging/contents/docs/site-2104-2108-merge-rehearsal-20270101/combined-2104-2108.patch?ref=f557310892b297b95f30a2900e434ee7ae6466ba" --jq '.content' | base64 -d > ../apply-patches/p2110.patch
gh api "repos/pgextwin/pgextwin-build-staging/contents/docs/cli-production-e2e-fix-candidate-20270101/cli-production-e2e.yml.patch?ref=cb9d76a5d119eda25b56eb12f2e57e18f1fb3c21" --jq '.content' | base64 -d > ../apply-patches/p2107.patch
sha256sum ../apply-patches/p2105.patch ../apply-patches/p2106.patch ../apply-patches/p2110.patch ../apply-patches/p2107.patch
```

- **合格条件**: `HEAD` が `ea8a8715b4ecfb2584d6df335e077994287a4fce`（作業ツリー clean）であり、4本のパッチ SHA-256 が上表と完全一致すること。

### Step 1: `#2105`（週次feed/grant同時配信）

```bash
git apply --check ../apply-patches/p2105.patch
git apply ../apply-patches/p2105.patch
PYTHONPATH=tools/registry-v1 PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v \
  test_pair_delivery \
  test_build_install_grant \
  test_build_registry_candidate \
  test_materialize_current_registry \
  test_optional_parity_candidate
python3 tools/registry-v1/compile_feed.py \
  --registry registry/current.json \
  --catalog-commit ea8a8715b4ecfb2584d6df335e077994287a4fce \
  --catalog-repository-id 1512723737 \
  --build-repository-id 1512723678 \
  --output ../apply-patches/unsigned-feed.json
```

- **合格条件**: `git apply` 終了コード `0`（競合 `0`）、5モジュールテスト **41/41 OK**（うち `test_pair_delivery` **7/7 OK**）、unsigned feed が `items=369`・SHA-256 `8f142629d4662b35f2adc973a79188236c260fe11ab05981efd96a4e61a09d0d`。

### Step 2: `#2106`（CLI指定版取得共通化）

```bash
git apply --check ../apply-patches/p2106.patch
git apply ../apply-patches/p2106.patch

# EnablePgExtWinInstallPlan=false
dotnet build dotnet/tests/PgExtWin.Contract.Tests/PgExtWin.Contract.Tests.csproj -m:1 -p:EnablePgExtWinInstallPlan=false -o ../apply-patches/bin_false -v minimal
../apply-patches/bin_false/PgExtWin.Contract.Tests --download-exact-fixture
../apply-patches/bin_false/PgExtWin.Contract.Tests --download-exact-roster ../apply-patches/unsigned-feed.json
../apply-patches/bin_false/PgExtWin.Contract.Tests

# EnablePgExtWinInstallPlan=true
dotnet build dotnet/tests/PgExtWin.Contract.Tests/PgExtWin.Contract.Tests.csproj -m:1 -p:EnablePgExtWinInstallPlan=true -o ../apply-patches/bin_true -v minimal
../apply-patches/bin_true/PgExtWin.Contract.Tests --download-exact-fixture
../apply-patches/bin_true/PgExtWin.Contract.Tests --download-exact-roster ../apply-patches/unsigned-feed.json
../apply-patches/bin_true/PgExtWin.Contract.Tests
```

- **合格条件**: `git apply` 終了コード `0`（競合 `0`）、`false`/`true` 両構成とも `PGEXTWIN_DOWNLOAD_EXACT_PASS:36`・`PGEXTWIN_DOWNLOAD_EXACT_ROSTER_PASS: slots=369 aliasSlots=10`、contract checks `1127 PASS`（`false`）・`274 PASS`（`true`、Linux上では Windows専用2件スキップ）。

### Step 3: `#2110`（`#2104`+`#2108` 統合サイト生成修正）

```bash
git apply --check ../apply-patches/p2110.patch
git apply ../apply-patches/p2110.patch
```

- **合格条件**: `git apply` 終了コード `0`（`tools/site/build_site.py`・`.github/workflows/pages-deploy.yml` ともに競合 `0`）。

### Step 4: `#2107`（`cli-production-e2e.yml` 369資産整合＋指定版E2Eフック）

```bash
git apply --check ../apply-patches/p2107.patch
git apply ../apply-patches/p2107.patch
python3 -c "import yaml, pathlib; [yaml.safe_load(pathlib.Path(p).read_text()) for p in ['.github/workflows/cli-install-grant.yml','.github/workflows/cli-production-e2e.yml','.github/workflows/cli-signed-catalog-feed.yml','.github/workflows/pages-deploy.yml']]; print('YAML_4_OK')"
```

- **合格条件**: `git apply` 終了コード `0`（競合 `0`）、変更ワークフロー4ファイルすべて `YAML_4_OK`。

### Step 5: サイト再生成とコミット前確認

```bash
python3 tools/site/build_site.py
python3 tools/site/build_site.py --check
git diff --check
```

- **合格条件**: `site=generated files=56`、`site=check PASS files=56`、`git diff --check` 出力なし。
- ここで作業ブランチへコミットし、承認済みPR経由（または承認手順）で `pgextwin/catalog` `main` へ反映する。

---

## 2. EXE 差し替え手順（`cli-v1.0.0` 維持時）と SHA-256 更新先一覧

`#2106` のソース適用のみでは公開済み `cli-v1.0.0/pgextwin.exe` は更新されないため、指定版取得（`--version` / `--revision`）を有効化した `pgextwin.exe` を `cli-v1.0.0` のまま配信する場合は、`.github/workflows/cli-release.yml` を使用する。

### 2.0 事前確認済みの Windows 候補ビルド実測（staging）

`pgextwin/pgextwin-build-staging` 上で Windows Native AOT 候補ビルドおよびプローブが先行成功済み:

- **Workflow**: `.github/workflows/cli-exact-release-candidate-windows.yml`（`CLI exact-release candidate Windows build`）
- **Run**: `53044230610`（`completed / success`、ジョブ `build-and-probe` `success`、完了 `2026-12-31T21:55:17Z`）
- **head_branch / head_sha**: `candidate/cli-public-exact-receipts` / `1ed2bb8b863560cacba4bbbb32f20261e3b47ced`
- **Artifact**: `cli-exact-release-windows-candidate-53044230610`（ID `18362472959`、size `4,925,159` bytes、zip アーカイブ digest `sha256:1072122b981164cb56adff24f0d2219d95e634ede69eb4e979639e90a68630a4`）

※ 上記 `sha256:1072122b...` は staging 候補 artifact（zip）のダイジェストであり、本番 `cli-v1.0.0` の `pgextwin.exe` 本体の SHA-256 ではない。本番差し替えでは下記 2.1 の `pgextwin/catalog` `cli-release.yml` が生成・出力する `pgextwin.exe` の実測 `SHA256=<NEW_SHA256>` を 2.2 へ反映する。

### 2.1 ビルド・差し替え手順（`pgextwin/catalog` `main` 反映後）

1. **旧 `cli-v1.0.0` アセットのローカル退避（切り戻し用バックアップ）**:
   ```bash
   mkdir -p ../backup-cli-v1.0.0
   gh release download cli-v1.0.0 --repo pgextwin/catalog --dir ../backup-cli-v1.0.0
   ```
   - 合格条件: 旧 `pgextwin.exe`（SHA-256 `bdef87b82d668cbb14696a26a7af1b03e27113c10eb478e080a8f3f09a8d72e9`）および `SHA256SUMS.txt` 等が退避済みであること。
2. **先行確認ビルド（公開なし・安全確認）**:
   ```bash
   gh workflow run cli-release.yml --repo pgextwin/catalog --ref main \
     -f build_only=true -f replace_existing=false
   ```
   - 合格条件: ジョブ成功、ログに `CLI_CANDIDATE_BUILD=PASS VERSION=1.0.0 BYTES=... SHA256=<NEW_SHA256>` が出力され、`smoke_cli.py` および Windows 上の `PgExtWin.Contract.Tests`（`false`/`true` 両構成）が全 PASS すること。
   - 任意で `cli-install-e2e.yml` に `build_only` の run ID を渡して先行 E2E 確認も可能。
3. **本番 `cli-v1.0.0` 差し替え（オーナー承認後のみ）**:
   ```bash
   gh workflow run cli-release.yml --repo pgextwin/catalog --ref main \
     -f build_only=false -f replace_existing=true
   ```
   - 処理内容（`.github/workflows/cli-release.yml` 実体）: `pgextwin.exe`, `pgextwin-1.0.0-win-x64.spdx.json`, `THIRD-PARTY-NOTICES.md`, `DOTNET-THIRD-PARTY-NOTICES.txt`, `SHA256SUMS.txt` を `cli-v1.0.0` へ `--clobber` 上書きアップロードし、タグ `cli-v1.0.0` を `main` HEAD へ更新。
   - 合格条件: ログに `CLI_RELEASE=PASS VERSION=1.0.0 BYTES=... SHA256=<NEW_SHA256>` が出力され、`gh release view cli-v1.0.0 --repo pgextwin/catalog` で新アセットと `SHA256SUMS.txt` が一致すること。

### 2.2 SHA-256 更新先一覧（現行 SHA `bdef87b82d668cbb14696a26a7af1b03e27113c10eb478e080a8f3f09a8d72e9` の全参照箇所）

`cli-v1.0.0` の `pgextwin.exe` を差し替えた後、以下の**手動更新元 8 ファイル**の SHA-256 を `<NEW_SHA256>` へ更新し、`python3 tools/site/build_site.py` を再実行して**自動再生成 8 ファイル**へ反映する（合計 16 ファイル）。

**手動更新元（8ファイル）**:
1. `README.md`（L19）
2. `README_ja.md`（L19）
3. `docs/website/website-copy-en.md`（L15）
4. `docs/website/website-copy-ja.md`（L15）
5. `site/en/docs/install.md`（L9）
6. `site/en/docs/quickstart.md`（L12 — `tools/site/build_site.py` が `index.html` / `cli.html` の SHA-256 参照元として使用）
7. `site/ja/docs/install.md`（L9）
8. `site/ja/docs/quickstart.md`（L12）

**`python3 tools/site/build_site.py` 再実行で自動更新される生成物（8ファイル）**:
9. `site/en/index.html`（L37）
10. `site/en/cli.html`（L28）
11. `site/ja/index.html`（L37）
12. `site/ja/cli.html`（L28）
13. `site/en/docs/install.html`（L34）
14. `site/en/docs/quickstart.html`（L35）
15. `site/ja/docs/install.html`（L34）
16. `site/ja/docs/quickstart.html`（L35）

**更新漏れ確認コマンド**:
```bash
python3 tools/site/build_site.py
python3 tools/site/build_site.py --check
git grep "bdef87b82d668cbb14696a26a7af1b03e27113c10eb478e080a8f3f09a8d72e9" || echo "OLD_SHA_ZERO_OK"
git grep -c "<NEW_SHA256>"
```
- **合格条件**: 旧 SHA が `0` 件、新 SHA が上記 16 ファイルすべてで一致、`build_site.py --check` が PASS。

---

## 3. 適用後の実測確認

### 3.1 資産リンク `369/369` 維持・言語切替 `52/52`・install例/外部絞り込み確認

ローカル（コミット前）および Pages デプロイ後に、生成済み `site/` に対して以下を確認する。

- **資産リンク `369/369`**: `registry/current.json` の公式優先 369 資産 URL が `site/en/index.html`・`site/ja/index.html` の双方で `369/369` 存在（欠落 `0`）。
- **言語切替 `52/52`**: `site/en/**/*.html`（26ページ）と `site/ja/**/*.html`（26ページ）の全 52 ページで、`日本語`/`English` リンクが対応する他言語ページ（トップは `../ja/`・`../en/`、その他は相対同一パス）を指すこと（ミスマッチ `0`）。
- **install例 / 外部絞り込み / 件数内訳**: EN/JA とも install 例 `79/79` 一致（PG19 `pg_hint_plan 1.9.0` rev `1`、`pgaudit 19.0` rev `1`）、`--proof-dir` `0` 件（`index.html` / `cli.html`）、外部絞り込み PG15–19 が `5, 5, 5, 6, 2`、件数表示が `85`（収録 `78`・外部/スタンドアロン `7`）、`site/index.html` が `assets/styles.css` 付きで `pages-deploy.yml` に上書きされないこと。

### 3.2 `feed/grant` 同時配信の確認方法（`#2105`）

`main` 反映により `cli-signed-catalog-feed.yml` →（`workflow_run`）→ `cli-install-grant.yml` →（`workflow_run`）→ `pages-deploy.yml` が連鎖する。完了後、公開エンドポイント 3 本の一致を確認する。

```bash
curl -fsSL https://pgextwin.github.io/catalog/feed/v1/current.json -o /tmp/live-feed-v1.json
curl -fsSL https://pgextwin.github.io/catalog/grant/v1/current.json -o /tmp/live-grant-v1.json
curl -fsSL https://pgextwin.github.io/catalog/grant/v2/current.json -o /tmp/live-grant-v2.json
```

確認ポイント（`tools/registry-v1/pair_delivery.py` の結合契約）:
1. `feed/v1/current.json`・`grant/v1/current.json`・`grant/v2/current.json` のすべてが HTTP 200 で取得でき、ペイロード内の `catalogCommit` が 3 本とも同一 SHA であること。
2. `grant/v1`・`grant/v2` 内の `catalogDigest` が、`feed/v1` ペイロード生バイトの SHA-256 と一致すること。
3. `grant/v1`・`grant/v2` 内の `sequence` および有効期間が一致し、現在時刻が有効期間内であること。
4. `pages-deploy.yml` のログで `pair_delivery.py assemble build/pages-output` が成功し、`site/index.html` が上書きされていないこと。

### 3.3 `cli-production-e2e.yml` 実測確認（`#2107`、EXE差し替え後）

```bash
# 全369資産取得 + 指定版取得（例: pg_hint_plan PG19 1.9.0 rev 1）
gh workflow run cli-production-e2e.yml --repo pgextwin/catalog --ref main \
  -f download_all=true -f cli_version=1.0.0 \
  -f versioned_package=pg_hint_plan -f versioned_pg=19 \
  -f versioned_version=1.9.0 -f versioned_revision=1
```

- **合格条件**: `download --all` と `verify` が `369` 資産（自前 343 + 外部/スタンドアロン 26）で PASS し、`versioned_package` の指定版取得・検証も PASS すること。

---

## 4. 失敗時の切り戻し手順

1. **ローカル適用中（コミット前）に失敗した場合**:
   - 適用済みパッチを逆順で戻す（例: `git apply -R ../apply-patches/p2107.patch` 等）か、作業ツリーを初期化する（`git checkout -- .`、未追跡ファイルは手動確認のうえ整理）。`main` には影響なし。
2. **作業ブランチへコミット済み・`main` 未マージの場合**:
   - PR をマージせずクローズまたは修正コミットで対応。本番影響なし。
3. **`pgextwin/catalog` `main` へマージ後に問題が判明した場合**:
   - 履歴破壊（force-push）は行わず、マージコミットを `git revert -m 1 <MERGE_SHA>` で打ち消す新コミットを `main` へ反映し、`python3 tools/site/build_site.py` の整合を確認する。
   - `pages-deploy.yml` が `main` プッシュで自動再実行され、旧サイトへ戻る。
4. **`cli-v1.0.0` の EXE 差し替え後に問題が判明した場合**:
   - 2.1 手順1で退避しておいた旧 `cli-v1.0.0` アセット一式（旧 `pgextwin.exe` SHA-256 `bdef87b82d668cbb14696a26a7af1b03e27113c10eb478e080a8f3f09a8d72e9`・`SHA256SUMS.txt`・`spdx.json`・`NOTICES`）を `gh release upload cli-v1.0.0 --repo pgextwin/catalog --clobber` で再登録し、タグ `cli-v1.0.0` を旧タグ先コミット（`246e4e08f4a61a69b58d497a9fb383ca078e9cfe`）へ戻したうえで、2.2 の 16 ファイルを旧 SHA へ戻すコミットを反映する。
5. **`feed/grant` 同時配信で途中失敗した場合**:
   - `pair_delivery.py` の設計上、対応する公開 `grant` と `feed` のペアが揃わない限り `pages-deploy.yml` は公開ペアを進めないため、直前の整合済みペアが維持される。失敗ワークフローのログを確認し、原因修正後に `cli-signed-catalog-feed.yml`（または `cli-install-grant.yml`）を再実行する。
