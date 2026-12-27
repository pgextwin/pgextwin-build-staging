# 非収録未表示21件 `catalog-clean-candidate` 候補反映パッチ適用 Runbook

本ランブックは、既存ドラフト PR `#1433`（切替適用ドラフト束）・`#1468`（候補サイト反映 直接入力束 21/21 ready）・`#1474`（EN/JA 表示確認 直接入力束 1/1 ready）を参照統合し、`pgextwin/catalog-clean-candidate`（基準 HEAD: `b78fbc6174011f611ddfffd77baa3bff1e709b8a`）へそのまま適用可能な統一パッチの適用・検証・切り戻し手順を定義します。

## 1. 実測差分とパッチ対象

`pgextwin/catalog-clean-candidate`（HEAD `b78fbc61`）のライブ確認結果:
- `site/data/not-included.json`: 既に全29件（既存8件＋未表示21件、`lastReviewedOn` 含む）を収録済み（`#1412/#1433/#1468/#1474` とバイト一致）。本パッチでは変更せず、読み取り専用の事前 preimage 照合対象とする。
- EN/JA 4サーフェス（`site/en/index.html`, `site/ja/index.html`, `README.md`, `README_ja.md`）: 21件の項目行は存在するが、**全21件×4サーフェス（84反映枠）で `lastReviewedOn`（最終確認日）が 0/21 件欠落**しており、`#1474` の表示確認合格基準（`expectedLastReviewedOn`）を満たしていない。
- 本パッチ `patches/catalog-clean-candidate-not-included-21-en-ja-4surfaces.patch` は、既存8件・`<meta name="robots" content="noindex">`・公式配布物確認対象5件セクションを維持したまま、未表示21件すべてに公開可能な `lastReviewedOn`（EN: `(Last checked: YYYY-MM-DD)` / JA: `（最終確認日: YYYY-MM-DD）`）を反映する。

## 2. 事前条件（Phase B 承認後・適用直前）

1. G1 最終確認および Phase B 実行承認が完了していること。
2. `pgextwin/catalog-clean-candidate` の対象ブランチが `b78fbc6174011f611ddfffd77baa3bff1e709b8a`（または preimage SHA-256 一致状態）であること。
3. dot 担当レーン（CLI 1.0・署名フィード v4）への変更を含まないこと。

## 3. 適用手順

```bash
# 1. オフライン整合性確認
python3 docs/not-included-21-catalog-clean-candidate-apply-patch-bundle-v1/verify_not_included_21_catalog_patch.py

# 2. 対象リポジトリの preimage 照合 + git apply --check
python3 docs/not-included-21-catalog-clean-candidate-apply-patch-bundle-v1/verify_not_included_21_catalog_patch.py \
  --catalog-repo /path/to/catalog-clean-candidate \
  --phase preimage

# 3. パッチ適用（承認後の実行フェーズのみ）
git -C /path/to/catalog-clean-candidate apply \
  /path/to/pgextwin-build-staging/docs/not-included-21-catalog-clean-candidate-apply-patch-bundle-v1/patches/catalog-clean-candidate-not-included-21-en-ja-4surfaces.patch

# 4. 適用後検証（postimage SHA-256 / 21件×4サーフェス / EN・JA一致 / 禁止語0 / noindex維持）
python3 docs/not-included-21-catalog-clean-candidate-apply-patch-bundle-v1/verify_not_included_21_catalog_patch.py \
  --catalog-repo /path/to/catalog-clean-candidate \
  --phase postapply
```

## 4. 中止条件と切り戻し手順

次のいずれかに該当する場合は即時中止し、切り戻すこと。
- 対象4ファイルまたは `site/data/not-included.json` の preimage SHA-256 不一致
- `git apply --check` 失敗
- `postapply` 検証での件数不一致（21/21 未満・重複発生・既存8件欠落）
- `pg_stat_kcache`・公式確認対象5件の非収録セクション混入・`{{...}}`・`mailto:` 検出
- HTML サーフェスの `<meta name="robots" content="noindex">` 消失

```bash
# 逆パッチによる切り戻し（未コミット状態）
git -C /path/to/catalog-clean-candidate apply -R \
  /path/to/pgextwin-build-staging/docs/not-included-21-catalog-clean-candidate-apply-patch-bundle-v1/patches/catalog-clean-candidate-not-included-21-en-ja-4surfaces.patch

# またはファイル単位の復元
git -C /path/to/catalog-clean-candidate checkout -- \
  site/en/index.html site/ja/index.html README.md README_ja.md
```

## 5. ガバナンスと未確定値（`null` 維持）

- 本 PR 時点では **ドラフト PR 作成のみ** であり、実適用・実ページ切替・マージ・公開・署名・dispatch・リポ操作・上流送信・外部登録は一切実施していない。
- 実表示は `8/29` 件、実ページ切替は `0/21` 件を維持する。
- 未確定の切替実行日時・公開日時・適用後コミット SHA・公開 URL はマニフェスト上で `null` を維持する。
