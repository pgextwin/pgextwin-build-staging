# パイロット 3 件 送信直前最終確認入力（実送信未実施）

- **進捗位置づけ**: `パイロット送信直前確認入力 1/1 件`（実送信 `0/3 件`・残り翌日 `20 件` 未送信・`pg_stat_monitor` 宛先未確定保留 `1 件`）
- **照合正本**:
  - 最終英文正本: staging PR `#1722`（`28070c64ca8513de1f577f808271da1c3a73b641`）
  - パイロット台帳正本: staging PR `#1737`（`ba05e3c90e410ef05935ca3cafdda6b1a772cced`）
- **厳守事項**: 英文の改変・実送信・投稿・`hold 48` 件の内容開示は一切行っていません（`hold 48 件` は件数のみ）。

---

## (a) パイロット 3 件 宛先 URL・投稿形式・最終英文 無改変照合表

PR `#1722` と PR `#1737` の件名・本文・宛先 URL・投稿形式が **1 バイト単位で完全一致** することを SHA-256 で確認し、さらに 2026-12-28 時点で 3 リポジトリが未アーカイブかつ投稿可能であることをライブ確認済みです。

| 順 | ID | 対象（拡張） | 投稿形式 | 宛先 URL | ライブ状態（2026-12-28 実測） | 推奨カテゴリ | 件名 SHA-256（先頭 16） | 本文 SHA-256（先頭 16） | `#1722` / `#1737` 一致 |
| ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | `CONTRIBUTION-12` | okbob/plpgsql_check (`plpgsql_check`) | GitHub Discussions | https://github.com/okbob/plpgsql_check/discussions | archived=`false`, issues=`true`, discussions=`true` | General (または Show and tell) | `450688351a43d792` | `3593267be9b9f358` | **一致（無改変）** |
| 02 | `CONTRIBUTION-22` | pramsey/pgsql-http (`http`) | GitHub Discussions | https://github.com/pramsey/pgsql-http/discussions | archived=`false`, issues=`true`, discussions=`true` | General (または Show and tell；Announcements はメンテナ用のため不使用) | `4c00cd67de794e4a` | `cd0d44ca915d4f3d` | **一致（無改変）** |
| 03 | `CONTRIBUTION-01` | 2ndQuadrant/pglogical (`pglogical`) | GitHub Issues | https://github.com/2ndQuadrant/pglogical/issues | archived=`false`, issues=`true`, discussions=`false` | N/A (GitHub Issue 新規起票) | `7931865b680e1528` | `e2fca629a1843af1` | **一致（無改変）** |

### 完全ハッシュ（改変検知用）

- **`CONTRIBUTION-12`（okbob/plpgsql_check）**: `subjectSha256=450688351a43d792f90a901a58fefd5e8ba33ca772ddea19b66f9d41e11cdda9` / `bodySha256=3593267be9b9f358d2dafe4e6e1808c1a2dd93b318b4e114941ed42140017c8a`
- **`CONTRIBUTION-22`（pramsey/pgsql-http）**: `subjectSha256=4c00cd67de794e4a7e0768b4fbedb9237c95be7f1ded92faafe68fd16c371e5b` / `bodySha256=cd0d44ca915d4f3ddad7f0e5eadc0e2aba7beb755d07d57e54af2044a36bded3`
- **`CONTRIBUTION-01`（2ndQuadrant/pglogical）**: `subjectSha256=7931865b680e15280f9c804972b2b0d08522dac824baea1bc47c6ca3fcc8f70b` / `bodySha256=e2fca629a1843af1892dfb521785de6856e37ec86a34847914f249b113c6aaef`

---

## (b) 送信後の記録欄（実送信後に Muse が記入）

