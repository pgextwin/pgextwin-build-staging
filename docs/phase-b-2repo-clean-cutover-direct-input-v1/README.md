# clean切替 Phase B 2リポ（build / catalog）G1最終確認後・直接入力パック

## 切替理由（重複確認結果）
- 優先依頼であった `plpgsql_check` 正式判定5枠（PG15-19）の直接入力ready化は、既存openドラフトPR（`#651` `f5fdd6ea`、`#723` `a43b9254`、`#802` `b3e1f145`、`#880` `ea34571c`、`#931`–`#936`、`#1075` `d753b276`）と重複するため着工せず、指示どおり **clean切替 Phase B 2リポ直接入力パック** へ切り替えました。
- 既存open PRに Phase B 2リポ切替（旧 `-dev` 改名・非公開化＋clean候補 `build`/`catalog` 改名・Public化）の直接入力パックは存在しないことを確認済みです。

## 4リポジトリ実測状態（2026-12-27）

| 区分 | リポジトリ | ID | 現状 visibility | default branch | 実測 HEAD SHA | Phase B 切替後 |
|---|---|---|---|---|---|---|
| 旧 build | `pgextwin/build` | `1405931353` | `public` | `main` | `854efcd52d2b10c0478fd1290a7a6b87874f744a` | `pgextwin/build-dev` (`private`) |
| 旧 catalog | `pgextwin/catalog` | `1405939279` | `public` | `main` | `69cebbe314d2f0ae44406d215c6184c30ded020b` | `pgextwin/catalog-dev` (`private`) |
| clean build 候補 | `pgextwin/build-clean-candidate` | `1512723678` | `public`（実測済み） | `main` | `f285ef1c57b9bc5035a545d015216cee22e2f301` | `pgextwin/build` (`public`) |
| clean catalog 候補 | `pgextwin/catalog-clean-candidate` | `1512723737` | `private` | `main` | `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7` | `pgextwin/catalog` (`public`) |

- 改名衝突確認: `pgextwin/build-dev`・`pgextwin/catalog-dev` ともに未存在（404）を確認済み。

## 分子の見込みと実行条件
- **本ドラフトPR単体**: **Phase B 0/2 維持**（増分0。リポジトリ改名・公開化・非公開化・削除は一切未実行）。
- **G1最終確認後のMuse実行**: `phase-b-cutover-commands.sh --g1-confirmed --execute` を実行し、4リポジトリのID・visibility照合が完了した時点で **Phase B 0/2 → 2/2** に到達します。
- 関連参照: `#1186`（cleanペア検証）、`#1297`（clean catalog初期コミット監査）、`#1307`（Phase B公開後SEO 6経路入力）。
- 新規ゲート・新分母の追加なし。
