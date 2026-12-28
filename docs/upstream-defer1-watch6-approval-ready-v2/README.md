# 上流連絡 defer 1件＋watch 6件 承認提示用 最終清書・ライブ点検パック（v2）

- **状態**: 承認提示準備完了（**defer 0/1 → 1/1 提示準備・watch 0/6 → 6/6 提示準備、合計 7/7 件** / **上流承認 0/79・実送信 0/79 維持**）
- **全体 79 件における位置づけ**: ready 24件（`#1722` で清書完了）＋ **defer 1件・watch 6件（本パック 7件）** ＋ 保留 48件（内容非公開・件数のみ計上）＝ **79件固定**（分母・ゲート・未完了項目の新規追加なし）
- **厳守事項**: 実送信・実投稿・正式収録・公開・署名・マージ禁止。既存 PR（`#1667`・`#1675`・`#1722`）とはディレクトリ・内容とも重複させず、現在のライブ公開実態へ整合させた承認提示専用入力として整備しています。

## 件数内訳（合計 7 件・全件デフォルト未送信／条件成立＋オーナー明示承認時のみ）

| 区分 | 件数 | 対象 ID / 宛先 | ライブ実測状態（2026-12-28） | 既定の扱い |
| --- | ---: | --- | --- | --- |
| **defer（貢献・報告型）** | **1 件** | `CONTRIBUTION-04`（`CartoDB/odbc_fdw`） | リポジトリ `archived: true` 継続 / ライブフィード `odbc_fdw` `0.5.2.3`（PG 15-19）収録済み | **送信しない**（アーカイブ解除または公式後継リポジトリ確定時のみ解禁） |
| **watch 公開プール（許可取得型）** | **4 件** | `EnterpriseDB/sslutils#25` / `adunstan/file_text_array_fdw#6` / `pgroonga/pgroonga#1078` / `theory/pg-semver#82`（※正本プール `PERMISSION-05/34/43/45` との 1対1 紐付けはオーナー私的マスタでのみ確定） | 全4スレッド `open` / 全4拡張ともライブフィード未収録・`site/data/not-included.json` 保留中 | **監視継続・新規スレッド禁止**（オーナー承認時のみ既存スレッドへ返信） |
| **watch 非公開（許可取得型）** | **2 件** | `PERMISSION-20` / `PERMISSION-24`（`PRIVATE_MASTER_MASKED`） | 私的マスタ未開示（実名推測禁止） | **監視継続・新規連絡禁止**（私的マスタ照合＋オーナー承認時のみ既存スレッドへ返信） |
| **合計** | **7 件** | `defer 1 + watch 6` | 全件ライブ照合済み | **上流承認 0/79・実送信 0/79 維持** |

## `#1667` 正本からの主なアップデート（ライブ整合・承認提示化）

1. **`CONTRIBUTION-04`（defer 1件）の `#1722` 基準統一**: `https://github.com/pgextwin/build` リンクおよびライブ署名済みフィード実測版 **`0.5.2.3`** を明記し、過剰約束 `"immediately"` → **`"promptly"`** へ修正・非公式 Windows ビルドの不具合受付窓口を `pgextwin` 側と明示しました。
2. **watch 公開 4件のライブ実測反映**: 4スレッドすべての最新 `open` 状態・最終更新日時・コメント数および `site/data/not-included.json` 保留実在を確認し、日本語オーナー承認提示カード（判断基準・禁止事項・使用条件）を全件へ付与しました。
3. **watch 非公開 2件のマスキング厳守**: `PRIVATE_MASTER_MASKED` を維持し、私的マスタ照合後にのみ埋める明示プレースホルダとオーナー承認提示カードを整備しました。

## 収録ファイル

- `docs/upstream-defer1-watch6-approval-ready-v2/README.md`（本サマリー）
- `docs/upstream-defer1-watch6-approval-ready-v2/UPSTREAM-DEFER1-WATCH6-APPROVAL-PRESENTATION-V2.md`（全7件の日本語オーナー承認提示カード＋最終英文）
- `docs/upstream-defer1-watch6-approval-ready-v2/upstream-defer1-watch6-approval-ready-v2.jsonl`（全7件の機械可読レコード）
- `docs/upstream-defer1-watch6-approval-ready-v2/test_upstream_defer1_watch6_approval_ready_v2.py`（件数・ライブフィード＆`not-included.json` 照合・品質規約・未送信維持を検証する unittest）

## 検証コマンド

```bash
python3 -m unittest discover -s docs/upstream-defer1-watch6-approval-ready-v2 -p 'test_*.py' -v
```
