# Approved 16 Extensions: App Integration & Client Usage Cards (EN/JA)

Pivoted from overlapping disaster-drill/recovery request (`#1993` `93fc854b2713166e65bcb2e8d6233f23626c5fc6`, `#2021` `1c235adc5144342dccf94950c36e5ab095f5093c`).
Covers application-side integration patterns and client-handling essentials for the 16 approved extensions (32 EN/JA units).

- **Scope**: Approved 16 extensions only (`approved_16`). Excludes non-included 23, in-progress 2, `hold 48`, and private `watch 2`.
- **Authoring role**: Gemini App Task draft input.
- **Placeholders**: 0 (grounded strictly in verified `#1964` / `#1960` versions and PostgreSQL majors).
- **Guards**: Staging draft PR only. No formal inclusion, publication, merge, signing, upstream outreach, rename, visibility change, deletion, billing, new denominator, or new gate.

## hll (`2.21` / `PG18`)

- **EN**: When integrating client applications with hll 2.21 (PG18), keep sketch creation and union logic inside SQL views or well-defined query helpers. Client-handling note: treat returned estimates as approximate counts and document margin expectations for BI consumers. Keep connection credentials and unverified assumptions out of application logs and docs.
- **JA**: hll 2.21（対応: PG18）をクライアントアプリから連携利用する際は、スケッチ生成・結合処理を SQL ビューや共通クエリ関数へ集約する。利用側での注意点: 戻り値を近似件数として扱い BI 利用側へ誤差前提を共有すること。接続認証情報や未検証の前提はアプリログ・手順書へ出力しないこと。

## icu_ext (`1.11.0` / `PG18`)

- **EN**: When integrating client applications with icu_ext 1.11.0 (PG18), specify collation expectations explicitly in application queries rather than relying on implicit defaults. Client-handling note: verify client drivers use UTF-8 encoding consistently when sending multilingual filters. Keep connection credentials and unverified assumptions out of application logs and docs.
- **JA**: icu_ext 1.11.0（対応: PG18）をクライアントアプリから連携利用する際は、暗黙の既定値に頼らずアプリクエリ側で照合順序前提を明示する。利用側での注意点: 多言語条件送信時にクライアントドライバが一貫して UTF-8 を使うこと。接続認証情報や未検証の前提はアプリログ・手順書へ出力しないこと。

## odbc_fdw (`0.5.2.3 (rev 2)` / `PG15–19`)

- **EN**: When integrating client applications with odbc_fdw 0.5.2.3 (rev 2) (PG15–19), wrap foreign-table access behind narrow service queries with explicit column lists and timeouts. Client-handling note: handle transient remote-source errors gracefully inside caller retry logic. Keep connection credentials and unverified assumptions out of application logs and docs.
- **JA**: odbc_fdw 0.5.2.3 (rev 2)（対応: PG15–19）をクライアントアプリから連携利用する際は、取得列を絞った参照クエリとタイムアウト設定で外部テーブルを扱う。利用側での注意点: 外部ソース側の一時エラーをアプリ側の再試行制御で適切に扱うこと。接続認証情報や未検証の前提はアプリログ・手順書へ出力しないこと。

## pg_graphql (`1.6.3` / `PG15–18`)

- **EN**: When integrating client applications with pg_graphql 1.6.3 (PG15–18), use persisted/reviewed GraphQL operations with explicit pagination limits from client apps. Client-handling note: handle schema-introspection updates cleanly during staged API deployments. Keep connection credentials and unverified assumptions out of application logs and docs.
- **JA**: pg_graphql 1.6.3（対応: PG15–18）をクライアントアプリから連携利用する際は、クライアントからページング上限付きのレビュー済み GraphQL クエリを使う。利用側での注意点: API 段階展開時のスキーマ取得更新へクライアントが追随できること。接続認証情報や未検証の前提はアプリログ・手順書へ出力しないこと。

## pg_hashids (`1.2.1` / `PG18`)

- **EN**: When integrating client applications with pg_hashids 1.2.1 (PG18), standardize one shared ID encoding contract across backend APIs and database queries. Client-handling note: validate external string format at API boundaries before passing values to decode functions. Keep connection credentials and unverified assumptions out of application logs and docs.
- **JA**: pg_hashids 1.2.1（対応: PG18）をクライアントアプリから連携利用する際は、バックエンド API と DB クエリ間で単一の ID エンコード契約を統一する。利用側での注意点: デコード呼び出し前に API 境界で外部文字列形式を検証すること。接続認証情報や未検証の前提はアプリログ・手順書へ出力しないこと。

