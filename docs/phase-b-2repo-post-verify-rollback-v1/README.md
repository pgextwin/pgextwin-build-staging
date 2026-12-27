# clean切替 Phase B 2リポ 事後検証・ロールバック手順パック

- **前提・参照PR（重複回避）**: 切替コマンド本体はドラフトPR `#1308`（HEAD `c329c6a31049e1f79bdb1279d6179aba3e90262e`）で完了済みのため再作成せず参照のみとします。本パックは `#1308` 実行後の **事後検証チェックリスト・読み取り専用検証スクリプト** と **失敗時ロールバック手順（中断点別分岐）** に特化しています。
- **分子の見込み**:
  - 本パック単体: **Phase B 0/2 維持**（増分0。実改名・公開化・非公開化・削除は一切未実行）。
  - G1オーナー最終確認後にMuse側が `#1308` の切替を実行し、本パックの事後検証が全項目合格した時点で **Phase B 0/2 → 2/2** へ進みます。

## 4リポジトリ実測ベースライン（2026-12-27）

| 区分 | 切替前リポジトリ | 不変ID | 切替前 visibility | `archived` | `has_pages` | 実測 HEAD SHA | 切替後ターゲット |
|---|---|---|---|---|---|---|---|
| 旧 build | `pgextwin/build` | `1405931353` | `public` | `false` | `false` | `854efcd52d2b10c0478fd1290a7a6b87874f744a` | `pgextwin/build-dev` (`private`) |
| 旧 catalog | `pgextwin/catalog` | `1405939279` | `public` | `false` | `true` (`https://pgextwin.github.io/catalog/`) | `69cebbe314d2f0ae44406d215c6184c30ded020b` | `pgextwin/catalog-dev` (`private`) |
| clean build 候補 | `pgextwin/build-clean-candidate` | `1512723678` | `public` | `false` | `false` | `01b8be6266b5054ec5f5f695828309f8c1e22beb` | `pgextwin/build` (`public`) |
| clean catalog 候補 | `pgextwin/catalog-clean-candidate` | `1512723737` | `private` | `false` | `false` | `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7` | `pgextwin/catalog` (`public`) |

## 事後検証チェックリスト（合格条件）

1. **ID不変性・名称・visibility**:
   - `pgextwin/build-dev`: `id == 1405931353`, `private == true`, `visibility == "private"`
   - `pgextwin/build`: `id == 1512723678`, `private == false`, `visibility == "public"`
   - `pgextwin/catalog-dev`: `id == 1405939279`, `private == true`, `visibility == "private"`
   - `pgextwin/catalog`: `id == 1512723737`, `private == false`, `visibility == "public"`
   - 旧候補名 `pgextwin/build-clean-candidate`・`pgextwin/catalog-clean-candidate` が新名称へリダイレクトまたは404（衝突なし）であること。
2. **HEAD不変性**: 切替直前に取得した各リポジトリの `main` HEAD SHA が、改名・visibility変更後も一致していること（意図しない履歴欠損なし）。
3. **Pages・参照URL・設定**:
   - `pgextwin/catalog`（ID `1512723737`）で GitHub Pages が有効化され、`https://pgextwin.github.io/catalog/`（EN/JA・非収録29/29）が HTTP 200 で応答すること。
   - `pgextwin/catalog-dev`（ID `1405939279`, `private`）から旧公開Pagesが露出していないこと。
   - SEO `#1307` の `noindex` → `index,follow` 切替・`robots.txt` / `sitemap.xml` 適用へ引き継げる状態であること。
4. **アーカイブ非公開化／削除判断（自動実行禁止）**:
   - `pgextwin/build-dev`・`pgextwin/catalog-dev` は事後検証合格およびロールバック猶予期間の終了まで **非公開のまま保持** し、自動削除は行わない。
   - 保持方針（アーカイブ化 vs 削除）は、事後検証全項目合格後にオーナーが明示判断する（推奨: まず `archived=true` で保全し、削除は別途明示承認後）。

## 読み取り専用検証スクリプト（dry-run）

```bash
# 切替前の現状ベースライン照合（読み取り専用）
python3 docs/phase-b-2repo-post-verify-rollback-v1/verify_phase_b_readonly.py --mode pre-cutover

# #1308 実行後の事後検証（読み取り専用）
python3 docs/phase-b-2repo-post-verify-rollback-v1/verify_phase_b_readonly.py --mode post-cutover
```

## 失敗時ロールバック手順（中断点別分岐）

詳細なコマンド列と再開条件は `phase-b-post-verify-and-rollback.json` の `rollback_branches` を参照してください。基本原則は **常に占有名を先に解放する逆順改名** です。

- **BP-1（旧 `build` → `build-dev` 改名・非公開化後に失敗）**: `pgextwin/build-dev`（ID `1405931353`）を `public` へ復元し `pgextwin/build` へ逆改名。
- **BP-2（`build-clean-candidate` → `build` 改名後に失敗）**: 先に `pgextwin/build`（ID `1512723678`）を `build-clean-candidate` へ戻して名称を解放し、続けて `pgextwin/build-dev`（ID `1405931353`）を `build` (`public`) へ復元。
- **BP-3（旧 `catalog` → `catalog-dev` 改名・非公開化後に失敗）**: `pgextwin/catalog-dev`（ID `1405939279`）を `public` へ復元し `pgextwin/catalog` へ逆改名してPages復旧を確認。Unit 1（build側）も戻す場合は BP-2 を併用。
- **BP-4（`catalog-clean-candidate` → `catalog` 改名・Public化後に失敗、またはPages/参照URL検証NG）**: 先に `pgextwin/catalog`（ID `1512723737`）を `private` 化して `catalog-clean-candidate` へ戻し、続けて `pgextwin/catalog-dev`（ID `1405939279`）を `catalog` (`public`) へ復元し、Pages (`https://pgextwin.github.io/catalog/`) の応答復旧を確認。
- **再開条件**: 全4リポジトリのID・名称・visibility・Pages状態が `verify_phase_b_readonly.py --mode pre-cutover` で全項目PASSに戻り、失敗原因を解消したうえでオーナーの再確認を得た後のみ再開する。
