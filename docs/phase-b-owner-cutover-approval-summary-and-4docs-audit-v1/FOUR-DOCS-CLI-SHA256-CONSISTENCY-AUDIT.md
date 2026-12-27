# CLI_SHA256 確定で即適用できる4文書 最終文面整合確認レポート

- **担当**: Muse
- **照合元ドラフト**: `pgextwin/pgextwin-build-staging` PR #1440（HEAD `a93dca01ba08c83f4aba55a9c1fb725b72d0f7a9`）
- **対象件数**: **4文書**（website-copy EN/JA、install EN/JA）
- **判定**: **4/4 件 PASS**（重複 0・欠落 0・個人メール 0・候補値の誤混入 0）

## 1. 文書別照合結果

| # | 配置先パス（catalog-clean-candidate） | 出典 SHA-256 | 行数 | 検出プレースホルダ | 差し替え行 | 整合判定 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `docs/website/website-copy-en.md` | `0a2c6d309db6c6107e216d61263407aec7d02b383279738345a3b7e16da5d1cf` | 25 | `{{CLI_RELEASE_TAG}}`, `{{CLI_EXE_URL}}`, `{{CLI_SHA256}}` | L15 | PASS |
| 2 | `docs/website/website-copy-ja.md` | `58151c133620760dc638280960d43deb2ac405c746bc14870f7b354201991714` | 25 | `{{CLI_RELEASE_TAG}}`, `{{CLI_EXE_URL}}`, `{{CLI_SHA256}}` | L15 | PASS |
| 3 | `site/en/docs/install.md` | `c1db4819de956e52f9ac9d00c3c13f3ba81e3177ebfae3874a58f9f151836fd6` | 57 | `{{CLI_RELEASE_TAG}}`, `{{CLI_EXE_URL}}`, `{{CLI_SHA256}}` | L9 | PASS |
| 4 | `site/ja/docs/install.md` | `1203d9c1eb00a44af4851a6c541b50f1551e35ac2b8a8cfa3ce2d350d09e078c` | 57 | `{{CLI_RELEASE_TAG}}`, `{{CLI_EXE_URL}}`, `{{CLI_SHA256}}` | L9 | PASS |

## 2. 整合確認チェック項目（全項目 PASS）

1. **EN/JA 構造・見出し対称性**: `website-copy` EN/JA は各5見出し・25行、`install` EN/JA は各7見出し・57行で完全対称。
2. **CLI 仕様・コマンド表記一致**: `pgextwin.catalog.feed/v1`、PostgreSQL `15`〜`19`、`pgextwin list` / `download` / `verify` / `--version` / `--help`、`--output DIR`、予約デバイス名回避、非侵襲方針（本体・サービス・レジストリ・外部設定・`PGEXTWIN_*` 非変更）が全4文書で一致。
3. **非収録29件セクション保護ルール**: `website-copy-en.md` / `website-copy-ja.md` の双方に「非収録29件の検証済み本文を改変せず直下に維持する」接続ルールが明記されている。
4. **連絡ポリシー・個人メール非公開**: 4文書すべてでメールアドレス 0件・`mailto:` 0件。GitHub Discussions と GitHub Private Vulnerability Reporting（7日以内ベストエフォート）へ統一誘導。
5. **候補 SHA-256 と正式 Release 値の分離**:
   - 候補 `pgextwin.exe` 実測 SHA-256（Run `52164260529`, HEAD `9db2ef3`）: `ff25d23ee9c50babd55fe0d0e7708d4ae5368eaf77bb98711e65914764dd0863`（**候補値であり正式 Release 値ではない**）
   - 4文書内には候補値を混入させず、`{{CLI_RELEASE_TAG}}` / `{{CLI_EXE_URL}}` / `{{CLI_SHA256}}` の3トークンを未投入のまま維持。正式 Release 確定値が得られた時点で4文書の該当行（L15 / L9）を機械置換すれば即適用できる。
