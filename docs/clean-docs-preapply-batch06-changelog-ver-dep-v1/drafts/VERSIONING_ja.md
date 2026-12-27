# バージョニング方針（Versioning Policy）— pgextwin

- 言語: [English](VERSIONING_en.md) | 日本語
- 状態: 適用前整備済みドラフト（Phase B `0/2`・未公開。初回 CLI バージョンタグ `{{CLI_VERSION}}` は未確定）
- 出典ドラフト: `pgextwin/pgextwin-build-staging` PR `#1324`（`docs/clean-2repo-changelog-versioning-deprecation-pack-v1/drafts/VERSIONING_ja.md`）

## 1. CLI のバージョニング（`pgextwin.exe`）

- 単体 Windows CLI はセマンティックバージョニング（`MAJOR.MINOR.PATCH`）を採用し、`cli-v<MAJOR>.<MINOR>.<PATCH>` 形式でタグ付けします（初回公開タグ `{{CLI_VERSION}}` は Phase B 公開切替前は未確定）。
- **MAJOR**: `tools/registry-v1/README.md` に定める CLI サブコマンド（`pgextwin list`、`pgextwin download`、`pgextwin verify`、`pgextwin --version`、`pgextwin COMMAND --help`）、オプション、`--json` 出力スキーマ、または終了コードの非互換変更。
- **MINOR**: 既存の CLI 1.0 契約を維持した後方互換なフィルタ・オプション・任意 `--json` フィールドの追加。
- **PATCH**: CLI 契約を変えない不具合修正・検証強化・ドキュメント更新。

## 2. 拡張パッケージ（`pgextwin/build-clean-candidate`）

- 各拡張パッケージは上流の版・タグをそのまま保持し、単一の PostgreSQL メジャーバージョン（`15` / `16` / `17` / `18` / `19`）および対象アーキテクチャ（CLI 1.0 契約上 `x64` / `x86`、現行ビルド対象は Windows x64 中心）へ明示的に紐づけます。
- 同一の上流版・PostgreSQL メジャーに対する再ビルドは、公開済みアーカイブの無断上書きではなく、パッケージメタデータ・SHA-256 ダイジェスト・リリース来歴によって区別します。

## 3. 署名付きカタログフィードスキーマ（`pgextwin.catalog.feed/v1`）

- 現在の検証済みカタログフィード形式は `pgextwin.catalog.feed/v1` であり、対象 origin（`central` / `external` / `standalone`）および category（`extensions` / `spatial` / `tools` / `drivers`）を扱います。
- 必須フィールドや署名検証証明に非互換変更が生じる場合のみフィードスキーマ版を更新し、既存の CLI バージョンが非互換フィードを安全に検知できるようにします。

## 4. 関連文書

- 対訳: [Versioning Policy (EN)](VERSIONING_en.md)
- 関連ライフサイクル文書: [変更履歴](CHANGELOG_ja.md) | [非推奨・サポート終了方針](DEPRECATION_ja.md)
- 関連必須文書: `docs-hub-ja.md`（Docs Hub） | `README_ja.md` | `RELEASE_NOTES_ja.md` | `CONTRIBUTING_ja.md` | `SECURITY_ja.md` | `SUPPORT_ja.md` | `terms-ja.md`