## pg_jieba (`2.0.1` / `PG15–19`)

- **EN**: When integrating client applications with pg_jieba 2.0.1 (PG15–19), sanitize user-entered Chinese search text and send parameterized queries from client services. Client-handling note: align application search-highlighting logic with the configured tokenizer behavior. Keep connection credentials and unverified assumptions out of application logs and docs.
- **JA**: pg_jieba 2.0.1（対応: PG15–19）をクライアントアプリから連携利用する際は、ユーザー入力の中国語検索語を整形しパラメータ化クエリで送信する。利用側での注意点: アプリ側の強調表示処理を設定済みトークナイザ挙動と揃えること。接続認証情報や未検証の前提はアプリログ・手順書へ出力しないこと。

## pg_jsonschema (`0.3.4` / `PG15–18`)

- **EN**: When integrating client applications with pg_jsonschema 0.3.4 (PG15–18), mirror validation rules in API docs so clients can pre-check payloads before database writes. Client-handling note: map constraint-rejection errors to clear user-facing validation messages without exposing internals. Keep connection credentials and unverified assumptions out of application logs and docs.
- **JA**: pg_jsonschema 0.3.4（対応: PG15–18）をクライアントアプリから連携利用する際は、DB 書込前にクライアント側で事前確認できるよう検証ルールを API 仕様へ反映する。利用側での注意点: 内部情報を出さずに制約拒否エラーを利用者向けメッセージへ変換すること。接続認証情報や未検証の前提はアプリログ・手順書へ出力しないこと。

## pg_parquet (`0.6.2` / `PG18`)

- **EN**: When integrating client applications with pg_parquet 0.6.2 (PG18), decouple user-facing requests from long-running Parquet import/export tasks via background jobs. Client-handling note: document output schema types and file-naming conventions for downstream analytics consumers. Keep connection credentials and unverified assumptions out of application logs and docs.
- **JA**: pg_parquet 0.6.2（対応: PG18）をクライアントアプリから連携利用する際は、長時間の Parquet 入出力は非同期ジョブ化しユーザー応答経路から分離する。利用側での注意点: 後続分析利用先向けに出力列型とファイル命名規約を明示すること。接続認証情報や未検証の前提はアプリログ・手順書へ出力しないこと。

## pg_similarity (`1.0` / `PG15–19`)

- **EN**: When integrating client applications with pg_similarity 1.0 (PG15–19), normalize input strings consistently in caller code before invoking similarity functions. Client-handling note: expose score ordering clearly and treat thresholds as tunable application settings. Keep connection credentials and unverified assumptions out of application logs and docs.
- **JA**: pg_similarity 1.0（対応: PG15–19）をクライアントアプリから連携利用する際は、類似度関数呼び出し前に入力文字列の正規化をアプリ側で統一する。利用側での注意点: スコア順位を明確に扱い閾値をアプリ側の調整可能設定にすること。接続認証情報や未検証の前提はアプリログ・手順書へ出力しないこと。

## pg_stat_kcache (`2.3.2` / `PG15–19`)

- **EN**: When integrating client applications with pg_stat_kcache 2.3.2 (PG15–19), restrict dashboard clients to read-only monitoring queries over stats views. Client-handling note: handle stats-reset gaps gracefully in charting clients without treating drops as errors. Keep connection credentials and unverified assumptions out of application logs and docs.
- **JA**: pg_stat_kcache 2.3.2（対応: PG15–19）をクライアントアプリから連携利用する際は、ダッシュボード利用は統計ビューへの参照専用クエリに限定する。利用側での注意点: 統計リセット時の欠測をエラー扱いせずグラフ表示側で吸収すること。接続認証情報や未検証の前提はアプリログ・手順書へ出力しないこと。

## pg_statsinfo (`18.0` / `PG18`)

