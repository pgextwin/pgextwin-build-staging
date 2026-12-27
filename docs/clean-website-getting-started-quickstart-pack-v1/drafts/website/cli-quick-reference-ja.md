# CLI クイックリファレンス・初回チェックリスト

`pgextwin` CLI 1.0 コマンドの早見表と、初回配置前の確認チェックリストです。

## コマンド一覧

```powershell
pgextwin list [--query TEXT] [--origin ORIGIN] [--pg MAJOR|all] [--arch x64|x86|all] [--category CATEGORY] [--json]
pgextwin download NAME [--origin ORIGIN] [--pg MAJOR] [--arch x64|x86] [--output DIR] [--json]
pgextwin download --all --origin ORIGIN --pg MAJOR|all --arch x64|x86|all [--category CATEGORY] [--output DIR] [--json]
pgextwin verify DIR [--json]
pgextwin COMMAND --help
pgextwin --version
```

## オプション早見表

| オプション | 指定可能な値 | 補足 |
|---|---|---|
| `--origin` | `central` / `external` / `standalone` / `all` | `download --all` では明示指定が必須。 |
| `--category` | `extensions` / `spatial` / `tools` / `drivers` | `list` および `download --all` の任意フィルタ。 |
| `--pg` | `15`〜`19` / `all` | 単体 PG 紐づきパッケージの `download NAME` では数値指定が必須。`standalone` ツールは数値メジャー未指定時のみ対象。 |
| `--arch` | `x64` / `x86` / `all` | `download --all` では明示指定が必須。 |
| `--output DIR` | 新規フォルダ名 | 既存の親ディレクトリ配下に半角英数字・`-`・`_` のみで指定（Windows 予約デバイス名不可）。 |
| `--json` | フラグ | 自動化・CI 向けの JSON 形式出力。 |

## 初回チェックリスト

- [ ] `pgextwin --version` が想定リリース（`{{CLI_RELEASE_VERSION}}`）と一致することを確認した。
- [ ] `pgextwin download` 実行前に、対象 PostgreSQL メジャーバージョン（`15`〜`19`）とアーキテクチャ（`x64`/`x86`）を確認した。
- [ ] ASCII 命名規則を満たす新規の `--output DIR` フォルダ名を指定した。
- [ ] `pgextwin verify DIR`（アーキテクチャフィルタなしでフォルダ全体を検証）を実行し、検証成功を確認した。
- [ ] 手動配置の前にインストールガイド（`{{INSTALL_GUIDE_URL}}`）を確認した（`pgextwin` はインストール・アップグレード・アンインストールや DB 変更を行いません）。
