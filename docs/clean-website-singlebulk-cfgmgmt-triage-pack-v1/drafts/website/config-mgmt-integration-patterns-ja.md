# 構成管理ツール（Ansible / DSC / Chef / Puppet）との冪等連携ガイド

最終更新日: {{LAST_UPDATED_DATE}}

構成管理ツールは Windows ホストへ同じ状態を繰り返し収束させます。`pgextwin download` は常に新規の `--output DIR` を要求するため、毎回の収束処理で無条件に `download` を呼ぶと2回目以降で失敗します。本ガイドでは冪等（べきとう）性を保つ設計パターンを解説します。

## 冪等ガードパターンの基本

承認済みバンドルごとに一意な ASCII フォルダ名（例: `C:\pgextwin-bundles\pg17-x64-rel01`）を割り当て、`pgextwin verify DIR` をガード条件として使用します。

1. **事前チェック**: `C:\pgextwin-bundles\pg17-x64-rel01` が既に存在し、`pgextwin verify C:\pgextwin-bundles\pg17-x64-rel01 --json` が正常終了するか確認する。
2. **未配置時のみ収束**: フォルダが存在しない場合のみ、社内アーティファクト保管庫から事前検証済みバンドルを複製する（フリート統一にはこちらを推奨）、または取得ノード上で `pgextwin download` を実行する。
3. **事後検証**: 複製または取得の直後に必ず `pgextwin verify C:\pgextwin-bundles\pg17-x64-rel01` を実行し、完了レシートおよび署名付きフィード証跡（`pgextwin.catalog.feed/v1`）の整合性を確認する。

```powershell
if (Test-Path C:\pgextwin-bundles\pg17-x64-rel01) {
    pgextwin verify C:\pgextwin-bundles\pg17-x64-rel01 --json
} else {
    pgextwin download --all --origin central --pg 17 --arch x64 --output C:\pgextwin-bundles\pg17-x64-rel01 --json
    pgextwin verify C:\pgextwin-bundles\pg17-x64-rel01 --json
}
```

## 収束実行時の構成ドリフトを防ぐポイント

- 毎回の実行で既存フォルダを削除して再ダウンロードせず、新しい承認済みバンドルへ更新するときのみフォルダ識別子（例: `pg17-x64-rel02`）を切り替えてください。
- `pgextwin` の役割はステージングと検証に限定し、PostgreSQL サービス再起動や `CREATE EXTENSION` の実行は別のメンテナンス用プレイブックで管理してください。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
