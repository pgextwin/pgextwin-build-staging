# 公開直後 外部検証 結果報告テンプレート（JA）

> **記入上の注意**: 本テンプレートの結果欄は意図的に空欄としています。未ログイン確認（PR `#1677` 案内・`#1629` 合格基準）を実際に実施した後にのみ実測値を記入してください。未確認値の事前記入・捏造は禁止です。

## 1. 実施概要

| 項目 | 実測記入欄（実施後に記入） |
| --- | --- |
| 総合判定 | `[ ] 合格（PASS）  /  [ ] 不合格（FAIL）  /  [ ] 中止（HALTED）` |
| 確認日時（UTC / JST） | `{{VERIFIED_START_UTC}}` 〜 `{{VERIFIED_END_UTC}}` |
| 確認担当者 | `{{VERIFIER}}` |
| リリースタグ / CLI タグ | `{{RELEASE_TAG}}` / `{{CLI_RELEASE_TAG}}` |
| 公開カタログ Web サイト URL | `{{PUBLIC_SITE_URL}}` |
| Windows E2E 検証 OS ビルド | `{{WINDOWS_E2E_HOST_OS_BUILD}}` |
| 検証 PostgreSQL メジャー（15〜19） | `{{WINDOWS_E2E_PG_VERSION_TESTED}}` |

## 2. 第1段階：未ログイン site / README 確認（`S1-1`〜`S1-5`）

| ID | 確認項目 | 対象 URL | 合否（PASS/FAIL） | 確認日時（UTC） | 証拠リンク（私的情報黒塗り済み） |
| --- | --- | --- | --- | --- | --- |
| `S1-1` | EN/JA カタログ Web サイトの匿名 HTTP `200`・表示正常 | `{{PUBLIC_SITE_URL}}` | | | |
| `S1-2` | ドキュメントハブ・対訳リンク（404 エラー `0` 件） | `{{PUBLIC_SITE_URL}}` | | | |
| `S1-3` | 非収録一覧が EN/JA 双方で `29/29` 件表示 | `{{PUBLIC_SITE_URL}}` | | | |
| `S1-4` | `pgextwin/build`・`pgextwin/catalog` README / SECURITY / SUPPORT（旧リポ名 `0` 件） | `https://github.com/pgextwin/catalog` | | | |
| `S1-5` | 露出検査：意図しない `{{...}}` 未置換 `0` 件・個人メール/`mailto:` `0` 件 | `{{PUBLIC_SITE_URL}}` | | | |

## 3. 第2段階：未ログイン Release / 署名 feed 確認（`S2-1`〜`S2-5`）

| ID | 確認項目 | 対象 URL | 合否（PASS/FAIL） | 確認日時（UTC） | 証拠リンク（私的情報黒塗り済み） |
| --- | --- | --- | --- | --- | --- |
| `S2-1` | `pgextwin.exe` の匿名 HTTP `200` 取得 | `{{CLI_EXE_URL}}` | | | |
| `S2-2` | `Get-FileHash` SHA-256 と `{{CLI_SHA256}}` の完全一致 | `{{CLI_EXE_URL}}` | | | |
| `S2-3` | `pgextwin.catalog.feed/v1` の匿名 HTTP `200` 取得・必須項目確認 | `{{SIGNED_FEED_URL}}` | | | |
| `S2-4` | 陽性 `pgextwin verify` 合格（終了コード `0`） | `{{SIGNED_FEED_URL}}` | | | |
| `S2-5` | 1 バイト改ざん陰性 `pgextwin verify` 拒否（終了コード `5`） | `{{SIGNED_FEED_URL}}` | | | |

## 4. 第3段階：Windows x64 新規 install E2E 確認（`S3-1`〜`S3-5`）

| ID | 確認項目 | 対象 URL / 検証範囲 | 合否（PASS/FAIL） | 確認日時（UTC） | 証拠リンク（私的情報黒塗り済み） |
| --- | --- | --- | --- | --- | --- |
| `S3-1` | 新規フォルダでの `pgextwin.exe` SHA-256・`--version` 一致（`{{CLI_VERSION}}`） | `{{CLI_EXE_URL}}` | | | |
| `S3-2` | 匿名 `pgextwin list` 終了コード `0` | `{{SIGNED_FEED_URL}}` | | | |
| `S3-3` | `pgextwin download --output DIR` およびオフライン `pgextwin verify DIR` 終了コード `0` | `{{SIGNED_FEED_URL}}` | | | |
| `S3-4` | 使い捨てローカル PG への手動配置および `CREATE EXTENSION` / `\dx` 成功 | `{{WINDOWS_E2E_PG_VERSION_TESTED}}` | | | |
| `S3-5` | `DROP EXTENSION` および配置ファイル削除（残骸 `0` 件で原状復帰） | `{{WINDOWS_E2E_PG_VERSION_TESTED}}` | | | |

## 5. ブロッカー・次工程進行判定（Go / No-Go）

- **検出ブロッカー・特記事項**: `{{BLOCKERS_OR_NONE}}`
- **後続工程判定（SEO 6/6・公開告知）**: `[ ] 進行可（全 15/15 項目 PASS）  /  [ ] 停止・是正（NO-GO）`
- **記録者 / 記録日時（UTC）**: `{{SIGNOFF_BY}}` / `{{SIGNOFF_AT_UTC}}`
