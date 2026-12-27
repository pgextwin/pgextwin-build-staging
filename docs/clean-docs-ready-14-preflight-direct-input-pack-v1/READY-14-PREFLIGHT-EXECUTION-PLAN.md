# 公開ドキュメント ready 14文書 実行前 preflight 直接入力パック（`0/14 → 14/14`）

**ステータス: preflight直接入力 `14/14`文書（16書込枠＝上書2・新規14）完了 / clean本適用実数 `0/68`文書維持。`#1415` の配置ファイル群は再掲・重複せず参照のみとし、`blocked 54/68` 文書（`#1416` / `#1422`）は対象外です。**

## 1. 適用実行時チェックリスト（NOTICE 83/83確定 → preflight再確認 → 適用 → 検証）

### Stage 1: NOTICE正式閉包 83/83 確定確認（dot検収完了）（`NOTICE_83_CONFIRMED`）
- [ ] dot担当の残り10枠（roaringbitmap 5枠・set_user 5枠）の検収完了とNOTICE 83/83正式閉包を確認する
- [ ] オーナー最終確認（G1 #1421）のGo承認が記録されていることを確認する

### Stage 2: 適用直前 preflight 再確認（非破壊・読み取り専用）（`PREFLIGHT_RECHECK`）
- [ ] 対象2リポ（pgextwin/build-clean-candidate, pgextwin/catalog-clean-candidate）の現在HEADが `#1415` preimageスナップショット（`7c0402135dfc` / `0d3ccb8b4a25`）と一致しているか確認する
- [ ] `apply_14_finalized_docs.py --check-only` および `test_clean_docs_14_apply_bundle.py`（8/8 PASS）を再実行する
- [ ] blocked 54文書（#1416）が適用対象に1件も混入していないことを確認する

### Stage 3: ready 14文書（16書込枠）の段階適用（`APPLY_READY_14_DOCS`）
- [ ] 適用順 1〜6（build-clean-candidate 6枠: README EN/JA, CONTRIBUTING EN/JA, PRテンプレート EN/JA）を適用する
- [ ] 適用順 5〜6の共有PRテンプレート（catalog-clean-candidate 2枠）および適用順 7〜14（catalog Website 8枠: FAQ / Verify / Upgrade-Uninstall / Concepts 各EN/JA）を適用する
- [ ] 各リポで `git status` と `git diff --stat` を確認し、予定16書込枠（上書2・新規14）以外の変更が0件であることを確認する

### Stage 4: 適用後検証（placeholder 0・SHA-256・対訳/相互リンク・テスト）（`POST_APPLY_VERIFICATION`）
- [ ] 全16書込枠のSHA-256が `#1415` と完全一致し、`{{...}}` 未解決placeholderが0件であることを機械検証する
- [ ] 7テーマ×EN/JA対訳リンクおよび文書間相互リンクの整合を確認する
- [ ] 問題が1件でもあれば即座に切り戻し手順へ移行する

## 2. 途中で止める条件（Abort / Halt Conditions）

- NOTICE正式閉包が83/83未達（roaringbitmap / set_user 残り10枠のdot検収未了）の場合
- オーナー最終確認（G1）が未承認の場合
- 対象2リポの現在HEADが `#1415` preimage基準（`7c0402135dfc` / `0d3ccb8b4a25`）から予期せずドリフトし、上書2枠または新規14枠に競合が生じた場合
- `apply_14_finalized_docs.py --check-only` または `test_clean_docs_14_apply_bundle.py` が1件でもFAILした場合
- 適用対象ファイルに未解決placeholder（`{{` / `}}`）またはSHA-256不一致が1件でも検出された場合
- EN/JA対訳リンクまたは相互リンクの破損、あるいはblocked 54文書（#1416）の誤混入が検知された場合

## 3. ready 14文書（16書込枠）別 preflight 一覧表

