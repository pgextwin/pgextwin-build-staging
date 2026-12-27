# 公開ドキュメント68文書・84配置 EN・JAリンク／表示確認 ランブック（v1）

- **生成時刻**: `2026-12-27T23:01:11+09:00`
- **進捗分子**: 第5手「公開ドキュメントclean本適用」内訳『EN・JAリンク／表示確認 直接入力』 **`0/1 → 1/1`件**
- **基準**: `#1462` 最終manifest（HEAD `b5bd4522`、68文書・84配置・適用順1〜84）および `#1460` クロスリポリンク調整（28/28箇所）
- **現状維持**: `ready実測 14/68`・`見込み 20/68`・`clean本適用 0/68`（実適用・前倒し切替なし）

## 1. 表示確認対象84配置の内訳

| 表示面 | リポジトリ | 配置数 | 内容 |
| --- | --- | ---: | --- |
| GitHub Markdown（build） | `pgextwin/build-clean-candidate` | **24** | README・CONTRIBUTING・SECURITY・SUPPORT・CHANGELOG・CODE_OF_CONDUCT・DEPRECATION・VERSIONING・Release Notes・PR/Issueテンプレート（各EN/JA） |
| GitHub Markdown（catalog） | `pgextwin/catalog-clean-candidate` | **16** | CHANGELOG・CODE_OF_CONDUCT・DEPRECATION・VERSIONING（以上8配置は `#1460` クロスリポ絶対URL調整済）・PR/Issueテンプレート（各EN/JA） |
| カタログWebサイト文書ページ | `pgextwin/catalog-clean-candidate` | **44** | `site/{en,ja}/docs/*.md`（22テーマ×EN/JA、`index.md`・`terms.md`・`troubleshooting.md`・`privacy.md` 等すべて） |
| **合計** | **2リポジトリ** | **84** | **68文書・34テーマ（EN/JA完全対訳）** |

## 2. 本適用後の機械検証実行コマンド

clean `build` / `catalog` への一括本適用（18種すべての実測値投入後）に、以下1コマンドで全84配置を一括機械検証します。

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/clean-docs-68-en-ja-link-display-verification-direct-input-v1/verify_clean_docs_68_en_ja_links_and_display.py \
  --build-dir /path/to/clean-build-checkout \
  --catalog-dir /path/to/clean-catalog-checkout
```

## 3. 合否基準（全項目PASSで合格）

1. **84配置全件存在**: `build` 24配置 + `catalog` 60配置が所定パスに配置されていること。
2. **残存 `null` トークン 0件**: 18種すべてのトークンが実測値へ置換され、全84配置で `{{` / `}}` が **0件** であること。
3. **個人メール非公開**: 全84配置で `@` および `mailto:` が **0件** であること。
4. **EN/JA対訳リンク相互到達**: 全34テーマ・全84配置で同一リポ内の対訳ファイルへ相対リンクで相互到達すること。
5. **相対リンク切れ 0件**: 全84配置の相対リンクが対象リポ内の実在ファイルへ到達すること。
6. **クロスリポ絶対URL一致**: catalog側 `shared-2repo` 8配置の計 **28箇所** の `https://github.com/pgextwin/build/blob/main/...` が `build` 側実在パスと一致すること。
7. **表示構造整合**: 全84配置でH1見出しが存在し、コードブロック（```` ``` ````）の開閉が整合していること。

## 4. 中止・切り戻し条件

- 上記合否基準のうち **1項目・1配置でもFAIL** となった場合は公開・マージを即時中止する。
- 一括切替単位で全84配置を原状復帰する（`overwrite` 2配置は `git checkout -- <path>`、`create` 82配置は `git rm -f <path>`、未マージ作業ブランチは破棄）。
