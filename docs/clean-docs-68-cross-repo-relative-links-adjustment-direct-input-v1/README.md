# 公開ドキュメント68文書 クロスリポ相対リンク調整 直接入力束（v1）

- **対象**: 全68文書・84書込配置（`#1455` + `#1456`）のうち、`pgextwin/catalog-clean-candidate` へ配置される `shared-2repo` 8ファイル内のクロスリポ相対リンク実測全件 **28/28箇所**。
- **方式**: `build-clean-candidate` 配置版は元の相対リンクで正常解決するため無変更とし、`catalog-clean-candidate` 配置版8ファイルのみ `https://github.com/pgextwin/build/blob/main/...` へ絶対URL化した直接入力ファイルを収録。
- **現状維持**: `ready実測 14/68`・`ready見込み 20/68`・`clean本適用 0/68`。残存 `null` トークン（8ファイル内4種・全68文書18種）はすべて `null` 維持・捏造ゼロ。

## 試験実行
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/clean-docs-68-cross-repo-relative-links-adjustment-direct-input-v1/test_cross_repo_links_adjustment_direct_input.py
```
