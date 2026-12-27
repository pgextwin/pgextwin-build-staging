# Windows Delivery Optimization・BranchCache を考慮したステージング帯域最適化ガイド

> 公開 URL: `{{SITE_BASE_URL}}` | CLI リリース: `{{CLI_RELEASE_TAG}}` | 最終確認日: `{{REVIEW_DATE}}`

## 1. 目的と適用範囲

複数拠点で Windows 版 PostgreSQL を運用する組織では、拠点間 WAN 回線の帯域制約が課題になりがちです。本ガイドでは、`pgextwin` と Windows の帯域最適化機能（Windows Delivery Optimization および Windows BranchCache）との関係性を明確にし、拠点ごとの重複ダウンロードを避ける設計パターンを説明します。

## 2. 機能境界の明確化（pgextwin が行うこと・行わないこと）

- **Delivery Optimization への直接連携なし**: `pgextwin` は標準 HTTPS でカタログとパッケージを取得する単体 CLI であり、Windows Update の Delivery Optimization P2P サービスを呼び出したり、常駐デーモンを登録したり、独自の `PGEXTWIN_*` 環境変数を参照したりしません。
- **外部帯域設定ファイルなし**: 外部設定ファイルや Windows レジストリ設定を必要としません。
- **BranchCache は Windows OS 転送層で機能**: 中央ハブで一度ステージング・検証したディレクトリを読み取り専用 SMB 共有や社内 HTTP ミラーで配布すれば、Windows BranchCache（分散キャッシュ／ホスト型キャッシュ）が拠点側への転送を透過的にキャッシュできます。

## 3. 狭帯域拠点向けの中央ハブステージング方式

各拠点サーバーから個別に `pgextwin download` を実行するのではなく、本社・中央ハブで一度だけ既存親ディレクトリ配下の新規 `--output DIR`（ASCII 英数字、`-`、`_` のみ。`CON`、`PRN`、`AUX`、`NUL`、`COM1`–`COM9`、`LPT1`–`LPT9` の予約デバイス名は不可）へステージングします。

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64 --json
pgextwin download --all --origin central --pg 17 --arch x64 --category extensions --output D:\hub_stage\pg17_x64_20261227 --json
pgextwin verify D:\hub_stage\pg17_x64_20261227 --json
```

`pgextwin download --all` では常に `--origin` と `--arch` を明示します。なお、`standalone` ツールは数値の `--pg MAJOR`（`15`–`19`）を指定しない場合にのみ含まれます。

## 4. BranchCache 有効共有での検証済みディレクトリ公開

1. 中央ハブで `pgextwin verify DIR --json` が成功してから、BranchCache が有効な読み取り専用 SMB 共有または社内 HTTP ミラー（`{{INTERNAL_SHARE_POLICY}}`）へ `DIR` を公開する。
2. 完了レシートおよび署名済み `pgextwin.catalog.feed/v1` 証跡を含め、`DIR` 全体を読み取り専用のまま維持し、BranchCache のコンテンツハッシュを安定させる。
3. 既存フォルダを上書き更新せず、リリースサイクルごとに新しいフォルダ名で公開し、拠点キャッシュで中途半端な旧版が混在するのを防ぐ。

## 5. 拠点側でのキャッシュ取得後オフライン検証

拠点サーバーが BranchCache 経由でステージングフォルダを取得したら、PostgreSQL への配備前にローカルでオフライン検証を実行します。

```powershell
pgextwin verify C:\branch_stage\pg17_x64_20261227 --json
```

`pgextwin verify DIR` はアーキテクチャフィルタなしでディレクトリ全体を検証し、外部通信を行わないため、WAN 帯域を消費せずに暗号学的整合性を確認できます。

## 6. 帯域最適化チェックリスト

- 各拠点で個別に `pgextwin download` を回さず、中央ハブで 1 回ステージングして配布する。
- `pgextwin list --json` で事前確認のうえ、`--origin`・`--pg`・`--arch`・`--category` で取得対象を必要最小限に絞る。
- 中央ハブ側と拠点側の双方で `pgextwin verify DIR --json` を必須ゲートにする。
- 拠点でのオフライン確認時は `pgextwin COMMAND --help` でオプション仕様を参照する。
