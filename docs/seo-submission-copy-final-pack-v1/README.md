# SEO 提出文面 最終版パック（第1弾：`winget`・`Scoop`・`awesome-postgres` 3/6件）

**ステータス: SEO 提出文面 最終版パック作成のみ（SEO 提出文面 ready `0/6 → 3/6`・実 SEO 外部施策 `0/6`・実 G1 `0/1`・実 Phase B `0/2` 維持）**
※外部サイトへの実提出・実登録・正式収録・公開・実署名・マージ・リポ操作・上流送信・課金は一切行っていません。

## 1. 既存PR・既存文面との重複確認と最終化差分

| 既存PR | 既存内容 | 本パックでの扱い（非重複・最終化差分） |
|---|---|---|
| `#1627` / `#1645` | SEO外部施策6件のオーナー承認提示パック＆前提7工程鎖整合 | 承認順序（`SEO-1`〜`SEO-6`）・前提鎖を正本参照し重複作成しない |
| `#1419` | SEO外部施策6件の実行ランブック（手順・公式ポリシー・ロールバック） | ランブック手順を再作成せず、`#1419` が指摘した最新ポリシー（`winget` の `ManifestVersion` 1.6.0 以降の最新スキーマ確認、Scoop Main の `>=500 stars / >=150 forks` 要件と Path B 先行公開）を提出文面へ反映 |
| `#1307` / `#1103` / `#1093` | 旧カタログ `0d3ccb8b` 時点の初期ドラフト（`ManifestVersion: 1.6.0` 固定・PR本文や Scoop Path B README 欠落） | 初期ドラフトをそのまま流用せず、正規公開URL（`https://pgextwin.github.io/catalog/`・`https://github.com/pgextwin/catalog`）と各提出先フォーマット（PRタイトル・PR本文・Path B バケット README・日本語確認ガイド）を揃えた最終提出版へ昇格 |

## 2. 収録ファイル一覧（対象3件／全6件中）

1. **`SEO-4-WINGET-SUBMISSION-FINAL.md`**（`microsoft/winget-pkgs`）：3ファイル構成 YAML マニフェスト（`{{WINGET_MANIFEST_VERSION}}` 対応）＋ 英語 PR タイトル／本文 ＋ Windows 実機検証・日本語確認ポイント
2. **`SEO-5-SCOOP-SUBMISSION-FINAL.md`**（`Scoop`）：`bucket/pgextwin.json` マニフェスト ＋ **Path B（独自公開バケット `pgextwin/scoop-pgextwin` 用英語 README・トピック設定）** ＋ **Path A（`ScoopInstaller/Main` 要件到達後 PR タイトル／本文）** ＋ 日本語確認ポイント
3. **`SEO-6-AWESOME-POSTGRES-SUBMISSION-FINAL.md`**（`dhamaniasad/awesome-postgres`）：`README.md` `### CLI` 向け 1行エントリ（アルファベット順・1 PR 1 変更準拠）＋ 英語 PR タイトル／本文 ＋ 日本語確認ポイント
4. **`seo-submission-copy-final-manifest.json`**：3件の提出文面メタデータ・プレースホルダ定義・分子移動記録
5. **`test_seo_submission_copy_final_pack.py`**：全3件の構文・プレースホルダ整合・旧値非混入・分子整合を検証する unittest

※残りの3件（`SEO-1` Google Search Console・`SEO-2` Bing Webmaster Tools・`SEO-3` Google Analytics GA4）は公開後にオーナーアカウントで管理画面登録・所有権確認を行う施策のため、本パック（事前提出文面3件）の対象外です。

## 3. 実提出前に差し替える真正値プレースホルダ（捏造禁止）

Phase B 切替および CLI 1.0 正式リリース完了後に、実測した真正値のみを差し替えてください。

- `{{CLI_VERSION}}`: 正式公開 CLI バージョン（例: `1.0.0`、`v` なし）
- `{{CLI_EXE_URL}}`: 正式公開 CLI バイナリの匿名 HTTP 200 確認済みダウンロード URL
- `{{CLI_SHA256}}`: 正式公開 `pgextwin.exe` の実測 SHA-256（大文字64桁・`winget` / 小文字64桁・`Scoop` は提出先仕様に準拠）
- `{{CLI_LICENSE}}`: 正式公開リポジトリの SPDX ライセンス識別子（例: `MIT` または `PostgreSQL` 等、公開実物と一致する値）
- `{{WINGET_MANIFEST_VERSION}}`: 提出当日に `wingetcreate` / `winget validate` で確認した最新受理スキーマ版
