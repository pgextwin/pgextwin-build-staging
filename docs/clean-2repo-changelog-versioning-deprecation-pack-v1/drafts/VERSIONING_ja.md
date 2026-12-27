# バージョニング方針（Versioning Policy）— pgextwin

[English](VERSIONING_en.md)

## 1. CLI のバージョニング（`pgextwin.exe`）
- Windows x64 単体 CLI はセマンティックバージョニング（`MAJOR.MINOR.PATCH`）を採用し、`cli-v<MAJOR>.<MINOR>.<PATCH>` 形式でタグ付けします（`1.0` 系列・初版 `{{CLI_VERSION}}`）。
- **MAJOR**: `tools/registry-v1/README.md` に定める CLI オプション・JSON 出力スキーマ・終了コードの非互換変更。
- **MINOR**: 後方互換性を維持したコマンド・フィルタ・任意 JSON フィールドの追加。
- **PATCH**: CLI 契約を壊さない不具合修正・検証強化・文書更新。

## 2. 拡張パッケージ（`pgextwin/build`）
- 各拡張パッケージは上流の版・タグをそのまま保持し、Windows x64 の単一 PostgreSQL メジャーバージョン（`15` / `16` / `17` / `18` / `19`）に明示的に紐づけます。
- 同一の上流版・PostgreSQL メジャーに対する再ビルドは、公開済みアーカイブの上書きではなく、パッケージメタデータ・SHA-256・リリース来歴によって区別します。

## 3. 署名付きカタログフィードスキーマ
- 必須フィールドや検証証明に非互換変更が生じる場合のみスキーマ版を更新し、既存の CLI が非互換フィードを安全に検知できるようにします。
