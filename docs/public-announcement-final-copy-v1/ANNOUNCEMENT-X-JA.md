# (a) X 投稿用 告知文（日本語・最終稿）

- **用途**: X（旧 Twitter）公開告知（実投稿はオーナー承認後に手動実施）
- **制約確認**: X 重み付き文字数 280 以内（URL は t.co 23 文字換算・全角 2 文字換算）、非公式プロジェクト明記、未マージ外部 PR（WinGet・awesome-postgres）を収録済み扱いしない。

---

## 案 1: 単発ポスト版（1 ポスト完結）

```text
Windows x64 向け PostgreSQL 15–19 非公式拡張カタログ＆CLI 1.0.0「pgextwin」を公開しました。
中央ビルド 63拡張・296枠、オフライン検証とジャーナル付き install に対応。Scoop 公開済み（WinGet・awesome-postgres は提出済み・レビュー待ち）。
https://pgextwin.github.io/catalog/ja/
```

---

## 案 2: スレッド分割版（3 ポスト構成）

### Post 1/3（公開概要・対応範囲）

```text
Windows x64 向け PostgreSQL 15–19 の非公式拡張カタログ＆CLI 1.0.0「pgextwin」を公開しました。
中央ビルド 63拡張・296枠を署名済みカタログで整理し、単体 EXE（pgextwin.exe）から一覧取得・ダウンロード・オフライン検証・install まで行えます。
https://pgextwin.github.io/catalog/ja/
```

### Post 2/3（導入手順・安全設計）

```text
Scoop バケット公開済みです：
scoop bucket add pgextwin https://github.com/pgextwin/scoop-pgextwin
scoop install pgextwin/pgextwin

install は既定ドライラン、PG 停止時の --apply で検証済み NTFS ジャーナル配置。サービス・レジストリ・設定は変更せず、CREATE EXTENSION は管理者実行のままです。
```

### Post 3/3（リンク・外部提出状況）

```text
CLI 1.0.0 リリースと詳細ドキュメントはこちら（WinGet・awesome-postgres は PR 提出済み・マージ待ち）：
リリース: https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0
ビルド: https://github.com/pgextwin/build
ドキュメント: https://github.com/pgextwin/catalog/blob/main/site/ja/docs/index.md
```
