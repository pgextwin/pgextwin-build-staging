# 公開告知文 最新事実反映改訂版 オーナー承認用サマリー（告知改訂入力 1/1・実投稿未実施）

- **パック ID**: `public-announcement-revised-v2`（土台: staging PR #1726 `public-announcement-final-copy-v1`）
- **状態**: 最新事実反映の改訂版一式を準備完了（**告知改訂入力 0/1 → 1/1 件** / **実投稿・実送信・マージ・公開範囲変更・署名は未実施**）
- **収録ファイル**:
  - `(a) X 投稿用 日本語`: `ANNOUNCEMENT-X-JA.md`（単発短文版＋3ポスト・スレッド案）
  - `(b) X 投稿用 英語`: `ANNOUNCEMENT-X-EN.md`（単発短文版＋3ポスト・スレッド案）
  - `(c) GitHub Discussion / README 告知用（日本語＋英語）`: `ANNOUNCEMENT-GITHUB-DISCUSSION-README-JA-EN.md`
  - `変更点一覧・事実の出典`: `CHANGELOG-AND-SOURCES.md`

---

## 1. 改訂で反映した最新事実（4 点）

1. **利用者向け／開発者向けの二分構成 README**: `pgextwin/catalog` および `pgextwin/build` の両 README（日英）が「PostgreSQL 利用者向け」と「拡張機能開発者・上流メンテナ向け」の 2 部構成で公開済みであることを反映。
2. **日本語サイトの完全日本語化（70/70 件＋非収録 29 件）**: 日本語カタログサイトで収録 63 拡張＋外部・スタンドアロン 7 パッケージ＝計 70/70 件の説明文と非収録 29 件がすべて日本語表示になった事実を反映し、日本語告知文からも内部用語を削除して平易化。
3. **外部提出 PR 番号の明記と厳格な表現統制**: WinGet（`microsoft/winget-pkgs` PR `#519647`）および awesome-postgres（`dhamaniasad/awesome-postgres` PR `#741`）は「提出済み・マージ待ち」と明記し、利用可能・収録済みとは一切書かない。公開済みの Scoop バケット（`pgextwin/scoop-pgextwin`）と明確に区別。
4. **CLI 1.0.0・対応範囲の維持とライブ再検証**: CLI 1.0.0（`pgextwin.exe`, `10,091,520 bytes`, SHA-256 `a86f8fc14f0ca887b039afe87c82d57ea523be8a0730d2d2a002eb36c878fbbe`、`install` 含む）・収録 63 拡張・296 枠・PostgreSQL 15–19 を維持し、全リンク HTTP 200 を再確認。

---

## 2. 各告知文の運用ポイントと英語版の日本語対訳要旨

| 告知種別 | 想定読者・用途 | 英語版の日本語対訳要旨 | ガード確認 |
| --- | --- | --- | --- |
| **(a) X 投稿用 日本語** | Windows 環境で PostgreSQL 拡張を使う開発者・DBA 向け。単発・3連スレッドのどちらでも即投稿可能。 | —（日本語原文） | 全ポスト X 重み付き 280 文字以内。内部用語除去済み。WinGet `#519647`・awesome-postgres `#741` は「提出済み・マージ待ち」のみ記載。 |
| **(b) X 投稿用 英語** | 海外の PostgreSQL / Windows 開発者向け。 | **単発訳**: 「Windows x64 向け PostgreSQL 15–19 非公式拡張カタログ＆CLI 1.0.0『pgextwin』を公開。収録 63 拡張（296 枠）、日英サイト（70/70 パッケージ＋非収録 29 件をローカライズ）、Scoop バケット公開済み。WinGet（#519647）と awesome-postgres（#741）の PR はマージ待ち。」<br>**スレッド 1–3 訳**: (1) 公開・対応範囲・日英 70 件＋29 件対応、(2) Scoop 導入と安全境界（既定ドライラン・PG 停止時 `--apply`・サービス/`postgresql.conf` 非変更）、(3) 利用者／開発者向けの二分構成 README と外部 PR 2 件のマージ待ち状況。 | 全ポスト X 重み付き 280 文字以内。禁止表現 0・プレースホルダ 0 を自動テスト済み。 |
| **(c) GitHub Discussion / README 告知用（日英）** | 導入検討者・開発者が 1 ページで対応範囲・日本語サイト 70/70・二分構成 README・Scoop／直接 DL 手順・外部 PR 状況を把握できる告知。 | 日本語版・英語版を完全対称で構成。外部 PR 2 件の公式 URL（`#519647` / `#741`）を含め、全 URL の HTTP 200 実在を確認済み。 | 禁止表現 0・プレースホルダ 0・非公開情報混入 0 を自動テスト済み。 |

---

## 3. 自動テスト実行コマンド

```bash
python3 -m unittest discover -s docs/public-announcement-revised-v2 -p 'test_*.py' -v
```
