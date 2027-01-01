# h3 1A 既存利用者向け案内文ドラフト（日英・PG15–19）

- **位置づけ**: 候補ドラフトのみ（`candidateOnly=true`、`formalInclusionApplied=false`、正式収録・公開・署名・マージ・上流送信なし）
- **オーナー決定**: `h3` 1A（新規インストール向け更新＋既存利用者へ再作成案内）
- **対象範囲**: `h3` `4.2.3` → `4.5.0`、PostgreSQL 15–19（全5枠）、関連候補 PR `#2130`（`18e6619d`）
- **新規ゲート・分母・未完了項目の追加**: なし

## 1. 案内文（リリースノート / お知らせ向け）

### 日本語
**h3 4.5.0 更新に関する既存利用者向け案内（PG15–19）**

h3 4.5.0（対象: PostgreSQL 15〜19、全5枠）では、上流に 4.2.3 から 4.5.0 への直接更新用 SQL が用意されていません。新規インストールは問題なく利用できますが、h3 4.2.3 を利用中の既存データベースを 4.5.0 へ更新する場合は、拡張機能の再作成が必要です。

### English
**Guidance for Existing h3 Users Updating to 4.5.0 (PG15–19)**

For h3 4.5.0 (PostgreSQL 15–19, 5 slots), upstream does not provide a direct upgrade SQL script from 4.2.3 to 4.5.0. New installations work without issue, whereas existing databases using h3 4.2.3 require recreating the extension to move to 4.5.0.

## 2. `site/data/package-limitations.json` 反映候補（既存 `h3_postgis` 注記を維持）

- **ja**: `h3_postgisは含まれていません（PostGIS依存のため）。4.2.3から4.5.0への直接更新用SQLは上流にないため、既存データベースでは拡張機能の再作成が必要です（新規インストールは問題なく利用可能、対象: PostgreSQL 15〜19の全5枠）。`
- **en**: `h3_postgis is not included (PostGIS dependency). Upstream does not provide a direct upgrade SQL script from 4.2.3 to 4.5.0, so existing databases require recreating the extension (new installations work without issue; PostgreSQL 15–19, 5 slots).`
