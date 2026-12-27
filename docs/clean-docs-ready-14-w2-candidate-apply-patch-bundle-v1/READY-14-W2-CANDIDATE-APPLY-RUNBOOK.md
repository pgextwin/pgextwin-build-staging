# 公開ドキュメント ready14文書（16配置）W2候補適用パッチ束 Runbook

- **基準PR**: `#1462`（最終manifest、`b5bd45224960`）、`#1466`（EN/JAリンク・表示確認直接入力、`ad0d6966cb4d`）、`#1415`（確定14文書束、`23fcd6a9c112`）
- **進捗分子**:
  - ready14 W2候補適用 直接入力: **`0/14 → 14/14`文書（`16/16`配置）ready**
  - clean本適用実績: **`0/68`文書維持**（本束は直接入力であり、実適用は未実施）
  - ready実測: **`14/68`文書維持** ／ ready見込み（固定値6文書反映後）: **`20/68`文書維持**
- **nullトークン維持**:
  - 本束のready14（16配置）内は未解決トークン **`0件`**・`mailto:` **`0件`**。
  - 公開ドキュメント68文書全体の残存 `null` トークン **18件**（残り54文書側）はすべて `null` のまま維持し、捏造なし。

## 1. 対象パッチファイルと基準HEAD

| 対象リポジトリ | 基準 `main` HEAD（read-only確認済） | 配置数 | 内訳 | パッチファイル | bytes | SHA-256 |
| --- | --- | ---: | --- | --- | ---: | --- |
| `pgextwin/build-clean-candidate` | `7c0402135dfc4930f88bd1c49566ca4c1f482d02` | 6 | create 4 / overwrite 2 | `patches/build-clean-candidate-ready-14-6-slots.patch` | 19,329 | `99c98a14b88a365c9ef2bb8545f4ef75fc30a583dad7a58a5887db49594c4fa3` |
| `pgextwin/catalog-clean-candidate` | `b78fbc6174011f611ddfffd77baa3bff1e709b8a` | 10 | create 10 / overwrite 0 | `patches/catalog-clean-candidate-ready-14-10-slots.patch` | 32,525 | `4a5438ff8e755035615ec13ce8bc95685d28422dc6b08498c3981db71be7b3bc` |

## 2. 14文書・16配置一覧と Preimage（SHA-256・bytes）

| 順 | docId | 対象リポジトリ | 配置パス | 種別 | Preimage状態 | Preimage bytes | Preimage SHA-256 | Postimage bytes | Postimage SHA-256 |
| ---: | --- | --- | --- | --- | --- | ---: | --- | ---: | --- |
| 1 | `pr-template-en` | `build-clean-candidate` | `.github/PULL_REQUEST_TEMPLATE.md` | `create` | `ABSENT` | 0 | `null` | 1,903 | `2e48ae8db7be...` |
| 2 | `pr-template-ja` | `build-clean-candidate` | `.github/PULL_REQUEST_TEMPLATE_ja.md` | `create` | `ABSENT` | 0 | `null` | 2,212 | `cf6053c7dbbc...` |
| 3 | `contributing-en` | `build-clean-candidate` | `CONTRIBUTING.md` | `create` | `ABSENT` | 0 | `null` | 2,851 | `e9f25c3e652b...` |
| 4 | `contributing-ja` | `build-clean-candidate` | `CONTRIBUTING_ja.md` | `create` | `ABSENT` | 0 | `null` | 3,383 | `c07f61c0ef73...` |
| 5 | `repository-readme-en` | `build-clean-candidate` | `README.md` | `overwrite` | `EXISTS` | 851 | `64698a66b9323f5d471aa52b3461d0e5b4e52bf5ef5899d5cb3e1f6f5885c1b8` | 2,769 | `0955d10042f4...` |
| 6 | `repository-readme-ja` | `build-clean-candidate` | `README_ja.md` | `overwrite` | `EXISTS` | 1,036 | `86248082ad5cf6a428b3b09c69ec1b55264f9df0ab59df1431377d5c2b4831a5` | 3,220 | `9c0f4d746d1f...` |
| 7 | `pr-template-en` | `catalog-clean-candidate` | `.github/PULL_REQUEST_TEMPLATE.md` | `create` | `ABSENT` | 0 | `null` | 1,903 | `2e48ae8db7be...` |
| 8 | `pr-template-ja` | `catalog-clean-candidate` | `.github/PULL_REQUEST_TEMPLATE_ja.md` | `create` | `ABSENT` | 0 | `null` | 2,212 | `cf6053c7dbbc...` |
| 9 | `concepts-en` | `catalog-clean-candidate` | `site/en/docs/concepts.md` | `create` | `ABSENT` | 0 | `null` | 3,042 | `553b182b7005...` |
| 10 | `faq-en` | `catalog-clean-candidate` | `site/en/docs/faq.md` | `create` | `ABSENT` | 0 | `null` | 2,940 | `0ca16dd00167...` |
| 11 | `upgrade-uninstall-en` | `catalog-clean-candidate` | `site/en/docs/upgrade-uninstall.md` | `create` | `ABSENT` | 0 | `null` | 3,330 | `fde9d9aa87aa...` |
| 12 | `verify-en` | `catalog-clean-candidate` | `site/en/docs/verify.md` | `create` | `ABSENT` | 0 | `null` | 2,420 | `79afddb1ba93...` |
| 13 | `concepts-ja` | `catalog-clean-candidate` | `site/ja/docs/concepts.md` | `create` | `ABSENT` | 0 | `null` | 3,786 | `2bf4f6e78f3c...` |
| 14 | `faq-ja` | `catalog-clean-candidate` | `site/ja/docs/faq.md` | `create` | `ABSENT` | 0 | `null` | 3,532 | `29cb94107af4...` |
| 15 | `upgrade-uninstall-ja` | `catalog-clean-candidate` | `site/ja/docs/upgrade-uninstall.md` | `create` | `ABSENT` | 0 | `null` | 4,151 | `54ade7962683...` |
| 16 | `verify-ja` | `catalog-clean-candidate` | `site/ja/docs/verify.md` | `create` | `ABSENT` | 0 | `null` | 3,032 | `4b25cb55bc63...` |