| 順 | ID | 対象（拡張） | 投稿 URL | 投稿時刻（JST） | 送信後 24h 返信監視開始 | 送信後 72h 確認予定 | 初動ステータス |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 01 | `CONTRIBUTION-12` | okbob/plpgsql_check (`plpgsql_check`) | `[未送信]` | `[未送信]` | `[ ] 未開始` | `[ ] 未確認` | 未送信 |
| 02 | `CONTRIBUTION-22` | pramsey/pgsql-http (`http`) | `[未送信]` | `[未送信]` | `[ ] 未開始` | `[ ] 未確認` | 未送信 |
| 03 | `CONTRIBUTION-01` | 2ndQuadrant/pglogical (`pglogical`) | `[未送信]` | `[未送信]` | `[ ] 未開始` | `[ ] 未確認` | 未送信 |

- **送信間隔ルール**: 1 件目 → **3〜5 分以上** → 2 件目 → **3〜5 分以上** → 3 件目。3 件完了後に小休止し、翌日（残り 20 件）まで反応を観測する。

---

## (c) 問題発生時の停止条件（残り 20 件を翌日に送らない条件）

以下のいずれか **1 件でも** 発生した場合は、その時点で後続送信を直ちに停止し、**翌日の残り 20 件は送信しません**（必ずオーナーへ報告して判断を仰ぎます）。

1. HTTP 403 / 429 等のレート制限を 1 件でも検知した場合は即停止し、翌日 20 件を送信しない。
2. GitHub 側の Bot 判定・スパム判定・自動ロック・投稿削除・アカウント警告を 1 件でも検知した場合は即停止し、翌日 20 件を送信しない。
3. 上流メンテナから掲載拒否・苦情・不快感・規約違反の指摘を 1 件でも受けた場合は即停止し、翌日 20 件を送信しない（議論せず速やかに尊重しオーナーへ報告）。
4. パイロット 3 件のうち 1 件でも想定外の即時クローズやスパム扱いが発生した場合は翌日 20 件を送信せず、オーナー判断を仰ぐ。
5. 送信直前チェックで対象リポジトリのアーカイブ化またはチャネル無効化を検知した場合は当該件をスキップし、同様の異常が続く場合は翌日送信を停止する。

---

## 付録: パイロット 3 件 最終英文（PR `#1722` / `#1737` 完全一致・無改変）

### #01 `CONTRIBUTION-12` — okbob/plpgsql_check（GitHub Discussions）

- **宛先 URL**: https://github.com/okbob/plpgsql_check/discussions
- **推奨カテゴリ**: General (または Show and tell)

#### 件名

```text
Unofficial Windows x64 builds & compatibility notes for plpgsql_check (PostgreSQL 15-19)
```

#### 本文

```markdown
Hello plpgsql_check maintainers,

Thank you for maintaining `okbob/plpgsql_check`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `plpgsql_check` (`2.12.1`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/okbob/plpgsql_check

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `plpgsql_check`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### #02 `CONTRIBUTION-22` — pramsey/pgsql-http（GitHub Discussions）

- **宛先 URL**: https://github.com/pramsey/pgsql-http/discussions
- **推奨カテゴリ**: General (または Show and tell；Announcements はメンテナ用のため不使用)

#### 件名

```text
Unofficial Windows x64 builds & compatibility notes for pgsql-http / http (PostgreSQL 15-19)
```

#### 本文

```markdown
Hello pgsql-http maintainers,

Thank you for maintaining `pramsey/pgsql-http`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `http` (`pramsey/pgsql-http`) (`1.7.2`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/pramsey/pgsql-http

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `http` (`pramsey/pgsql-http`), please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### #03 `CONTRIBUTION-01` — 2ndQuadrant/pglogical（GitHub Issues）

- **宛先 URL**: https://github.com/2ndQuadrant/pglogical/issues
- **推奨カテゴリ**: N/A (GitHub Issue 新規起票)

#### 件名

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pglogical (PostgreSQL 15-19)
```

#### 本文

```markdown
Hello pglogical maintainers,

Thank you for maintaining `2ndQuadrant/pglogical`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `pglogical` (`2.4.8`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/2ndQuadrant/pglogical

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `pglogical`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```
