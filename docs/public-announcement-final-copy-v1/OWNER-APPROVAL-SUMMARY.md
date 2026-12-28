# 公開告知文 最終稿 オーナー承認用 1枚物サマリー（告知文最終稿 1/1・実投稿未実施）

- **パック ID**: `public-announcement-final-copy-v1`
- **状態**: 最終稿作成完了（**告知文最終稿 0/1 → 1/1 件** / **実投稿・実送信・マージ・公開範囲変更は未実施**）
- **収録 3 種**:
  - **(a) X 投稿用 日本語**: `ANNOUNCEMENT-X-JA.md`（単発短文版＋3ポスト・スレッド案）
  - **(b) X 投稿用 英語**: `ANNOUNCEMENT-X-EN.md`（単発短文版＋3ポスト・スレッド案）
  - **(c) GitHub Discussion / README 告知用（日本語＋英語）**: `ANNOUNCEMENT-GITHUB-DISCUSSION-README-JA-EN.md`

---

## 1. 各告知文の意図・英語版の日本語訳・運用ポイント

| 告知種別 | 意図・想定読者 | 英語版のポイント（日本語対訳要旨） | 注意・ガード確認 |
| --- | --- | --- | --- |
| **(a) X 投稿用 日本語** | Windows で PostgreSQL 拡張を使う開発者・DBA へ、公開開始・対応範囲（63拡張・296枠・PG 15–19）・CLI 1.0.0（`install` 含む）・Scoop 導入とカタログ URL を簡潔に届ける。単発でもスレッドでも使える構成。 | —（日本語原文） | X 重み付き 280 文字以内。非公式プロジェクトであることを明記し、WinGet / awesome-postgres は「提出済み・レビュー待ち」とのみ記載（収録済み表記なし）。 |
| **(b) X 投稿用 英語** | 海外の PostgreSQL / Windows 開発者へ、`pgextwin` 公開・署名済みフィード＋オフライン検証＋NTFS ジャーナル付き `install`・Scoop bucket 公開を簡潔に案内。 | **単発訳**: 「Windows x64 向け PostgreSQL 15–19 非公式拡張カタログ＆CLI 1.0.0『pgextwin』を公開しました。中央ビルド 63 拡張・296 枠、署名済みカタログ、オフライン検証、NTFS ジャーナル付き `install` に対応。Scoop バケット公開済み（WinGet・awesome-postgres は提出済み・レビュー待ち）。」<br>**スレッド 1–3 訳**: (1) 公開・対応範囲とカタログ URL、(2) Scoop 導入・`list`/`download`/`verify`/`install` の仕組み（既定ドライラン・PG 停止時 `--apply`・`CREATE EXTENSION` は管理者実行）、(3) 配布・ドキュメント URL とフィードバック案内。 | X 280 文字以内。誇大表現なし。WinGet / awesome-postgres を「available / listed」と誤記しないことを自動検証済み。 |
| **(c) GitHub Discussion / README 告知用（日英）** | 導入を検討するユーザーが 1 ページで対応範囲・検証モデル・インストール手順（Scoop / 直接ダウンロード）・コマンド例・責務境界（サービス・レジストリ・`postgresql.conf` 非変更、`CREATE EXTENSION` は手動 SQL）・ライセンス方針を把握できる告知。 | 日本語版・英語版を完全対称で構成。「公開済み」「Scoop bucket 公開済み」「WinGet・awesome-postgres は PR 提出済み・マージ待ち」を正確に区別し、全リンクをライブ HTTP 200 実測済み URL のみで構成。 | 公開ドキュメント 68/68 文書適用済みの実態に整合。 |

---

## 2. 事実根拠一覧（すべて 2026-12-28 ライブ実測済み・推測 0 件）

| 告知で言及する事実 | 実測値 | 裏付けファイル / ライブ URL（HTTP 200 確認済み） |
| --- | --- | --- |
| **カタログサイト（公開済み）** | HTTP 200（トップ・`/en/`・`/ja/`） | `https://pgextwin.github.io/catalog/`、`https://pgextwin.github.io/catalog/en/`、`https://pgextwin.github.io/catalog/ja/` |
| **対応範囲（中央ビルド）** | **63 拡張・296 枠・PostgreSQL 15–19**（Windows x64） | ライブ署名済みフィード `https://pgextwin.github.io/catalog/feed/v1/current.json`（全 318 items 中 `origin=central` 296 枠・重複除去 63 拡張・`pgMajor=[15,16,17,18,19]`） |
| **CLI 1.0.0（`cli-v1.0.0`）** | `pgextwin.exe`（`10,091,520 bytes`、SHA-256 `a86f8fc14f0ca887b039afe87c82d57ea523be8a0730d2d2a002eb36c878fbbe`）、`list` / `download` / `verify` / `install`（既定ドライラン・`--apply` ジャーナル付き NTFS 配置） | `https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0`、`pgextwin/build@main:README.md`（HEAD `f0a72d3e`）・`pgextwin/catalog@main:site/en/docs/install.md`（HEAD `b7a10cb3`） |
| **Scoop 導入手順（公開済み）** | `scoop bucket add pgextwin https://github.com/pgextwin/scoop-pgextwin` → `scoop install pgextwin/pgextwin` | `https://github.com/pgextwin/scoop-pgextwin`（public、HEAD `61864a47`、`README.md`・`bucket/pgextwin.json`） |
| **公開ドキュメント URL** | Docs Hub / Quickstart / Install Guide / CLI Reference（EN/JA）すべて HTTP 200 | `https://github.com/pgextwin/catalog/blob/main/site/en/docs/index.md`、`site/ja/docs/index.md`、`site/en/docs/quickstart.md`、`site/ja/docs/quickstart.md`、`site/en/docs/install.md`、`site/ja/docs/install.md`、`site/en/docs/cli-reference.md`、`site/ja/docs/cli-reference.md` |
| **リポジトリ役割とライセンス** | `pgextwin/catalog`（カタログ＆CLI）・`pgextwin/build`（ビルドレシピ＆中央バイナリ）、独自部分は PostgreSQL License、各拡張は上流ライセンスを保持 | `https://github.com/pgextwin/catalog`、`https://github.com/pgextwin/build`（`README.md` / `README_ja.md`） |
| **外部提出ステータス** | Scoop bucket は公開済み。WinGet（`microsoft/winget-pkgs`）・`awesome-postgres` は**提出済み・レビュー／マージ待ち**（収録済みとは記載しない） | オーナー確認済み外部施策進捗（6/6 実行・外部 PR 2 件はマージ待ち） |

## 3. 検証コマンド

```bash
python3 -m unittest discover -s docs/public-announcement-final-copy-v1 -p 'test_*.py' -v
```
