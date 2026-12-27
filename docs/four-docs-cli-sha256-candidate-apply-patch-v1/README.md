# 4文書 CLI_SHA256 候補値適用パッチ束（v1）

作成: Muse  
対象ステータス: 候補適用パッチ ready（**正式 Release・公開・署名・マージ未実施**）

## 1. 概要と分子変化（実ファイル特定結果）

現行の候補適用状態（`pgextwin/build-clean-candidate` PR #1 HEAD `9e22892bddda8caf1484ed4fbeef4abc6c9c0fb6`・`pgextwin/catalog-clean-candidate` PR #2 HEAD `f2677bc56fd0f04af66ca622c6ab866d83474486`、計 **54/68 文書・68/84 配置**）に対して、`website-copy` EN/JA・`install` EN/JA の4文書へ候補ビルドの `CLI_SHA256` 値を仮適用できる実パッチ（`candidate.patch`）を収録しています。

- **候補ビルド実測 SHA-256**: `ff25d23ee9c50babd55fe0d0e7708d4ae5368eaf77bb98711e65914764dd0863`
  - 根拠: HEAD `9db2ef3`（`9db2ef36a3ca35699f13e84aa1dd63a2971bac55`）、Windows Run `cli-v1-candidate-build` `52164260529`（`success`）、`cli-contract-fixtures` `52164295745`（`success`）、署名 feed dry-run `52164260518`（`success`）。
  - **注意**: これは **候補ビルドの値であり、正式 CLI 1.0 Release 値ではありません**。正式 Release 公開時に必ず正式署名済み SHA-256 へ再差替してください。

### 適用先スロットと適用後の候補適用分子

4文書はいずれも `pgextwin/catalog-clean-candidate` PR #2（ブランチ `candidate/ready20-docs-20261228`、HEAD `f2677bc56fd0f04af66ca622c6ab866d83474486`）に **未配置（`ABSENT`）** であり、`pgextwin/build-clean-candidate` PR #1（HEAD `9e22892bddda8caf1484ed4fbeef4abc6c9c0fb6`）側の配置対象はありません（0 配置）。

| # | docId | 適用先リポジトリ / パス（writeSlotId） | Phase / Order | 現行状態 | 適用操作 |
|---|---|---|---|---|---|
| 1 | `website-copy-en` | `pgextwin/catalog-clean-candidate:docs/website/website-copy-en.md` | Phase 3 / #39 | `ABSENT` | `create` |
| 2 | `website-copy-ja` | `pgextwin/catalog-clean-candidate:docs/website/website-copy-ja.md` | Phase 3 / #40 | `ABSENT` | `create` |
| 3 | `install-en` | `pgextwin/catalog-clean-candidate:site/en/docs/install.md` | Phase 3 / #48 | `ABSENT` | `create` |
| 4 | `install-ja` | `pgextwin/catalog-clean-candidate:site/ja/docs/install.md` | Phase 3 / #59 | `ABSENT` | `create` |

- **文書数**: `54/68 → 58/68`（**+4 文書**）
- **配置数**: `68/84 → 72/84`（**+4 配置**、すべて `catalog-clean-candidate` 側／`build-clean-candidate` 側 +0 配置）
- **重複 / 欠落**: 重複 0・欠落 0

## 2. 候補値適用箇所と正式 Release 時差替箇所の明確な区別

| 区分 | 対象項目 | 現行パッチでの扱い | 正式 CLI 1.0 Release 時の対応 |
|---|---|---|---|
| **候補値適用済み（仮適用）** | `{{CLI_SHA256}}` | 候補ビルド値 `ff25d23ee9c50babd55fe0d0e7708d4ae5368eaf77bb98711e65914764dd0863`（HEAD `9db2ef3` / Run `52164260529`）を投入し、「候補値であり正式 Release 値ではない」旨を各行へ明記 | **正式署名済み `pgextwin.exe` の SHA-256 へ再差替**し、候補注記を正式リリース表記へ更新 |
| **正式 Release 時差替（未確定 `null` 維持）** | `{{CLI_RELEASE_TAG}}` | プレースホルダーのまま保持（捏造なし、`manifest.json` 上は `null`） | 正式 Release タグ確定後に投入 |
| **正式 Release 時差替（未確定 `null` 維持）** | `{{CLI_EXE_URL}}` | プレースホルダーのまま保持（捏造なし、`manifest.json` 上は `null`） | 正式 Release バイナリ URL 確定後に投入 |

