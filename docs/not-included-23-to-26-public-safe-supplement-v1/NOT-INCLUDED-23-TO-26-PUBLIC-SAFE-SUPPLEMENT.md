# 非収録ページ表示 残り6件補完（公開可能フィールド切り出し: 23/29 → 26/29）

- **オーナー承認**: 2026-12-26 09:06 JST（残り6件を公開可能な形：`id`・表示名・理由・最終確認日・公式リンク等のみで切り出して補完することを承認。私的マスタのそのまま転記・捏造は禁止）
- **到達件数**: **26 / 29 件（+3件: `pg_stat_kcache`, `documentdb`, `periods`）**
- **残件**: **3 / 29 件**（GitHub上に元台帳実体がないため捏造せず不足入力として明記）
- **ガバナンス**: ドラフトPRのみ（`formalBindingCount=0`、正式収録・公開・署名・マージなし）

## 1. 重複確認結果
- 既存PR `#610`（私的マスタ保護メタ）・`#623`（29件検証器）・`#627`（16件差分分析）・`#679`（13→19件）・`#681`（19→23件、`site/data/not-included.json`）・`#728`（残り6件HOLDパック）およびリモートブランチを確認。
- 本PRは独立ディレクトリ `docs/not-included-23-to-26-public-safe-supplement-v1/` と新規ブランチ `rehearsal/not-included-23-to-26-public-safe-supplement-v1` を使用し、既存PRとのファイル競合・重複は **0件**。

## 2. `pg_stat_kcache` の扱い確定と新規補完3件（23/29 → 26/29）
`pgextwin/private-prep`（`main`）および PR `#610` で非収録／中央対象外が明示されている3件について、私的メモ・内部Run ID・私的ハッシュを一切含まない公開可能フィールドのみを切り出し、公式URLの HTTP 200 疎通を確認しました。

| # | id | 分類 (`targetTierId`) | 公式URL (HTTP実測) | lastReviewed | 確定内容（公開可能要約） |
|---|---|---|---|---|---|
| 24 | `pg_stat_kcache` | `not-included-pending-windows-or-scope-review` | [REL2_3_2](https://github.com/powa-team/pg_stat_kcache/releases/tag/REL2_3_2) (200) | `2026-12-26` | **中央63配布対象外（`kcacheNotCentral=true`）を確定**。WindowsではCPU計測のみでディスクI/O統計がNULLとなる制約および製品梱包・通知未承認のため非収録ページへ収録。 |
| 25 | `documentdb` | `not-included-pending-windows-or-scope-review` | [Prebuilt Packages Guide](https://github.com/documentdb/docs/blob/8fb7fdaffb37c4f5e4c8ba670bd2a05323a92ec5/getting-started/prebuilt-packages.md) (200) | `2026-12-26` | 上流公式配布はLinux／コンテナ（DocumentDB Local）向けであり、Windowsネイティブ拡張ビルドおよび複数依存（libbson・PCRE2・Intel Decimal・RUM等）の通知審査未完了のため既存非収録を維持。 |
| 26 | `periods` | `not-included-pending-windows-or-scope-review` | [v1.2.3](https://github.com/xocolatl/periods/tree/f27cd729e5b6fd562464da2cc4778eb630dff6ba) (200) | `2026-12-26` | 上流v1.2.3の互換記載はPG15までであり、PG18以降は標準の期間キー／外部キーが導入済み。対象PG範囲・Windows採用要件が保留中のため既存非収録を維持。 |

## 3. オフライン検証結果
- `pgextwin/catalog` `build_pages.validate_not_included_config(not-included-26.json)`: **PASS**（`schemaVersion=1`）
- `pgextwin/catalog` `sync_not_included_readme.validate_against_catalog`: **PASS**（エラー0件）
- `pgextwin/catalog` `build_pages.render_not_included_section`（EN / JA）: **PASS**（新規3件の表示名・公式URL・理由の描画確認）
- PR `#623` `validate-not-included-29.py`: **26/29件**認識（新規3件は全項目PASS、公式URLエラー0件、残不足3件）
- 私的情報漏洩チェック（Run ID / `fixedBaseRowSHA256` / `OWNER_PRIVATE` / `private-prep` / 元台帳ハッシュ）: **PASS（0件）**

## 4. 残り3件（26/29 → 29/29）の不足入力と供給可否
- **`SUP-NOT-INCLUDED-1`（Muse供給不可・Owner供給必須）**: 残り3件（27〜29件目）の `id` と公開可能理由。
  - 根拠: `pgextwin/private-prep` の `ledger/approval-register.json` には `counts.notIncluded=29` および元台帳ピン `sourceRawDocumentPins.nonincluded`（`9cad39bc0e4934ea98557b86870722e9d682d15ffa9417d7792363ac65f63c36`）が記載されているが、元台帳実体および PR `#610` の私的マスタ（`bbcb6e440e...`）は `OWNER_PRIVATE_EVIDENCE_STORE` にのみ保管されており GitHub 上に存在しない。`approval-register.json` の残り41件の `approval_pending` 行には非収録フラグがないため、捏造禁止原則に従い推測特定を行っていない。
- **`SUP-NOT-INCLUDED-2`（Muse供給可能）**: Owner から残り3件の `id` が提示された後の公式HTTPS URL疎通確認・`lastReviewed` 付与・`not-included.json` 統合・`build_pages` / `sync_not_included_readme` / `test_not_included` パリティ検証。
