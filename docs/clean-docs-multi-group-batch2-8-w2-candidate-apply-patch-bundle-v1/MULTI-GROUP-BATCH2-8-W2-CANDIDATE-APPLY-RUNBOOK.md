# blocked複数群16文書 第2バッチ最終8文書（10書込枠）W2候補適用パッチ Runbook

- **基準PR**: `#1453`（`multi_group_16` 第2バッチ改訂ドラフト、`13f0ce37`）, `#1460`（cross-repo相対リンク調整、`2cd4c797`）, `#1462`（最終manifest、`b5bd4522`）, `#1466`（EN/JA表示確認、`ad0d6966`）
- **対象リポ・検証済みBASE HEAD**:
  - `pgextwin/build-clean-candidate` (`main`): `7c0402135dfc4930f88bd1c49566ca4c1f482d02`（**2書込枠**）
  - `pgextwin/catalog-clean-candidate` (`main`): `b78fbc6174011f611ddfffd77baa3bff1e709b8a`（**8書込枠**）
- **分子の進捗**: 候補適用パッチ直接入力 **`56/68 → 64/68`文書**（**`70/84 → 80/84`書込枠**、`multi_group_16` **`8/16 → 16/16`文書完了**）。clean本適用は **`0/68`文書維持**、ready実測は **`14/68`文書維持**。
- **未確定トークン**: 本バッチ内の9トークンおよび全体台帳18トークンは全て **`null`（`UNINJECTED_NULL`）維持**。

> 本束は W2 候補適用の**直接入力（patch束）**であり、実適用・マージ・正式収録・公開・署名・dispatch・リポ操作・上流送信・外部登録・機能有効化は含みません。

## 1. 事前点検（preimage照合）

各対象リポのクリーンチェックアウト上で、対象10書込枠が全て `ABSENT`（0 bytes）であることを確認します。

```bash
# build-clean-candidate (2 slots)
python3 verify_multi_group_batch2_8_patch.py --repo build --phase preimage --target-dir <build-clean-candidate-dir>

# catalog-clean-candidate (8 slots)
python3 verify_multi_group_batch2_8_patch.py --repo catalog --phase preimage --target-dir <catalog-clean-candidate-dir>
```

## 2. ドライラン（`git apply --check`）

```bash
# build-clean-candidate
git -C <build-clean-candidate-dir> apply --check <bundle-dir>/patches/build-clean-candidate-multi-group-b2-2-slots.patch

# catalog-clean-candidate
git -C <catalog-clean-candidate-dir> apply --check <bundle-dir>/patches/catalog-clean-candidate-multi-group-b2-8-slots.patch
```

## 3. W2候補適用（オーナー承認・切替時のみ）

```bash
git -C <build-clean-candidate-dir> apply <bundle-dir>/patches/build-clean-candidate-multi-group-b2-2-slots.patch
git -C <catalog-clean-candidate-dir> apply <bundle-dir>/patches/catalog-clean-candidate-multi-group-b2-8-slots.patch
```

## 4. 適用後検証（postimage SHA-256 / bytes / nullトークン / `mailto:` 0件）

```bash
python3 verify_multi_group_batch2_8_patch.py --repo build --phase postapply --target-dir <build-clean-candidate-dir>
python3 verify_multi_group_batch2_8_patch.py --repo catalog --phase postapply --target-dir <catalog-clean-candidate-dir>
```

確認観点:
- `#71` `catalog:CHANGELOG.md` および `#72` `catalog:CHANGELOG_ja.md` が `#1460` の cross-repo 絶対URL調整済み版と SHA-256 / bytes 完全一致すること。
- その他8書込枠が `#1453` 版と SHA-256 / bytes 完全一致すること。
- 全10書込枠に `mailto:` が存在しないこと。
- 本バッチ9トークン（`{{CLI_RELEASE_TAG}}`, `{{CLI_RELEASE_VERSION}}`, `{{CLI_VERSION}}`, `{{EXIT_CODE_SPEC_URL}}`, `{{JSON_SCHEMA_URL}}`, `{{RELEASE_DATE}}`, `{{RELEASE_TAG}}`, `{{REVIEW_DATE}}`, `{{SIGNED_FEED_ENDPOINT_URL}}`）がそのまま残り、捏造値が入っていないこと。

## 5. 切り戻し手順（Rollback）

全10書込枠が新規作成（`create`）のため、`git apply -R` で完全に `ABSENT` 状態へ復元できます。

```bash
git -C <build-clean-candidate-dir> apply -R --check <bundle-dir>/patches/build-clean-candidate-multi-group-b2-2-slots.patch
git -C <build-clean-candidate-dir> apply -R <bundle-dir>/patches/build-clean-candidate-multi-group-b2-2-slots.patch

git -C <catalog-clean-candidate-dir> apply -R --check <bundle-dir>/patches/catalog-clean-candidate-multi-group-b2-8-slots.patch
git -C <catalog-clean-candidate-dir> apply -R <bundle-dir>/patches/catalog-clean-candidate-multi-group-b2-8-slots.patch
```

復元後に再度 `--phase preimage` を実行し、`PASS` を確認します。
