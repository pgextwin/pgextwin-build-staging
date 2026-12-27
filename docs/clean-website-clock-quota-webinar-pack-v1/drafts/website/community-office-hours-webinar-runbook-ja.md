# コミュニティオフィスアワー・ウェビナー運営ランブック

> 公開 URL: `{{SITE_BASE_URL}}` | CLI リリース: `{{CLI_RELEASE_TAG}}` | 最終確認日: `{{REVIEW_DATE}}`

## 1. 目的と開催形式

コミュニティオフィスアワーやライブウェビナーは、Windows 版 PostgreSQL 利用者が `pgextwin` の実運用手順を確認し、質問やフィードバックを直接共有できる定期セッションです。本ランブックでは、英語・日本語のどちらでも安定した運営ができるよう、事前準備・画面共有衛生・質疑応答・事後公開の標準手順を定めます。

## 2. 開催前チェックリスト（48 時間前〜15 分前）

1. **運営情報の確認**: 参加登録リンク（`{{WEBINAR_PLATFORM_URL}}`）、開催タイムゾーン、司会・補佐の役割分担、録画・公開に関する事前告知を確認する。
2. **クリーンな Windows デモプロファイルの準備**: 一般ユーザー権限の専用プロファイルを用意し、短い ASCII ステージングルート（例: `C:\webinar_stage\`）と画面共有向けに大きめの端末フォントを設定する。
3. **CLI バイナリと事前フォールバックの確認**: `pgextwin --version` を確認し、回線遅延時でもオフラインの `pgextwin verify DIR` を実演できるよう事前検証済みディレクトリを 1 つ作成しておく。

```powershell
pgextwin --version
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\webinar_stage\fallback_pg17_x64 --json
pgextwin verify C:\webinar_stage\fallback_pg17_x64 --json
```

## 3. 推奨 45 分セッション構成

- **00–05 分 — 挨拶と対象範囲**: 当日使用する `pgextwin --version` を示し、非侵襲の設計境界（PostgreSQL 本体や Windows レジストリを変更せず、一覧取得・ダウンロード・検証のみを実行）を明確にする。
- **05–20 分 — ライブ実演**: `pgextwin list`、新規 `--output DIR`（ASCII 英数字、`-`、`_` のみ。`CON`、`PRN`、`AUX`、`NUL`、`COM1`–`COM9`、`LPT1`–`LPT9` の予約デバイス名は不可）への `pgextwin download`、完了レシートおよび署名済み `pgextwin.catalog.feed/v1` 証跡を確認する `pgextwin verify DIR --json` を実演する。
- **20–40 分 — オープン Q&A**: `--origin`（`central` / `external` / `standalone` / `all`）、`--category`（`extensions` / `spatial` / `tools` / `drivers`）、PostgreSQL メジャーバージョン（`15`–`19`）、`x64`/`x86` 選定などの質問に回答する。
- **40–45 分 — クロージング**: 公式公開ドキュメント（`{{SITE_BASE_URL}}`）とオフライン確認用の `pgextwin COMMAND --help` を案内する。

## 4. 画面共有とプライバシー衛生

- 画面共有前に不要なブラウザタブ、チャットアプリ、デスクトップ通知をすべて閉じる。
- `pgextwin` は外部設定ファイルや独自の `PGEXTWIN_*` 環境変数を使用しないため、個人設定を映り込ませずにコマンド実演を行える。
- 参加者が公開チャットへ機密のホスト名・認証情報・社内 IP アドレスを貼り付けないよう冒頭で注意喚起する。

## 5. 未確定事項に関する質問への正確な対応

未発表のリリース日、未実装サブコマンド、将来のロードマップについて質問された場合は次を徹底します。

1. 検証済み CLI 1.0 契約で現在提供されている機能（`list`、`download`、`verify`、`--version`、`COMMAND --help`）を明確に伝える。
2. 未確定の日程や機能を推測で約束せず、検討メモ（`{{COMMUNITY_NOTES_CHANNEL}}`）へ記録して持ち帰る。

## 6. セッション後のフォローアップ

開催日、使用した `pgextwin --version`、実演コマンド、匿名化した Q&A 要点をまとめた議事録を `{{COMMUNITY_NOTES_CHANNEL}}` へ公開し、録画確認完了後に一時フォルダ `C:\webinar_stage\` を削除します。
