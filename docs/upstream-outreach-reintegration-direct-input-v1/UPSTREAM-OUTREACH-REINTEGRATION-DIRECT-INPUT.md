# 上流連絡 再統合直接入力（正式収録判断連動・79件正本照合版）

- **作成日**: `2026-12-29`
- **ステータス**: staging ドラフト直接入力（**`pgextwin/catalog`・`pgextwin/build` 無変更・新規公開文面起草なし・正式収録/公開/署名/マージ/上流送信なし**）
- **進捗分子**: 内部「上流連絡 再統合直接入力」**`0/1 → 1/1`**。親「上流連絡 承認 **`24/79`**」・親「上流連絡 実送信 **`24/79`**」（残 `defer 0/1`・`watch 0/6`・`hold 0/48`）は不変（新規分母・新規ゲートの追加なし）。
- **参照正本**: 既存 79/79 公開安全文面パック `#1092`（HEAD `277b1be364247637476dc243ad9f0679f4c21434`、`privateMasterTranscribed=false`）、日本語サマリー `#1675`（HEAD `3d471b3dd1`）、収録準備 1〜5 一括判断入力 `#1889`（HEAD `24034b6ae70f57b1dbdb30b10213b7300038d98d`）、非収録 31 件正本 `catalog#33`（HEAD `030f20ae684f092b06c08577edd87559c50dc949`）。
- **公開安全性**: 個別拡張と `defer/watch/hold` の私的マスタ対応・保留理由詳細・個人連絡先は一切転記しない。

## 1. 全体件数と排他境界（`24 + 1 + 6 + 48 = 79`）

| 区分 | 件数 | 現在状態 | 再統合時の基本扱い |
|---|---:|---|---|
| 既送信済み（`ready_sent_24`） | `24` | 承認 `24/24`・実送信 `24/24` | **完了固定・再送対象から永久除外**（`set_user` 等の返信対応は別チャネル管理） |
| 残区分 `defer` | `1` | `0/1` 承認待ち | 下表の機械判定ルックアップで決定 |
| 残区分 `watch` | `6` | `0/6` 承認待ち | 下表の機械判定ルックアップで決定 |
| 残区分 `hold` | `48` | `0/48` 承認待ち | 下表の機械判定ルックアップで決定 |
| **合計** | **`79`** | **承認 `24/79`・実送信 `24/79`** | 残 `55` 件が判断連動対象 |

## 2. 収録準備 1〜5 による各宛先前提の変化と `#1092` 差し替え箇所

| 収録準備トラック | 現在状態 | 収録確定時の前提変化 | 据え置き／見送り時の前提変化 | `#1092` 既存文面の差し替え対象スロット |
|---|---|---|---|---|
| pg_statsinfo 移植 | 0/1（正式収録判断待ち） | PG18 監視セット単枠先行＋#1857 Catalog/CLI 契約前提へ更新（PG19 実験枠は対象外分離）。既存文面の対象 PG メジャー・配布構成表記を単枠 PG18 に合わせる必要あり。 | 配布実体なし（非収録「対応中」維持）。既定で保留継続、収録前提表現での送信は禁止。 | `target_pg_majors`, `package_scope_monitoring_set`, `catalog_public_url`, `notice_attribution_ref` |
| グループB候補（14/26） | 14/26（正式収録判断待ち・B4 0/5） | 既完了14件＋pg_parquet＋pg_graphql＋pg_jsonschema＋vectorscale は採用版・対象 PG 枠（PG19 非対応注記含む）・閉包 NOTICE・公開 URL が確定。wrappers はオーナー決定 2A により今回見送り・対応中維持確定済み。parquet_fdw/parquet_s3_fdw および据え置き 5 件は対象外／据え置き。 | wrappers（見送り確定）・parquet系2件・据え置き5件は配布実体なし。対象外確定項目は送信キューから除外し、据え置き項目は原則保留継続。 | `adopted_upstream_version`, `target_pg_majors_and_pg19_note`, `catalog_public_url`, `transitive_notice_ref` |
| グループC1候補（0/3） | 0/3（正式収録判断待ち） | pg_jieba（PG15-19）・zhparser（PG15-19）・pg_tokenizer（PG15-18・PG19 非対応注記および gemma2b/wiki_tocken 除外維持）の確定範囲・同梱辞書/SCWS NOTICE・公開 URL を反映。 | pg_tokenizer を据え置き分離する場合や C1 全体見送り時は、未配布前提として保留継続。 | `adopted_upstream_version`, `target_pg_majors_and_pg19_note`, `bundled_dictionary_or_scws_notice_ref`, `catalog_public_url` |
| グループA正式収録（0/3） | 0/3（正式収録判断待ち・新規準備なし） | pg_stat_kcache・pg_uuidv7（MPL-2.0 対応ソース配置含む）・pg_similarity の正式収録版・公開 URL・NOTICE を反映。 | 未配布のため保留継続。 | `adopted_upstream_version`, `mpl_corresponding_source_link_if_applicable`, `catalog_public_url`, `notice_attribution_ref` |
| odbc_fdw 正式収録更新（0/1） | 0/1（正式収録判断待ち・新規準備なし） | ShutenOishi/odbc_fdw 626e73e9（PG15-19・5パッケージ＋5 NOTICE ZIP）への更新版・公開 URL を反映。 | 現行版維持のため更新通知は保留または送信不要。 | `updated_commit_or_version`, `target_pg_majors_15_to_19`, `catalog_public_url`, `notice_attribution_ref` |