※ 全16配置の完全な64桁SHA-256およびgit blobハッシュは `ready-14-w2-candidate-apply-patch-manifest.json` に収録しています。

## 3. 即時 `git apply --check` 手順（読み取り専用・無変更）

clean候補ローカル作業コピー（`BUILD_REPO` / `CATALOG_REPO`）で以下を実行すると、無変更のまま適用可能性とPreimage一致を即時検証できます。

```bash
# 1. Preimage照合 + git apply --check 一括実行
python3 verify_ready_14_w2_candidate_apply_patch.py \
  --build-repo "$BUILD_REPO" \
  --catalog-repo "$CATALOG_REPO"

# 2. 単体 git apply --check（直接実行する場合）
git -C "$BUILD_REPO" apply --check \
  /path/to/patches/build-clean-candidate-ready-14-6-slots.patch

git -C "$CATALOG_REPO" apply --check \
  /path/to/patches/catalog-clean-candidate-ready-14-10-slots.patch
```

## 4. W2候補適用および適用後検証手順（オーナー承認・切替時のみ）

1. 両リポジトリの作業ツリーが clean かつ `main` HEAD が基準と一致していることを確認する。
2. パッチを適用する（まだ commit / push しない）:
   ```bash
   git -C "$BUILD_REPO" apply /path/to/patches/build-clean-candidate-ready-14-6-slots.patch
   git -C "$CATALOG_REPO" apply /path/to/patches/catalog-clean-candidate-ready-14-10-slots.patch
   ```
3. 適用後検証を実行し、全16配置のSHA-256・bytes・H1見出し・コードフェンス均衡・EN/JA相互相対リンク・`{{...}}` 0件・`mailto:` 0件を確認する:
   ```bash
   python3 verify_ready_14_w2_candidate_apply_patch.py \
     --build-repo "$BUILD_REPO" \
     --catalog-repo "$CATALOG_REPO" \
     --verify-post-apply
   ```
4. 併せて `#1466` のEN/JAリンク・表示確認チェックリスト（`build_github_markdown` 6配置、`catalog_github_markdown` 2配置、`catalog_website_docs_page` 8配置）を確認する。

## 5. 切り戻し手順

### 一括切り戻し（パッチ逆適用）
```bash
git -C "$BUILD_REPO" apply -R --check /path/to/patches/build-clean-candidate-ready-14-6-slots.patch
git -C "$BUILD_REPO" apply -R /path/to/patches/build-clean-candidate-ready-14-6-slots.patch

git -C "$CATALOG_REPO" apply -R --check /path/to/patches/catalog-clean-candidate-ready-14-10-slots.patch
git -C "$CATALOG_REPO" apply -R /path/to/patches/catalog-clean-candidate-ready-14-10-slots.patch
```

### スロット単位切り戻し（`#1462` 準拠）
- `overwrite` 2配置（`build-clean-candidate` の `README.md`, `README_ja.md`）: `git checkout -- README.md README_ja.md`
- `create` 14配置（build 4配置 + catalog 10配置）: 各対象パスに対して `git rm -f <path>`（未ステージ時は `rm -f <path>`）

## 6. 非重複・禁止事項
- 本束は Muse 担当の公開ドキュメント ready14（14文書・16配置）の W2候補適用パッチ束に限定し、dot 担当の CLI 1.0 統合・Windows fixture・切替前点検（`#1458`/`#1459`/`#1461`/`#1463`/`#1464`/`#1465`/`#1467` 等）と重複しません。
- 実適用・マージ・正式収録・公開・署名・workflow dispatch・リポジトリ操作・上流送信・外部登録・GitHub機能有効化は一切実施していません。