| 順 | 文書ID | 対訳相手 | 適用先リポ:パス（書込枠） | preimage参照（`#1415`） | 適用後検証（共通＋個別） | 切り戻し手順 |
|---:|---|---|---|---|---|---|
| 1 | `repository-readme-en` | `repository-readme-ja` | `pgextwin/build-clean-candidate:README.md (overwrite)` | `7c0402135dfc` (`0955d1004218`) | placeholder 0・SHA-256一致・`repository-readme-ja`対訳/相互リンク・`#1415`テスト8/8 | `pgextwin/build-clean-candidate:README.md`: preimageスナップショット `7c0402135dfc`（または適用直前コミット）から `git checkout <pre_apply_sha> -- README.md` で原状復帰し、差分ゼロを確認する |
| 2 | `repository-readme-ja` | `repository-readme-en` | `pgextwin/build-clean-candidate:README_ja.md (overwrite)` | `7c0402135dfc` (`9c0f4d746ded`) | placeholder 0・SHA-256一致・`repository-readme-en`対訳/相互リンク・`#1415`テスト8/8 | `pgextwin/build-clean-candidate:README_ja.md`: preimageスナップショット `7c0402135dfc`（または適用直前コミット）から `git checkout <pre_apply_sha> -- README_ja.md` で原状復帰し、差分ゼロを確認する |
| 3 | `contributing-en` | `contributing-ja` | `pgextwin/build-clean-candidate:CONTRIBUTING.md (create)` | `7c0402135dfc` (`e9f25c3e6548`) | placeholder 0・SHA-256一致・`contributing-ja`対訳/相互リンク・`#1415`テスト8/8 | `pgextwin/build-clean-candidate:CONTRIBUTING.md`: 新規作成ファイルのため `git rm CONTRIBUTING.md`（未コミット時は削除）で撤去し、作業ツリーを適用前状態へ戻す |
| 4 | `contributing-ja` | `contributing-en` | `pgextwin/build-clean-candidate:CONTRIBUTING_ja.md (create)` | `7c0402135dfc` (`c07f61c0efca`) | placeholder 0・SHA-256一致・`contributing-en`対訳/相互リンク・`#1415`テスト8/8 | `pgextwin/build-clean-candidate:CONTRIBUTING_ja.md`: 新規作成ファイルのため `git rm CONTRIBUTING_ja.md`（未コミット時は削除）で撤去し、作業ツリーを適用前状態へ戻す |
| 5 | `pr-template-en` | `pr-template-ja` | `pgextwin/build-clean-candidate:.github/PULL_REQUEST_TEMPLATE.md (create)`<br>`pgextwin/catalog-clean-candidate:.github/PULL_REQUEST_TEMPLATE.md (create)` | `7c0402135dfc` (`2e48ae8db7be`), `0d3ccb8b4a25` (`2e48ae8db7be`) | placeholder 0・SHA-256一致・`pr-template-ja`対訳/相互リンク・`#1415`テスト8/8 | `pgextwin/build-clean-candidate:.github/PULL_REQUEST_TEMPLATE.md`: 新規作成ファイルのため `git rm .github/PULL_REQUEST_TEMPLATE.md`（未コミット時は削除）で撤去し、作業ツリーを適用前状態へ戻す / `pgextwin/catalog-clean-candidate:.github/PULL_REQUEST_TEMPLATE.md`: 新規作成ファイルのため `git rm .github/PULL_REQUEST_TEMPLATE.md`（未コミット時は削除）で撤去し、作業ツリーを適用前状態へ戻す |
| 6 | `pr-template-ja` | `pr-template-en` | `pgextwin/build-clean-candidate:.github/PULL_REQUEST_TEMPLATE_ja.md (create)`<br>`pgextwin/catalog-clean-candidate:.github/PULL_REQUEST_TEMPLATE_ja.md (create)` | `7c0402135dfc` (`cf6053c7dbd8`), `0d3ccb8b4a25` (`cf6053c7dbd8`) | placeholder 0・SHA-256一致・`pr-template-en`対訳/相互リンク・`#1415`テスト8/8 | `pgextwin/build-clean-candidate:.github/PULL_REQUEST_TEMPLATE_ja.md`: 新規作成ファイルのため `git rm .github/PULL_REQUEST_TEMPLATE_ja.md`（未コミット時は削除）で撤去し、作業ツリーを適用前状態へ戻す / `pgextwin/catalog-clean-candidate:.github/PULL_REQUEST_TEMPLATE_ja.md`: 新規作成ファイルのため `git rm .github/PULL_REQUEST_TEMPLATE_ja.md`（未コミット時は削除）で撤去し、作業ツリーを適用前状態へ戻す |
| 7 | `faq-en` | `faq-ja` | `pgextwin/catalog-clean-candidate:site/en/docs/faq.md (create)` | `0d3ccb8b4a25` (`0ca16dd0014e`) | placeholder 0・SHA-256一致・`faq-ja`対訳/相互リンク・`#1415`テスト8/8 | `pgextwin/catalog-clean-candidate:site/en/docs/faq.md`: 新規作成ファイルのため `git rm site/en/docs/faq.md`（未コミット時は削除）で撤去し、作業ツリーを適用前状態へ戻す |
| 8 | `faq-ja` | `faq-en` | `pgextwin/catalog-clean-candidate:site/ja/docs/faq.md (create)` | `0d3ccb8b4a25` (`29cb94107aa1`) | placeholder 0・SHA-256一致・`faq-en`対訳/相互リンク・`#1415`テスト8/8 | `pgextwin/catalog-clean-candidate:site/ja/docs/faq.md`: 新規作成ファイルのため `git rm site/ja/docs/faq.md`（未コミット時は削除）で撤去し、作業ツリーを適用前状態へ戻す |
| 9 | `verify-en` | `verify-ja` | `pgextwin/catalog-clean-candidate:site/en/docs/verify.md (create)` | `0d3ccb8b4a25` (`79afddb1ba6a`) | placeholder 0・SHA-256一致・`verify-ja`対訳/相互リンク・`#1415`テスト8/8 | `pgextwin/catalog-clean-candidate:site/en/docs/verify.md`: 新規作成ファイルのため `git rm site/en/docs/verify.md`（未コミット時は削除）で撤去し、作業ツリーを適用前状態へ戻す |
| 10 | `verify-ja` | `verify-en` | `pgextwin/catalog-clean-candidate:site/ja/docs/verify.md (create)` | `0d3ccb8b4a25` (`4b25cb55bcda`) | placeholder 0・SHA-256一致・`verify-en`対訳/相互リンク・`#1415`テスト8/8 | `pgextwin/catalog-clean-candidate:site/ja/docs/verify.md`: 新規作成ファイルのため `git rm site/ja/docs/verify.md`（未コミット時は削除）で撤去し、作業ツリーを適用前状態へ戻す |
| 11 | `upgrade-uninstall-en` | `upgrade-uninstall-ja` | `pgextwin/catalog-clean-candidate:site/en/docs/upgrade-uninstall.md (create)` | `0d3ccb8b4a25` (`fde9d9aa870a`) | placeholder 0・SHA-256一致・`upgrade-uninstall-ja`対訳/相互リンク・`#1415`テスト8/8 | `pgextwin/catalog-clean-candidate:site/en/docs/upgrade-uninstall.md`: 新規作成ファイルのため `git rm site/en/docs/upgrade-uninstall.md`（未コミット時は削除）で撤去し、作業ツリーを適用前状態へ戻す |
| 12 | `upgrade-uninstall-ja` | `upgrade-uninstall-en` | `pgextwin/catalog-clean-candidate:site/ja/docs/upgrade-uninstall.md (create)` | `0d3ccb8b4a25` (`54ade79626ab`) | placeholder 0・SHA-256一致・`upgrade-uninstall-en`対訳/相互リンク・`#1415`テスト8/8 | `pgextwin/catalog-clean-candidate:site/ja/docs/upgrade-uninstall.md`: 新規作成ファイルのため `git rm site/ja/docs/upgrade-uninstall.md`（未コミット時は削除）で撤去し、作業ツリーを適用前状態へ戻す |
| 13 | `concepts-en` | `concepts-ja` | `pgextwin/catalog-clean-candidate:site/en/docs/concepts.md (create)` | `0d3ccb8b4a25` (`553b182b7000`) | placeholder 0・SHA-256一致・`concepts-ja`対訳/相互リンク・`#1415`テスト8/8 | `pgextwin/catalog-clean-candidate:site/en/docs/concepts.md`: 新規作成ファイルのため `git rm site/en/docs/concepts.md`（未コミット時は削除）で撤去し、作業ツリーを適用前状態へ戻す |
| 14 | `concepts-ja` | `concepts-en` | `pgextwin/catalog-clean-candidate:site/ja/docs/concepts.md (create)` | `0d3ccb8b4a25` (`2bf4f6e78fef`) | placeholder 0・SHA-256一致・`concepts-en`対訳/相互リンク・`#1415`テスト8/8 | `pgextwin/catalog-clean-candidate:site/ja/docs/concepts.md`: 新規作成ファイルのため `git rm site/ja/docs/concepts.md`（未コミット時は削除）で撤去し、作業ツリーを適用前状態へ戻す |

## 4. 対象外範囲の明記（blocked 54/68文書）

- `blocked 54/68` 文書（68書込枠、`#1416` / `#1422`）は本preflightパックの対象外です。未確定placeholder値の推測・確定・先行適用は行いません。
- 既存ドラフト束 `#1415`（20ファイル、preimage 16/16照合済み）の本文ファイルは本PRへ重複コピーせず、`apply_14_finalized_docs.py` および `clean-docs-14-apply-manifest.json` を正本参照します。