## 3. 判断結果ごとの機械判定ルックアップ表（送信可否・差し替え要否・保留継続）

| 区分 | 正式収録判断 | 送信可否 (`canSend`) | 文面差し替え要否 | 保留継続 (`holdContinuation`) | 差し替え箇所（`#1092` 参照） | 判定ルール |
|---|---|---|---|---|---|---|
| `ready_sent_24` | `ANY` | `false` | `false` | `completed_excluded_from_resend` | — | 既送信 24/24 完了済み。いかなる判断結果でも再送キューへ戻さない（返信対応は別チャネル管理）。 |
| `defer` | `include` | `true` | `true` | `release_after_asset_and_owner_approval` | `remove_defer_or_pending_phrase`, `adopted_upstream_version`, `target_pg_majors`, `catalog_public_url`, `notice_attribution_ref` | 正式収録・配布アセット・NOTICE・公開 URL 確定＋オーナー承認で送信可。既存文面の遅延・未収録前提箇所を確定値へ差し替え必須。 |
| `defer` | `defer` | `false` | `true` | `continue_hold_default` | `remove_published_claim_if_explicit_pre_notice` | 既定は保留継続（送信不可）。オーナーが据え置き前提の事前通知を明示承認した例外時のみ未配布表現へ差し替えて送信可。 |
| `defer` | `skip` | `false` | `false` | `close_out_of_scope_no_send` | — | 送信不可（対象外確定）。文面差し替え不要。 |
| `watch` | `include` | `true` | `true` | `release_after_watch_condition_cleared` | `remove_watch_or_checking_phrase`, `adopted_upstream_version`, `target_pg_majors`, `catalog_public_url`, `notice_attribution_ref` | 監視条件解消＋正式収録・配布物・NOTICE・公開 URL 確定＋オーナー承認で送信可。監視中表記を確定版・公開 URL へ差し替え必須。 |
| `watch` | `defer` | `false` | `true` | `continue_hold_default` | `remove_published_claim_if_explicit_pre_notice` | 既定は保留継続（送信不可）。オーナーが据え置き状況共有を明示承認した例外時のみ未配布・調査継続表現へ差し替えて送信可。 |
| `watch` | `skip` | `false` | `false` | `close_out_of_scope_no_send` | — | 送信不可（監視終了・対象外確定）。文面差し替え不要。 |
| `hold` | `include` | `true` | `true` | `release_only_if_private_hold_cleared_else_keep_hold` | `adopted_upstream_version`, `target_pg_majors`, `license_or_notice_ref`, `catalog_public_url` | 正式収録確定かつ非開示の保留解除要件が全充足＋オーナー承認時のみ送信可。未充足なら収録確定後も保留継続。前提差分がある箇所のみ差し替え。 |
| `hold` | `defer` | `false` | `true` | `continue_hold_default` | `remove_published_claim_if_explicit_pre_notice` | 既定は保留継続（送信不可）。保留解除＋オーナー明示承認の例外時のみ未配布前提へ差し替えて送信可。 |
| `hold` | `skip` | `false` | `false` | `close_out_of_scope_no_send` | — | 送信不可（保留解除・承認提示ともに行わない）。文面差し替え不要。 |

## 4. 送信前チェック（重複送信防止・宛先・既送信24件突合）

| ID | カテゴリ | チェック内容 | 不合格時の動作 |
|---|---|---|---|
| `PS-01` | 重複送信防止・既送信24件突合 | 送信候補の全件について、既送信 24/24 件の拡張 ID・上流リポジトリ URL・既存 Issue/Discussion URL と完全突合し、一致が 0 件であることを確認する。 | 1 件でも一致した場合は即座に送信キューから除外する。 |
| `PS-02` | 排他件数整合（24 + 1 + 6 + 48 = 79） | 既送信 24 + 残 defer 1 + 残 watch 6 + 残 hold 48 = 79 件の排他分割に重複・欠落がないことを正本マスタ（#1092 参照＋オーナー手元マスタ）で照合する。 | 件数不一致または重複がある場合は承認提示を停止して差分を解消する。 |
| `PS-03` | 宛先・チャネル健全性確認 | 宛先リポジトリが公開・非アーカイブ（Issues/Discussions 有効）であり、set_user 等の既返信・別チャネル進行中スレッドと重複しないことを確認する。 | アーカイブ済み・別チャネル管理対象は自動送信対象から除外する。 |
| `PS-04` | 既存文面（#1092）差し替え箇所の検証 | decisionLookupTable で copyReplacementRequired=true の項目について、対象 PG メジャー（PG19 非対応注記含む）・採用版・公開 URL・NOTICE 参照・未収録／遅延表現の除去がすべて反映済みであることを確認する。 | 差し替え未完了または未確定プレースホルダ残存時は送信不可。 |
| `PS-05` | 公開安全性・オーナー最終承認確認 | 送信本文に内部 hold 詳細・私的メモ・他宛先情報・ローカルパスが含まれておらず、かつオーナーの個別送信承認が得られていることを確認する。 | 公開安全性 NG または承認未取得の項目は送信しない。 |
