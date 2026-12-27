# 正式公開後の告知文案 直接入力束（`0/1 → 1/1`件）

## 概要

Phase B 一括切替および公開直後外部検証（`#1494`）完了後にそのまま使える **正式公開後の告知文案（3種×EN/JA = 6ドラフト）** をまとめた直接入力束です。

- **分子の進捗**:
  - 正式公開後の告知文案 直接入力: **`0/1 → 1/1` 件 ready**
  - 実告知投稿: **`0/1` 維持**（未投稿）
  - clean本適用: **`0/68` 文書維持**／公開直後外部検証: **`0/1` 維持**
- **3種×EN/JA（重複0・欠落0）**:
  1. `GITHUB-RELEASE-DISCUSSIONS-ANNOUNCEMENT-EN-JA.md` — GitHub Release / Discussions 向け告知文（EN/JA）
  2. `X-ANNOUNCEMENT-EN-JA.md` — X 向け短文（各280字以内目安）＋3投稿スレッド分割案（EN/JA、計8ブロック検証済み）
  3. `WEBSITE-NEWS-ANNOUNCEMENT-EN-JA.md` — Website お知らせ文（EN/JA）
- **確定事実のみ反映**: PostgreSQL 15–19（Windows x64）向け **63拡張・296枠**、CLI 1.0（`list`/`download`/`verify`/`install`）、署名フィード検証、非収録 **29件** 専用ページ明示、ライセンス・NOTICE確認済み。
- **placeholder判断12種反映**: 個人メール非公開（`mailto:` 0件）、Discussions / Private Vulnerability Reporting へ集約、セキュリティ初回応答 7日以内ベストエフォート、廃止告知 90日（セキュリティ緊急時例外）。
- **維持 `null` トークン（10種・すべて `UNINJECTED_NULL`）**:
  - 本文使用9種: `{{CLI_EXE_URL}}`, `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_SHA256}}`, `{{CLI_VERSION}}`, `{{DISCUSSIONS_URL}}`, `{{RELEASE_DATE}}`, `{{SECURITY_ADVISORY_URL}}`, `{{SIGNED_FEED_URL}}`
  - サイト側測定ID台帳維持1種: `{{GA_ID}}`

## 実行検証

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v test_post_public_launch_announcements.py
PYTHONDONTWRITEBYTECODE=1 python3 verify_post_public_launch_announcements.py
```
