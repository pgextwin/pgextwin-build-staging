# 上流連絡 ready 24件 英文最終清書・ライブ事実照合パック（v2）

- **状態**: 英文最終清書・ライブ照合完了（**ready 24件 英文最終清書 `0/24 → 24/24`** / **上流承認 `0/79`・実送信 `0/79` 維持**）
- **厳守事項**: 実送信・上流投稿・Issue/Discussion 作成・正式収録・公開・実署名・マージ・改名・公開範囲変更・削除・SEO 実登録・外部提出なし。新規分母・ゲート・未完了項目の追加なし。保留対象案件の内容は一切含めません。

## 正本照合と主な修正点（全 24/24 件：`CONTRIBUTION-01..03`, `CONTRIBUTION-05..25`）

既存の準備済み文案（PR `#1666` 正本）を現在の公開ライブ実態（署名済みカタログフィード `https://pgextwin.github.io/catalog/feed/v1/current.json`・`https://github.com/pgextwin/catalog`・`https://github.com/pgextwin/build`・全24上流リポジトリ API）と照合し、以下の4点を全件修正・清書しました。

1. **事実誤認の修正（24/24 件）**:
   - 旧文案は `https://github.com/pgextwin/catalog` のみを記載しており、バイナリ構築元との役割分担が曖昧でした。**Catalog & CLI**（`https://pgextwin.github.io/catalog/`・`https://github.com/pgextwin/catalog`）と **Build recipes & Windows x64 binaries**（`https://github.com/pgextwin/build`）を明確に分離記載し、ライブ署名済みフィードから実測した各拡張の **公開バージョン** を全24件へ明記しました。
2. **過剰な約束表現の除去（24/24 件）**:
   - 旧文案の `"we will respect that immediately"`（即時保証）を現実的かつ誠実な **`"we will respect that promptly"`** へ修正し、非公式 Windows ビルド起因の問い合わせは `pgextwin` 側で引き受ける旨（`"no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories."`）を明記しました。
3. **件名の不整合・可読性修正（4 件＋全 24 件統一）**:
   - リポジトリ名と SQL 拡張名が異なる4件（`roaringbitmap`・`powa`・`http`・`anon`）の連続括弧 `repo (sql) (PostgreSQL 15-19)` を `repo / sql (PostgreSQL 15-19)` へ整理しました。
   - チャネル別件名規則（GitHub Issues 21件・GitLab Work Items 1件は `[Info]` 付き、GitHub Discussions 2件は `[Info]` なし）を維持しました。
4. **宛先・リンク・PG 対応範囲のライブ実測確認（24/24 件）**:
   - 全24件の上流リポジトリが未アーカイブ・未改名・指定チャネル有効（GitHub API OK / GitLab HTTP 200）、`pgextwin` 公開3URLすべて HTTP 200、ライブ署名済みフィードの PG メジャー範囲（`PostgreSQL 15-19` 21件、`PostgreSQL 15-18` 3件：`pg_failover_slots`・`pg_store_plans`・`pg_variables`）および公開バージョンと 24/24 件完全一致を確認しました。

## 収録ファイル

- `docs/upstream-ready24-english-final-live-verified-v2/README.md`（本サマリー）
- `docs/upstream-ready24-english-final-live-verified-v2/upstream-ready24-english-final-v2.jsonl`（24件の機械可読・即送信可能な最終英文データ）
- `docs/upstream-ready24-english-final-live-verified-v2/UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md`（24件のそのまま転記できる最終英文一覧）
- `docs/upstream-ready24-english-final-live-verified-v2/test_upstream_ready24_english_final_v2.py`（ライブフィード照合・公開URL HTTP 200・品質規約・未送信維持を検証する unittest）

## 検証コマンド

```bash
python3 -m unittest discover -s docs/upstream-ready24-english-final-live-verified-v2 -p 'test_*.py' -v
```
