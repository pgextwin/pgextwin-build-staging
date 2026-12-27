# Clean Docs Ready 14 (16 Write Slots) — W2 Candidate Apply Patch Bundle v1

`pgextwin/build-clean-candidate`（6配置）および `pgextwin/catalog-clean-candidate`（10配置）に対して、そのまま `git apply --check` / `git apply` / `git apply -R` を実行できる公開ドキュメント **ready14文書・16配置** の W2候補適用パッチ直接入力束です。

- **基準PR**: `#1415`（確定14文書束）・`#1462`（68文書・84配置 最終manifest）・`#1466`（EN/JAリンク・表示確認直接入力）
- **進捗分子**: ready14 W2候補適用 直接入力 **`0/14 → 14/14`文書（`16/16`配置）ready**（clean本適用は **`0/68`文書維持**）

## 同梱ファイル
- `patches/build-clean-candidate-ready-14-6-slots.patch` — `build-clean-candidate` 向け unified git diff（6配置: create 4 / overwrite 2）
- `patches/catalog-clean-candidate-ready-14-10-slots.patch` — `catalog-clean-candidate` 向け unified git diff（10配置: create 10 / overwrite 0）
- `ready-14-w2-candidate-apply-patch-manifest.json` — 16配置のPreimage（SHA-256・bytes・git blob）・Postimage・検証仕様・切り戻しコマンド・18件nullトークン維持台帳
- `verify_ready_14_w2_candidate_apply_patch.py` — 静的検証 / Preimage＋`git apply --check` / 適用後検証 / オフライン一時リポジトリ往復試験スクリプト
- `READY-14-W2-CANDIDATE-APPLY-RUNBOOK.md` — 配置一覧・Preimage表・適用前確認・適用後検証・切り戻し手順書
- `test_ready_14_w2_candidate_apply_patch.py` — オフライン自動テスト（`unittest`）

## クイック実行
```bash
# オフライン単体試験（6/6 PASS）
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s docs/clean-docs-ready-14-w2-candidate-apply-patch-bundle-v1 -p 'test_*.py' -v

# オフライン一時リポジトリ往復検証（git apply --check → apply → post-verify → apply -R）
PYTHONDONTWRITEBYTECODE=1 python3 docs/clean-docs-ready-14-w2-candidate-apply-patch-bundle-v1/verify_ready_14_w2_candidate_apply_patch.py --self-test-apply-in-temp
```
