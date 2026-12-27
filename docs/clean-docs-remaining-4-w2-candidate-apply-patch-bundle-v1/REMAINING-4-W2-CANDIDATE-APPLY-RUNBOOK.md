# 公開ドキュメント残り4文書（4書込枠）W2候補適用パッチ Runbook

- **基準PR**: `#1432`（`github_features`解消入力）, `#1434`（`dates_and_policy`解消入力）, `#1456`（不足4文書改訂ドラフト、`890f881e`）, `#1462`（最終apply-manifest、`b5bd4522`）, `#1466`（EN/JA表示確認、`ad0d6966`）
- **対象リポ・検証済みBASE HEAD**:
  - `pgextwin/build-clean-candidate` (`main`): `7c0402135dfc4930f88bd1c49566ca4c1f482d02`（**0書込枠** ※先行パッチ束で全枠完了済み）
  - `pgextwin/catalog-clean-candidate` (`main`): `b78fbc6174011f611ddfffd77baa3bff1e709b8a`（**4書込枠**: `terms` EN/JA、`troubleshooting` EN/JA）
- **非重複確認**: `deprecation` EN/JA（`dates_and_policy`）は固定値6文書パッチ束 `#1478`（4書込枠）に収録済みのため本束には含めません。本束により公開ドキュメント候補適用パッチ直接入力は **`64/68 → 68/68`文書（100%）**・**`80/84 → 84/84`書込枠（100%）** となります。clean本適用は **`0/68`文書維持**、ready実測は **`14/68`文書維持**。
- **未確定トークン**: 本バッチ2種（`{{DISCUSSIONS_URL}}`, `{{EFFECTIVE_DATE}}`）および全68文書台帳18種はすべて **`null`（`UNINJECTED_NULL`）維持**。

> 本束は W2 候補適用の**直接入力（patch束）**であり、実適用・マージ・正式収録・公開・署名・dispatch・リポ操作・上流送信・外部登録・機能有効化は含みません。

## 1. 事前点検（preimage照合）

```bash
python3 verify_remaining_4_patch.py --repo catalog --phase preimage --target-dir <catalog-clean-candidate-dir>
```

対象4書込枠がすべて `ABSENT`（0 bytes）であることを確認します。

## 2. ドライラン（`git apply --check`）

```bash
git -C <catalog-clean-candidate-dir> apply --check <bundle-dir>/patches/catalog-clean-candidate-remaining-4-slots.patch
```

## 3. W2候補適用（オーナー承認・切替時のみ）

```bash
git -C <catalog-clean-candidate-dir> apply <bundle-dir>/patches/catalog-clean-candidate-remaining-4-slots.patch
```

## 4. 適用後検証（postimage SHA-256 / bytes / nullトークン / `mailto:` 0件）

```bash
python3 verify_remaining_4_patch.py --repo catalog --phase postapply --target-dir <catalog-clean-candidate-dir>
```

確認観点:
- 全4書込枠が `#1456` 改訂ドラフトと SHA-256 / bytes 完全一致すること。
- 全4書込枠に個人メール（`mailto:`）が存在しないこと。
- `terms` EN/JA には `{{EFFECTIVE_DATE}}`、`troubleshooting` EN/JA には `{{DISCUSSIONS_URL}}` のみが未確定 `null` トークンとして残り、捏造値が入っていないこと。

## 5. 切り戻し手順（Rollback）

全4書込枠が新規作成（`create`）のため、`git apply -R` で完全に `ABSENT` 状態へ復元できます。

```bash
git -C <catalog-clean-candidate-dir> apply -R --check <bundle-dir>/patches/catalog-clean-candidate-remaining-4-slots.patch
git -C <catalog-clean-candidate-dir> apply -R <bundle-dir>/patches/catalog-clean-candidate-remaining-4-slots.patch
```

復元後に再度 `--phase preimage` を実行し、`PASS` を確認します。
