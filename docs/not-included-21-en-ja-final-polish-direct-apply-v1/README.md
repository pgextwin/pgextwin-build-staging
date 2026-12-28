# 非収録21件 EN/JA 最終清書・直接適用入力パック

- **対象範囲**: 非収録未表示 21 件（EN/JA 計 42 表示、`semver`〜`pg_net`）
- **配置先**: `pgextwin/catalog` の `site/data/not-included.json`（Phase B 切替後の現行フラット `items[]` スキーマに準拠、観測 blob SHA: `a4d0cb83b164ea29d2db0743975a04c89134264f`）
- **既存 PR #1625 との重複確認・差分**:
  - PR `#1625`（`docs/not-included-21-cutover-direct-apply-v1/`）は Phase B 切替前の旧 `cli-unsupported` / `officialLabel` スキーマ向けパッチであり、かつ清書前ドラフト文面（`plpgsql_sec` の誤字「対象バイト」等）を含んでいた。
  - 本パックは `#1625` のファイルを一切改変せず、別ディレクトリで **Phase B 切替後の実スキーマ（5公開フィールド: `id`・`displayName`・`reason`・`lastReviewedOn`・`officialUrl`）** に整合した EN/JA 最終清書済み直接適用入力を提供する。
- **公開可能項目のみ・非捏造**: 私的マスタの転記や未確認事実の追加は行わず、`lastReviewedOn`（`2026-12-21`）および全 21 件の公式 URL は正本からそのまま保持している。
- **適用可能になる分子**: 非収録実表示 **8/29件 → Muse 適用後に 29/29件**（実ページ切替 `0/21件` は Muse 側で維持）。

## 主な EN/JA 清書・誤記修正ポイント

1. **`plpgsql_sec`（JA 誤記修正）**: ドラフト文面の「対象バイトの適用条件」を EN（`those binaries`）と整合する「**対象バイナリの適用条件**」へ修正。
2. **表記統一（全 21 件）**: ユーザー向け文面中の略記 `PG18` / `PG19` / `PG15〜19` を `PostgreSQL 18` / `PostgreSQL 19` / `PostgreSQL 15〜19` へ統一し、EN/JA 双方の句読点・スペース・語調を整形。
3. **不自然な直訳・社内表現の解消**: `hll`（「審査したソース版は対象にできますが」→「ソースリリースは公開されていますが」）、`sslutils`（「次の構成に収録しません」→「権利者の確認が完了するまで収録を見合わせています」）、`pg_net`（「コンパイルが停止します」→「コンパイルできません」）等を公開サイト向けの自然な表現へ清書。

## 収録ファイル

- `not-included-21-final-polish.json`: Muse 即適用用の構造化 JSON（公開可能 5 フィールドのみ、`items[]` 21 件）
- `not-included-21-display-preview.md`: 全 21 件の EN/JA 目視確認テーブル
- `test_not_included_21_final_polish.py`: スキーマ・件数・公開フィールド限定・誤記排除・URL 形式のユニットテスト
