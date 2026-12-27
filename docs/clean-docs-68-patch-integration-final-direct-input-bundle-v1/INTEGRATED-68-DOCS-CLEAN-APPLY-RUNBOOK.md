# 公開ドキュメント68文書（84配置）パッチ統合・clean本適用 最終直接入力 Runbook

- **分子の進捗**: 68文書統合直接入力 **`0/1 → 1/1`件**（候補適用パッチ直接入力 **68/68文書・84/84配置** 統合完了、重複0・欠落0・配置先一意）。clean本適用は **`0/68`文書維持**、ready実測は **`14/68`文書維持**。
- **統合元パッチ束（全9束・非重複）**:
  - Phase 1 (`ready_14`, 16配置): `#1470`
  - Phase 2 (`fixed_6`, 10配置): `#1478`
  - Phase 3 (`cli_only_28`, 36配置): `#1480` (16), `#1483` (8), `#1484` (8), `#1486` (4)
  - Phase 4 (`multi_group_16`, 18配置): `#1487` (8), `#1489` (10)
  - Phase 5 (`remaining_4`, 4配置): `#1491`
- **基準manifest / 表示確認**: `#1462` (`b5bd4522`), `#1466` (`ad0d6966`)
- **対象リポ・検証済みBASE HEAD**:
  - `pgextwin/build-clean-candidate` (`main`): `7c0402135dfc4930f88bd1c49566ca4c1f482d02`（**24配置**: `create` 22 / `overwrite` 2）
  - `pgextwin/catalog-clean-candidate` (`main`): `b78fbc6174011f611ddfffd77baa3bff1e709b8a`（**60配置**: `create` 60 / `overwrite` 0）
- **未確定 `null` トークン**: **全18種** すべて `null`（`UNINJECTED_NULL`）維持・捏造なし。`mailto:` は全84配置で **0件**。

> 本束は W2 clean候補適用・clean本適用の**最終直接入力**であり、実適用・マージ・正式収録・公開・署名・dispatch・リポ操作・上流送信・外部登録・機能有効化は含みません。dot担当のCLI作業（`#1490` 等）とは非重複です。

## 1. 事前点検（preimage照合）

```bash
python3 verify_integrated_68_docs_patch.py --repo build --phase preimage --target-dir <build-clean-candidate-dir>
python3 verify_integrated_68_docs_patch.py --repo catalog --phase preimage --target-dir <catalog-clean-candidate-dir>
```

`build-clean-candidate` の既存2ファイル（`overwrite`対象）の SHA-256 / bytes 一致と、その他82配置の `ABSENT` を確認します。

## 2. ドライラン（`git apply --check`）

```bash
git -C <build-clean-candidate-dir> apply --check <bundle-dir>/patches/build-clean-candidate-all-24-slots-integrated.patch
git -C <catalog-clean-candidate-dir> apply --check <bundle-dir>/patches/catalog-clean-candidate-all-60-slots-integrated.patch
```

## 3. 一括適用（オーナー承認・切替時のみ）

```bash
git -C <build-clean-candidate-dir> apply <bundle-dir>/patches/build-clean-candidate-all-24-slots-integrated.patch
git -C <catalog-clean-candidate-dir> apply <bundle-dir>/patches/catalog-clean-candidate-all-60-slots-integrated.patch
```

## 4. 適用後検証（全84配置 postimage SHA-256 / bytes / 18 nullトークン / `mailto:` 0件）

```bash
python3 verify_integrated_68_docs_patch.py --repo build --phase postapply --target-dir <build-clean-candidate-dir>
python3 verify_integrated_68_docs_patch.py --repo catalog --phase postapply --target-dir <catalog-clean-candidate-dir>
```

## 5. 切り戻し手順（Rollback）

```bash
git -C <build-clean-candidate-dir> apply -R --check <bundle-dir>/patches/build-clean-candidate-all-24-slots-integrated.patch
git -C <build-clean-candidate-dir> apply -R <bundle-dir>/patches/build-clean-candidate-all-24-slots-integrated.patch

git -C <catalog-clean-candidate-dir> apply -R --check <bundle-dir>/patches/catalog-clean-candidate-all-60-slots-integrated.patch
git -C <catalog-clean-candidate-dir> apply -R <bundle-dir>/patches/catalog-clean-candidate-all-60-slots-integrated.patch
```

切り戻し後、`git status --porcelain` が空であること、および `--phase preimage` が両リポで `PASS` になることを確認します。
