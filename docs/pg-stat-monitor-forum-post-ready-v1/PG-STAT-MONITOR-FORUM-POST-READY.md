# `pg_stat_monitor`（`CONTRIBUTION-14`）Percona Community Forum 投稿 即時実行入力（実投稿未実施）

- **進捗位置づけ**: `pg_stat_monitor Forum投稿入力 1/1 件`（実投稿・送信は未実施）
- **オーナー確定宛先**: **Percona Community Forum `pg_stat_monitor` 専用カテゴリ（ID: `69`）**
- **投稿先 URL**: https://forums.percona.com/c/postgresql/pg-stat-monitor/69
- **認証要件（重要）**: **投稿には Percona Community Forum アカウントでのログインが必要です**（未ログイン状態では新規トピックを作成できません）。
- **参照正本**:
  - 最終英文正本: staging PR `#1722`（`28070c64ca8513de1f577f808271da1c3a73b641`）— タイトル・本文とも一字も改変せず verbatim 収録
  - 宛先実測正本: staging PR `#1739`（`2ca63ac4c87d0236ebd3843a63c16e0b1874cec4`）
- **非公開管理**: `hold 48 件` は件数のみ（対象名・内容は一切非掲載）。

---

## 1. 投稿先カテゴリ・重複投稿防止チェック（投稿直前に実施）

| 項目 | 値 |
| --- | --- |
| プラットフォーム | Percona Community Forum（Discourse） |
| 親カテゴリ / カテゴリ名 | `postgresql` / **`pg-stat-monitor`**（カテゴリ ID: **`69`**） |
| 投稿先 URL | https://forums.percona.com/c/postgresql/pg-stat-monitor/69 |
| ログイン要否 | **要ログイン（Forum アカウント必須）** |
| タイトル SHA-256（verbatim 検証） | `4e5e749f3f2d46111a04f586c3d765309180735e86909dc3eb0256fd353170f6` |
| 本文 SHA-256（verbatim 検証） | `4ed5bdc4170e6be33322da480e54ade0798571bb350905e73f628a8a5f323a2c` |

### 重複投稿防止の確認項目
- [ ] 投稿直前に https://forums.percona.com/search.json?q=pgextwin+category%3A69 で既存トピックが 0 件であることを再確認する。
- [ ] 投稿直前に https://forums.percona.com/search.json?q=windows+category%3A69 で類似の Windows x64 ビルド案内スレッドが存在しないことを再確認する。
- [ ] 投稿直前に percona/pg_stat_monitor（GitHub Issues）および Percona Jira（PG プロジェクト、ログイン後）で同一内容の重複起票が無いことを確認する。
- [ ] 本パックは新規トピック 1 件のみ投稿する（複数カテゴリへのクロスポスト禁止）。

---

## 2. コピー即投稿用テキスト（PR `#1722` から一字も改変せず verbatim）

### タイトル

```text
[Info] Unofficial Windows x64 builds & compatibility notes for pg_stat_monitor (PostgreSQL 15-19)
```

### 本文

```markdown
Hello pg_stat_monitor maintainers,

Thank you for maintaining `percona/pg_stat_monitor`. This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `pg_stat_monitor` (`2.4.1`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: https://github.com/percona/pg_stat_monitor

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `pg_stat_monitor`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

---

## 3. 投稿後の記録項目と返信監視方法

| 記録項目 | 記入欄（実投稿後に更新） |
| --- | --- |
| 投稿 URL（Discourse トピック URL） | `[未投稿]` |
| 投稿日時（JST・秒まで） | `[未投稿]` |
| 投稿アカウント名 | `[未投稿]` |
| 返信監視方法 | Discourse の **Watching / Tracking** 通知を有効化 ＋ 投稿後 **24 時間・72 時間・7 日後** に返信・リアクション・モデレーション状態を確認 |
| 初動ステータス（承認/質問/修正依頼/辞退等） | 未投稿 |

- **対応方針**: メンテナから掲載辞退・削除要望・表記修正依頼があった場合は議論せず速やかに尊重し、オーナーへ報告する。