### 各文書の変更行（4ファイル各1行）

1. `docs/website/website-copy-en.md`（15行目）
   - 候補適用後: `- **CLI release metadata (candidate SHA-256 pre-applied; replace at official release)**: Release \`{{CLI_RELEASE_TAG}}\` (\`{{CLI_EXE_URL}}\`, candidate build SHA-256 \`ff25d23ee9c50babd55fe0d0e7708d4ae5368eaf77bb98711e65914764dd0863\` from HEAD \`9db2ef3\` / Run \`52164260529\` — candidate value only, NOT the official Release SHA-256; replace with official CLI 1.0 release metadata and signed SHA-256 at release time).`
2. `docs/website/website-copy-ja.md`（15行目）
   - 候補適用後: `- **CLI リリース情報（候補 SHA-256 仮適用済み・正式公開時に確定値へ差替）**: リリース \`{{CLI_RELEASE_TAG}}\`（\`{{CLI_EXE_URL}}\`、候補ビルド SHA-256 \`ff25d23ee9c50babd55fe0d0e7708d4ae5368eaf77bb98711e65914764dd0863\`［HEAD \`9db2ef3\` / Run \`52164260529\`］— 候補値であり正式 Release 値ではありません。正式 CLI 1.0 公開時にタグ・URL・正式署名済み SHA-256 へ差し替えます）。`
3. `site/en/docs/install.md`（9行目）
   - 候補適用後: `- **CLI**: \`pgextwin.exe\` (\`{{CLI_RELEASE_TAG}}\`) obtained from \`{{CLI_EXE_URL}}\` and verified against candidate build SHA-256 \`ff25d23ee9c50babd55fe0d0e7708d4ae5368eaf77bb98711e65914764dd0863\` (HEAD \`9db2ef3\` / Run \`52164260529\` — candidate value only, NOT the official Release SHA-256; replace tag, URL, and SHA-256 with the official CLI 1.0 release artifact values at release time). Confirm locally with \`pgextwin --version\`.`
4. `site/ja/docs/install.md`（9行目）
   - 候補適用後: `- **CLI**: \`{{CLI_EXE_URL}}\` から取得し、候補ビルド SHA-256 \`ff25d23ee9c50babd55fe0d0e7708d4ae5368eaf77bb98711e65914764dd0863\`（HEAD \`9db2ef3\` / Run \`52164260529\` — 候補値であり正式 Release 値ではありません。正式 CLI 1.0 公開時にタグ・URL・正式署名済み SHA-256 へ差し替えます）を確認した \`pgextwin.exe\`（\`{{CLI_RELEASE_TAG}}\`）。ローカルで \`pgextwin --version\` を確認します。`

## 3. 候補ブランチへの適用手順（Muse 向け）

`pgextwin/catalog-clean-candidate` の候補ブランチ `candidate/ready20-docs-20261228`（HEAD `f2677bc56fd0f04af66ca622c6ab866d83474486`）の作業ツリーで以下を実行します。

```bash
git apply --check /path/to/candidate.patch
git apply /path/to/candidate.patch
git status -s
```

## 4. 収録ファイル一覧

- `README.md` — 本書（適用先・分子変化・候補値/正式値区別・適用手順）
- `candidate.patch` — `pgextwin/catalog-clean-candidate` PR #2 へそのまま適用可能な unified diff
- `candidate/docs/website/website-copy-en.md` — 候補 SHA-256 適用済み全文（EN）
- `candidate/docs/website/website-copy-ja.md` — 候補 SHA-256 適用済み全文（JA）
- `candidate/site/en/docs/install.md` — 候補 SHA-256 適用済み全文（EN）
- `candidate/site/ja/docs/install.md` — 候補 SHA-256 適用済み全文（JA）
- `manifest.json` — 対象 PR HEAD・4配置スロット・前後 SHA-256・未確定 `null` 項目・ガバナンス制約
- `verify_four_docs_cli_sha256_candidate_patch.py` — オフライン整合・`git apply` 適用/逆適用検証スクリプト
- `test_four_docs_cli_sha256_candidate_patch.py` — `unittest` 機械試験

## 5. ローカル検証コマンド

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/four-docs-cli-sha256-candidate-apply-patch-v1/verify_four_docs_cli_sha256_candidate_patch.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s docs/four-docs-cli-sha256-candidate-apply-patch-v1 -p "test_*.py" -v
```