- **EN**: When integrating client applications with pg_statsinfo 18.0 (PG18), consume snapshot metrics through scheduled read-only reporting integrations. Client-handling note: align client timezone formatting with the recorded snapshot timestamp baseline. Keep connection credentials and unverified assumptions out of application logs and docs.
- **JA**: pg_statsinfo 18.0（対応: PG18）をクライアントアプリから連携利用する際は、スナップショット指標は定期実行の参照系レポート連携から利用する。利用側での注意点: クライアント側の時刻表示を格納スナップショットの時刻基準と揃えること。接続認証情報や未検証の前提はアプリログ・手順書へ出力しないこと。

## pg_tokenizer (`0.1.1` / `PG15–18`)

- **EN**: When integrating client applications with pg_tokenizer 0.1.1 (PG15–18), pass normalized UTF-8 text batches through dedicated ingestion workers. Client-handling note: version-tag client preprocessing changes alongside extension pipeline updates. Keep connection credentials and unverified assumptions out of application logs and docs.
- **JA**: pg_tokenizer 0.1.1（対応: PG15–18）をクライアントアプリから連携利用する際は、正規化済み UTF-8 テキストを専用取込ワーカーからバッチ投入する。利用側での注意点: 拡張パイプライン更新と合わせてクライアント側前処理変更も版管理すること。接続認証情報や未検証の前提はアプリログ・手順書へ出力しないこと。

## pg_uuidv7 (`1.8.0` / `PG15–19`)

- **EN**: When integrating client applications with pg_uuidv7 1.8.0 (PG15–19), treat UUIDv7 values as opaque canonical UUID strings in client models and APIs. Client-handling note: avoid leaking sensitive business semantics into client-side timestamp parsing assumptions. Keep connection credentials and unverified assumptions out of application logs and docs.
- **JA**: pg_uuidv7 1.8.0（対応: PG15–19）をクライアントアプリから連携利用する際は、クライアントモデル・API 上で UUIDv7 を標準 UUID 文字列として扱う。利用側での注意点: クライアント側の時刻解析前提へ業務上の機密仕様を依存させないこと。接続認証情報や未検証の前提はアプリログ・手順書へ出力しないこと。

## sqlite_fdw (`2.5.0` / `PG18`)

- **EN**: When integrating client applications with sqlite_fdw 2.5.0 (PG18), route application reads through scoped views with explicit filters and read-only intent. Client-handling note: plan client caching or short timeouts if external SQLite files refresh periodically. Keep connection credentials and unverified assumptions out of application logs and docs.
- **JA**: sqlite_fdw 2.5.0（対応: PG18）をクライアントアプリから連携利用する際は、条件を絞った参照用ビュー経由でアプリから外部テーブルへアクセスする。利用側での注意点: SQLite 元ファイルの定期更新に備えキャッシュまたは短めのタイムアウトを設けること。接続認証情報や未検証の前提はアプリログ・手順書へ出力しないこと。

## vectorscale (`0.9.1` / `PG15–18`)

- **EN**: When integrating client applications with vectorscale 0.9.1 (PG15–18), enforce matching embedding model version and vector dimension in client write/query paths. Client-handling note: surface similarity-search timeouts cleanly with safe fallback results when needed. Keep connection credentials and unverified assumptions out of application logs and docs.
- **JA**: vectorscale 0.9.1（対応: PG15–18）をクライアントアプリから連携利用する際は、クライアントの書込・検索経路で埋め込みモデル版と次元数の一致を強制する。利用側での注意点: 必要に応じて安全な代替結果付きで検索タイムアウトを扱うこと。接続認証情報や未検証の前提はアプリログ・手順書へ出力しないこと。

## zhparser (`2.3` / `PG15–19`)

- **EN**: When integrating client applications with zhparser 2.3 (PG15–19), send parameterized Chinese search queries using consistent UTF-8 encoding from app tiers. Client-handling note: keep search-UI pagination and empty-result messages aligned with SCWS tokenization behavior. Keep connection credentials and unverified assumptions out of application logs and docs.
- **JA**: zhparser 2.3（対応: PG15–19）をクライアントアプリから連携利用する際は、アプリ層から一貫した UTF-8 とパラメータ化クエリで中国語検索を実行する。利用側での注意点: 検索 UI のページング・0件表示を SCWS トークン化挙動と整合させること。接続認証情報や未検証の前提はアプリログ・手順書へ出力しないこと。
