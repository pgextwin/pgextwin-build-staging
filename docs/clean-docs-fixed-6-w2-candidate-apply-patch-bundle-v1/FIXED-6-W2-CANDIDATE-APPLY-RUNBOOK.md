# 公開ドキュメント 固定値6文書（10書込枠）W2候補適用パッチ束 Runbook

- **基準PR**: `#1439`（固定値6文書改訂ドラフト束、`c66bbec1c3dd`）、`#1460`（クロスリポリンク調整、`2cd4c79728e9` — catalog側4配置に反映）、`#1462`（68文書・84配置最終manifest、`b5bd45224960`）、`#1466`（EN/JAリンク・表示確認直接入力、`ad0d6966cb4d`）、`#1470`（ready14 patch束形式、`574b0f336757`）
- **進捗分子**:
  - 固定値6文書 W2候補適用パッチ 直接入力: **`0/6 → 6/6`文書（`10/10`書込枠）ready**
  - ready 直接入力累計（`#1470` + 本束）: **`20/68`文書（`26/84`書込枠）ready**
  - clean本適用実績: **`0/68`文書維持** ／ ready実測 **`14/68`**・見込み **`20/68`** 維持（水増しなし）

## 1. 対象パッチファイルと基準HEAD

| 対象リポジトリ | 基準 `main` HEAD（read-only確認済） | 配置数 | 内訳 | パッチファイル | bytes | SHA-256 |
| --- | --- | ---: | --- | --- | ---: | --- |
| `pgextwin/build-clean-candidate` | `7c0402135dfc4930f88bd1c49566ca4c1f482d02` | 4 | create 4 / overwrite 0 | `patches/build-clean-candidate-fixed-6-4-slots.patch` | 10,578 | `156cb83d9013...` |
| `pgextwin/catalog-clean-candidate` | `b78fbc6174011f611ddfffd77baa3bff1e709b8a` | 6 | create 6 / overwrite 0 | `patches/catalog-clean-candidate-fixed-6-6-slots.patch` | 16,789 | `8636936b79ab...` |

※ 完全な64桁SHA-256は `fixed-6-w2-candidate-apply-patch-manifest.json` を参照。

## 2. 6文書・10書込枠一覧と Preimage（全件 `create` / `ABSENT`）

| 順 | docId | 対象リポジトリ | 配置パス | ソースPR | クロスリポリンク調整 | Preimage | Postimage bytes | Postimage SHA-256 |
| ---: | --- | --- | --- | --- | --- | --- | ---: | --- |
| 17 | `code-of-conduct-en` | `build-clean-candidate` | `CODE_OF_CONDUCT.md` | `#1439` | `false` | `ABSENT` (0B) | 2,140 | `6cb8aaa80c...` |
| 18 | `code-of-conduct-ja` | `build-clean-candidate` | `CODE_OF_CONDUCT_ja.md` | `#1439` | `false` | `ABSENT` (0B) | 2,479 | `f4d9fa20cc...` |
| 19 | `deprecation-en` | `build-clean-candidate` | `docs/DEPRECATION.md` | `#1439` | `false` | `ABSENT` (0B) | 2,418 | `aafdfa017a...` |
| 20 | `deprecation-ja` | `build-clean-candidate` | `docs/DEPRECATION_ja.md` | `#1439` | `false` | `ABSENT` (0B) | 2,795 | `a65997786f...` |
| 21 | `code-of-conduct-en` | `catalog-clean-candidate` | `CODE_OF_CONDUCT.md` | `#1460` | **`true`** | `ABSENT` (0B) | 2,184 | `c67cd55d45...` |
| 22 | `code-of-conduct-ja` | `catalog-clean-candidate` | `CODE_OF_CONDUCT_ja.md` | `#1460` | **`true`** | `ABSENT` (0B) | 2,523 | `8b733bf193...` |
| 23 | `deprecation-en` | `catalog-clean-candidate` | `docs/DEPRECATION.md` | `#1460` | **`true`** | `ABSENT` (0B) | 2,639 | `e8af09c7d6...` |
| 24 | `deprecation-ja` | `catalog-clean-candidate` | `docs/DEPRECATION_ja.md` | `#1460` | **`true`** | `ABSENT` (0B) | 3,016 | `6e216bc1cb...` |
| 25 | `accessibility-en` | `catalog-clean-candidate` | `site/en/docs/accessibility.md` | `#1439` | `false` | `ABSENT` (0B) | 2,349 | `25f43b5ca1...` |
| 26 | `accessibility-ja` | `catalog-clean-candidate` | `site/ja/docs/accessibility.md` | `#1439` | `false` | `ABSENT` (0B) | 2,904 | `393fbf65bd...` |

## 3. 即時 `git apply --check`・適用後検証・切り戻し手順

```bash
# 1. Preimage照合 + git apply --check（読み取り専用）
python3 verify_fixed_6_w2_candidate_apply_patch.py \
  --build-repo "$BUILD_REPO" \
  --catalog-repo "$CATALOG_REPO"

# 2. 適用（オーナー承認・切替時のみ）
git -C "$BUILD_REPO" apply /path/to/patches/build-clean-candidate-fixed-6-4-slots.patch
git -C "$CATALOG_REPO" apply /path/to/patches/catalog-clean-candidate-fixed-6-6-slots.patch

# 3. 適用後検証
python3 verify_fixed_6_w2_candidate_apply_patch.py \
  --build-repo "$BUILD_REPO" \
  --catalog-repo "$CATALOG_REPO" \
  --verify-post-apply

# 4. 切り戻し（一括逆適用）
git -C "$BUILD_REPO" apply -R /path/to/patches/build-clean-candidate-fixed-6-4-slots.patch
git -C "$CATALOG_REPO" apply -R /path/to/patches/catalog-clean-candidate-fixed-6-6-slots.patch
```

## 4. 残存 `null` トークン維持・非重複・禁止事項
- 固定値6文書（10書込枠）内の未解決 `{{...}}` トークンは **`0件`**、`mailto:` は **`0件`**（個人メールは非公開・Discussions/PVR集約）。
- 公開ドキュメント68文書全体の残存 `null` トークン **18件**（`cli_1_0_release` 7・`signed_feed_v1` 2・`dates_and_policy` 3・`phase_b_endpoints` 3・`github_features` 2・`contact_emails_and_ga` 1）はすべて `null` 維持（捏造なし）。
- dot担当（CLI 1.0・署名フィード・切替前点検 `#1458`/`#1459`/`#1461`/`#1463`/`#1464`/`#1465`/`#1467`/`#1471`/`#1472`/`#1473` 等）とは非重複。
- 実適用・マージ・正式収録・公開・署名・dispatch・リポ操作・上流送信・外部登録・機能有効化・SEO/告知前倒しは未実施。
