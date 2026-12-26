# SEO External 6 Channels — Submission-Ready Inputs Pack (v1)

本パックは、**正式公開直後にそのまま実行できる SEO 外部施策 6 件の提出可能入力**を、`pgextwin/pgextwin-build-staging` 上に再現可能かつ非捏造で揃えたドラフト成果物です。

- **進捗分子**: SEO 提出可能入力 `0/6 → 6/6`（増分 `+6`）
- **重複確認**: PR `#610`（`ff42ff7ec262302ba10b31d45927767f41328c79`）は `"actual": null` のメタデータ整理ワークシートのみであり、実行可能な manifest 生成器・オフライン検証テスト・`pgextwin/catalog` 実構造に整合した設定手順書・`awesome-postgres` PR ドラフトを含まないため重複 `0/6`（PR `#621` は公開前静的 SEO 検証器であり別領域）。
- **ガバナンス境界（厳守）**:
  - `externalSubmissionPerformed: false`（外部送信・実提出なし）
  - `accountOperations: 0`（Search Console / Bing / Analytics / GitHub 外部 PR 等のアカウント操作なし）
  - `externalCommunications: 0`（外部連絡なし）
  - `formalBindingCount: 0`（正式収録・公開・署名・マージなし）
  - 未確定値（正式公開リリース URL・最終バージョン・SHA-256・所有権確認トークン・Analytics プロパティ ID）は一切捏造せず、実行時の明示入力パラメータまたはプレースホルダとして分離しています。

## 対象 6 施策と成果物対応

| # | チャネル | 状態 | 成果物 | 残る外部前提（正式公開後） |
|---|---|---|---|---|
| 1 | **Google Search Console** | `SUBMISSION_READY_INPUT` | `search-console-bing-analytics-runbook.md` | 正式公開完了・オーナー承認・所有権確認ファイル／トークン取得 |
| 2 | **Bing Webmaster Tools** | `SUBMISSION_READY_INPUT` | `search-console-bing-analytics-runbook.md` | 正式公開完了・オーナー承認・`msvalidate.01` トークン取得（または GSC インポート） |
| 3 | **winget (`microsoft/winget-pkgs`)** | `SUBMISSION_READY_INPUT` | `scripts/seo-manifests/generate_manifests.py` + `test_generate_manifests.py` | 正式公開 CLI リリース確定（version / asset URL / SHA-256 / license / release date）＋オーナー承認 |
| 4 | **Scoop (`ScoopInstaller/Scoop`)** | `SUBMISSION_READY_INPUT` | `scripts/seo-manifests/generate_manifests.py` + `test_generate_manifests.py` | 正式公開 CLI リリース確定（version / asset URL / SHA-256 / license）＋オーナー承認 |
| 5 | **awesome-postgres (`dhamaniasad/awesome-postgres`)** | `SUBMISSION_READY_INPUT` | `awesome-postgres-submission-draft.md` | 正式公開完了（`https://pgextwin.github.io/catalog/` 稼働確認）・対象リポジトリ最新 `CONTRIBUTING.md` 確認＋オーナー承認 |
| 6 | **Analytics** | `SUBMISSION_READY_INPUT` | `search-console-bing-analytics-runbook.md` | 正式公開完了・オーナー承認・計測プロバイダ選定およびプロパティ ID 取得 |

## ファイル一覧

1. `docs/seo-external-6-submission-ready-inputs-v1/README.md` — 本パック概要・重複除外根拠・ガバナンス境界
2. `docs/seo-external-6-submission-ready-inputs-v1/seo-6-submission-ready-manifest.json` — 6 施策の機械可読インデックス（必須入力・完了条件・残前提）
3. `docs/seo-external-6-submission-ready-inputs-v1/search-console-bing-analytics-runbook.md` — `pgextwin/catalog` 実サイト構造に整合した Search Console / Bing / Analytics 実装・検証手順書
4. `docs/seo-external-6-submission-ready-inputs-v1/awesome-postgres-submission-draft.md` — 公開可能・検証済み事実のみで構成した `awesome-postgres` 提出ドラフト
5. `scripts/seo-manifests/generate_manifests.py` — 正式リリース値から winget（3 ファイル YAML, `ManifestVersion: 1.6.0`）および Scoop（`pgextwin.json`）を生成する決定論的 CLI
6. `scripts/seo-manifests/test_generate_manifests.py` — オフライン fixture テストスイート（正常生成・決定論性・不正値／staging URL 拒否・マニフェスト整合性）

## ローカル検証コマンド

```bash
python3 -m py_compile scripts/seo-manifests/generate_manifests.py scripts/seo-manifests/test_generate_manifests.py
python3 scripts/seo-manifests/test_generate_manifests.py
```

## 正式公開後の winget / Scoop 生成実行例

正式公開 CLI リリースの確定値が得られた後、以下の通り実行します（`<...>` を確定値に置換）：

```bash
python3 scripts/seo-manifests/generate_manifests.py \
  --version "<SEMVER_X_Y_Z>" \
  --asset-url "https://github.com/pgextwin/catalog/releases/download/cli-v<SEMVER_X_Y_Z>/pgextwin.exe" \
  --sha256 "<64_HEX_SHA256>" \
  --release-date "<YYYY-MM-DD>" \
  --license "<SPDX_LICENSE_ID>" \
  --output-dir "./dist/seo-manifests"
```
