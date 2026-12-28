# `pg_stat_monitor`（`CONTRIBUTION-14`）宛先確定用 事実確認入力

- **進捗位置づけ**: `pg_stat_monitor宛先確定入力 1/1 件`（実送信・投稿は未実施、宛先はオーナー確定まで保留）
- **対象案件**: `percona/pg_stat_monitor`（`CONTRIBUTION-14` / ready 24 件内の保留 1 件）
- **英文方針**: PR `#1722` の最終英文は一切変更しません。
- **非公開管理**: `hold 48 件` は件数のみ（内容・対象名は非掲載）。
- **実測日**: `2026-12-28`（GitHub REST / GraphQL API・公式 README / `CONTRIBUTING.md`・Percona Community Forum Discourse API・HTTP ステータス実測）

---

## 1. リポジトリ前提実測（`percona/pg_stat_monitor`）

| 項目 | 実測値 |
| --- | --- |
| リポジトリ | `percona/pg_stat_monitor`（`archived: false`, `disabled: false`, `default_branch: main`） |
| GitHub Issues (`hasIssuesEnabled`) | **`true`**（オープン Issue は `1 件` のみ: `#868`） |
| GitHub Discussions (`hasDiscussionsEnabled`) | **`false`**（カテゴリ 0 件・スレッド 0 件） |
| 公式ドキュメント (`homepage`) | https://docs.percona.com/pg-stat-monitor/（HTTP `200`） |
| 公式 README / `CONTRIBUTING.md` の案内先 | バグ報告・機能要望 → **Percona Jira (`PG`)** ／ 経験フィードバック・質問・議論 → **Percona Community Forum (`pg-stat-monitor`, category 69)** |

---

## 2. 宛先候補（最大 3 件）と推奨順位

| 推奨順位 | 候補窓口 | URL（HTTP 実測） | 公式根拠 | 既存スレッド有無（実測） | 推奨理由・注意点 |
| ---: | --- | --- | --- | --- | --- |
| **1 位（推奨）** | **Percona Community Forum（`pg_stat_monitor` 専用カテゴリ / ID `69`）** | https://forums.percona.com/c/postgresql/pg-stat-monitor/69（HTTP `200`） | 公式 `README.md`（「Support, discussions and forums」節）および `CONTRIBUTING.md`（1 番目）が、フィードバック・議論の公式窓口として明記。 | `pgextwin` 検索: **`0 件`** ／ `windows` 検索: **`0 件`**（カテゴリ内最近トピック `17 件`） | 今回の連絡はバグ報告や機能要望ではなく「非公式 Windows x64 ビルド・互換性メモの情報共有」であり、Forum の趣旨と完全に合致する。Jira チケットのトリアージ負荷を増やさず、メンテナ・コミュニティ双方に丁寧な共有ができる。投稿には Forum アカウントログインが必要。 |
| **2 位** | **Percona Jira Issue Tracker（`PG` プロジェクト）** | https://perconadev.atlassian.net/jira/software/c/projects/PG/list（HTTP `200`） | 公式 `README.md`（「How to contribute」節）および `CONTRIBUTING.md`（「Submit a bug report or a feature request」節）が、バグ報告・改善提案・機能要望の正式トラッカーとして指定。 | Jira 側はアカウントログイン前提のため公開 API 未認証検索は対象外（`CONTRIBUTING.md` に旧 URL `jira.percona.com/projects/PG/issues` の記載あり）。 | 正式な開発チケット窓口だが、本来は再現手順・影響バージョン等を伴う不具合・要望向け。情報共有のみの連絡を新規チケット化するとトリアージ負担になる懸念があるため 2 位とする。 |
| **3 位** | **GitHub Issues（`percona/pg_stat_monitor`）** | https://github.com/percona/pg_stat_monitor/issues（HTTP `200`） | リポジトリ設定上は `hasIssuesEnabled: true` だが、公式 `README.md` / `CONTRIBUTING.md` はバグ・要望を Jira、議論を Forum へ誘導している。 | `pgextwin` 検索: **`0 件`** ／ `windows` 検索: `6 件`（すべて closed の CI Action 更新 PR で Windows ビルド議論ではない）／ オープン Issue は `1 件`（`#868`）のみ。 | 技術的には起票可能だが、公式が案内する主要窓口（Forum / Jira）から外れている。運用実態としてもオープン Issue が 1 件のみと補助的であるため、優先度は最も低い。 |

---

## 3. オーナー確認用まとめ

- **推奨案**: **1 位の Percona Community Forum（`pg_stat_monitor` 専用カテゴリ）**を `CONTRIBUTION-14` の送信先に確定する。
- **保留解除の条件**: オーナーが 1〜3 位のいずれかを宛先として明示承認した場合にのみ、`ready 24` 台帳上の保留（`hold_destination_pending`）を解除して実行対象へ組み込む（現時点では未承認・未送信のまま維持）。
- **全体件数メモ**: ready `24 件`（Day 1 パイロット `3` ＋ Day 2 翌日 `20` ＋ 本保留 `1`）／ 対象外（defer `1`・watch `6`・hold `48`）。
