# 公開ドキュメント 18種 `null` トークン 実行時一括置換＆検証ランナー Runbook

## 1. 重複確認と作業切替の根拠

当初依頼の「公開ドキュメント ready20文書（ready14文書＋固定値6文書）clean本適用パッチ束」は、既存ドラフト PR 群と完全重複しているため作り直しませんでした。
- **`#1470`**（`574b0f33`）: `ready14文書（16配置）` W2候補適用パッチ束（preimage / apply / postapply / reverse 検証済み）
- **`#1478`**（`0eea27d4`）: `固定値6文書（10書込枠）` W2候補適用パッチ束（preimage / apply / postapply / reverse 検証済み）
- **`#1493`**（`5b112a0f`）: 全68文書・84配置 統合パッチ束（上記20文書26配置＋残り48文書58配置を統合済み）
- **`#1466`**（`ad0d6966`）: 全68文書・84配置 EN/JA リンク・表示確認 直接入力束

上記と重複しない最小の分子が動く作業として、Wave 1（`ready20`: `null` トークン0件）の次に控える **Wave 2（残り48文書・58書込枠）の18種 `null` トークンを、実値確定時に fail-closed で検証・一括置換する実行時ランナー直接入力束**（`0/1 → 1/1` 件 ready）を作成しました。

## 2. 18種 `null` トークンと検証ルール（現在すべて `null` 維持）

| 条件群 | トークン数 | 主な形式検証ルール |
| --- | --- | --- |
| `cli_1_0_release` | 7 | URL (`https://github.com/pgextwin/...`)、タグ (`cli-vX.Y.Z`)、版 (`X.Y.Z`)、`CLI_SHA256`（64桁小文字 hex） |
| `signed_feed_v1` | 2 | `PUBLISHED_COMBINATION_COUNT`（正の整数）、`SIGNED_CATALOG_SHA256`（64桁小文字 hex） |
| `dates_and_policy` | 3 | `RELEASE_DATE`・`EFFECTIVE_DATE`・`REVIEW_DATE` はすべて `YYYY-MM-DD` かつ **3トークン同一値必須**（placeholder 12決定準拠） |
| `github_features` | 2 | `DISCUSSIONS_URL`・`SECURITY_ADVISORY_URL`（`https://github.com/pgextwin/...`） |
| `phase_b_endpoints` | 3 | `EXIT_CODE_SPEC_URL`・`JSON_SCHEMA_URL`・`SIGNED_FEED_ENDPOINT_URL`（`https://...`） |
| `contact_emails_and_ga` | 1 | `GA_ID`（`G-[A-Z0-9]{8,16}`）、`mailto:` 混入禁止 |

## 3. 実行手順（Phase B／CLI 1.0／SEO 実値確定後のみ）

```bash
# 1. マニフェスト整合性＋18トークン null 維持確認
PYTHONDONTWRITEBYTECODE=1 python3 docs/public-docs-18-null-tokens-runtime-substitution-runner-direct-input-v1/substitute_18_null_tokens.py --verify-manifest

# 2. 実値確定後、dry-run で全18トークン検証＋未置換0確認
PYTHONDONTWRITEBYTECODE=1 python3 docs/public-docs-18-null-tokens-runtime-substitution-runner-direct-input-v1/substitute_18_null_tokens.py \
  --values-json /path/to/verified-runtime-values.json \
  --target-dir /path/to/candidate-checkout

# 3. 問題なければ --apply で一括置換（未確定値や不正形式が1件でもあれば即時中断・書込0件）
PYTHONDONTWRITEBYTECODE=1 python3 docs/public-docs-18-null-tokens-runtime-substitution-runner-direct-input-v1/substitute_18_null_tokens.py \
  --values-json /path/to/verified-runtime-values.json \
  --target-dir /path/to/candidate-checkout \
  --apply
```

## 4. 切り戻し・ガバナンス
- 置換後に異常を検出した場合は `git -C /path/to/candidate-checkout checkout -- .` で即時復元する。
- 本 PR 時点ではドラフト PR 作成のみであり、clean リポジトリへの実書込・実適用（`0/68` 維持）・マージ・公開・署名・dispatch・上流送信・外部登録・機能有効化・告知投稿は一切行っていない。
