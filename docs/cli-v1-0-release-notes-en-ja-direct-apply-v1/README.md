# CLI 1.0 リリースノート EN/JA 最終清書・直接適用入力パック

- **重複確認結果**: `pgextwin/pgextwin-build-staging` の open PR に同等物なし。既存 `pgextwin/catalog:docs/releases/cli-v1.0.0.md` を点検したところ、**63拡張・296枠の収録範囲**、**`install` コマンドの CLI 1.1 分離方針**、および **検証用メタデータ（`{{CLI_SHA256}}`・`{{SIGNED_CATALOG_SHA256}}`・`{{RELEASE_DATE}}`）** が未記載であったため、これらを補完・最終清書した直接適用入力パックを作成しました。
- **整合事実**: 公開済み真正 registry/feed（`pgextwin.catalog.feed/v1`、`https://pgextwin.github.io/catalog/feed/v1/current.json`）、63 拡張・296 枠（PostgreSQL 15〜19、`pgextwin/build`）、CLI 1.0 契約（`list` / `download` / `verify` / `--version` / `COMMAND --help`、`install` は CLI 1.1 へ分離）。
- **未確定値の非捏造**: `{{RELEASE_DATE}}`・`{{CLI_SHA256}}`・`{{SIGNED_CATALOG_SHA256}}` はプレースホルダのまま明示保持。
- **分子への効果**: CLI 1.0 リリースノート直接適用入力 **0/1 → 1/1**（実 Release 作成・公開・マージ・署名・SEO 実登録・上流送信は未実施）。

## 収録ファイル（計 6 ファイル）

- `files/catalog/docs/releases/cli-v1.0.0.md`: `pgextwin/catalog:docs/releases/cli-v1.0.0.md` 差し替えおよび GitHub Release 本文兼用（EN/JA 統合版）
- `files/release-body-en.md` / `files/release-body-ja.md`: EN / JA 単体版
- `cli-v1.0-release-notes-direct-apply-manifest.json` / `test_cli_v1_0_release_notes_pack.py` / `README.md`
