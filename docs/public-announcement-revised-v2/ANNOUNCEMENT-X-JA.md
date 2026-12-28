# (a) X 投稿用 告知文（日本語・最新事実反映改訂版）

- **用途**: X（旧 Twitter）公開告知（オーナー承認後に手動投稿。実投稿未実施）
- **改訂基準**: `pgextwin/catalog@main`（`fba249ce`）・`pgextwin/build@main`（`93f49fe5`）・`pgextwin/scoop-pgextwin@main`（`61864a47`）・`microsoft/winget-pkgs#519647`（open）・`dhamaniasad/awesome-postgres#741`（open）
- **制約確認**: 全ポスト X 重み付き 280 文字以内（URL は t.co 23 文字換算・全角 2 文字換算）、非公式明記、内部用語を平易化済み、未マージ PR（WinGet・awesome-postgres）を利用可能・収録済み扱いしない。

---

## 案 1: 単発ポスト版（1 ポスト完結）

```text
Windows x64 向け PostgreSQL 15–19 非公式拡張カタログ＆CLI 1.0.0「pgextwin」を公開しました。
収録63拡張・296枠、日本語サイトは全70件＋非収録29件も日本語対応。Scoop公開済み（WinGet PR#519647・awesome-postgres PR#741は提出済み・マージ待ち）。
https://pgextwin.github.io/catalog/ja/
```

---

## 案 2: スレッド分割版（3 ポスト構成）

### Post 1/3（公開概要・日本語対応）

```text
Windows x64 向け PostgreSQL 15–19 の非公式拡張カタログ＆CLI 1.0.0「pgextwin」を公開しました。
収録63拡張・296枠を単体EXEで検索・取得・検証・install可能。日本語サイトは収録63＋外部7＝70件と非収録29件を日本語表示しています。
https://pgextwin.github.io/catalog/ja/
```

### Post 2/3（導入手順・安全設計）

```text
Scoop バケット公開済みです：
scoop bucket add pgextwin https://github.com/pgextwin/scoop-pgextwin
scoop install pgextwin/pgextwin

install は既定では事前確認のみ（書き込みなし）、PG 停止時の --apply で検証済み配置。サービスや postgresql.conf は変更せず、CREATE EXTENSION は管理者実行のままです。
```

### Post 3/3（利用者／開発者向け README・外部 PR 状況）

```text
catalog / build 両 README は利用者向け・開発者向けの二分構成です（WinGet #519647・awesome-postgres #741 は提出済み・マージ待ち）：
CLI 1.0.0: https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0
ビルド: https://github.com/pgextwin/build
ドキュメント: https://github.com/pgextwin/catalog/blob/main/site/ja/docs/index.md
```
