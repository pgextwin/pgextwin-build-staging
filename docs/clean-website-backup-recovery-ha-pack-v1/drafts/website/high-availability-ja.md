# 高可用性ガイド（High Availability）

`pgextwin`（`{{CLI_RELEASE_VERSION}}`）で検証した拡張機能バイナリを用いて、Windows 版 PostgreSQL のプライマリ・スタンバイ構成間でバイナリ整合性を維持するための運用指針です。

> **動作境界:** `pgextwin` はローカルフォルダへのダウンロードと検証のみを行います。レプリケーション設定・フェイルオーバー制御・サービス再起動は管理者が実施します。

## 1. 単一の検証済みバンドルを全ノードへ配布する

1. クラスタの PostgreSQL メジャーバージョン（`15`〜`19`）およびアーキテクチャ（`x64`/`x86`）向けに単一の検証済み出力フォルダを作成します。
   ```powershell
   pgextwin download --all --origin central --pg 17 --arch x64 --output ha_pg17_x64
   pgextwin verify ha_pg17_x64 --json
   ```
2. 同じ `ha_pg17_x64` フォルダ（受領記録と署名付きフィード証明を含む）をプライマリおよび全スタンバイへ配布し、各ノード上で配置前に `pgextwin verify ha_pg17_x64` を再実行します。

## 2. プライマリ・スタンバイ間の構成一致を維持する

- フェイルオーバー時にライブラリ欠落が起きないよう、全スタンバイにプライマリと同一の DLL・`.control`・`.sql` ファイルおよび `shared_preload_libraries` 設定を揃えます。
- 拡張機能を更新する際は、先にスタンバイ側へ検証済みファイルを配置して再起動・レプリケーション追従を確認した後、プライマリ側へ配置し、最後にプライマリ上で `ALTER EXTENSION <name> UPDATE;` を 1 回実行して SQL カタログ変更をレプリケーション反映させます（アップグレード・アンインストールガイド: `{{UPGRADE_UNINSTALL_GUIDE_URL}}`、デプロイガイド: `{{DEPLOYMENT_GUIDE_URL}}`）。
