# 上流連絡準備（HEAD非依存・公開一次資料ベース）: `EnterpriseDB/pldebugger`（`pldebugger` v1.11 / `pldbgapi` 1.2）

## 概要・分子変化
- **対象拡張**: `pldebugger` v1.11（拡張コントロール `pldbgapi.control` `default_version = '1.2'`、`EnterpriseDB/pldebugger`）
- **対象行IDの位置づけ**:
  - オーナー（`ShutenOishi`）が 2026-12-03 に公開起票した既存オープンIssue `https://github.com/EnterpriseDB/pldebugger/issues/44`（`Please add a LICENSE file (Artistic License 2.0) at the repository root`、コメント 0 件）を対象とします。
  - 本Issueは `#610` の公開監視スレッド4件（`#961`・`#962`・`#964`・`#967` で4/4準備完了済み）および `CONTRIBUTION-01..25`（`#832`/`#836`/`#845`）のいずれにも含まれていません。
  - **未確認事項の明示**: 本件がオーナーのローカル私的マスタ（`PERMISSION-01..54`）の特定行に該当するか、あるいは79件母集団外の公開別枠（補足の上流連絡準備）として扱うかは公開一次資料のみでは特定できないため、推測・捏造・転記を行わず `exactRowIdStatus: UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED`（仮識別子 `UPSTREAM-PUBLIC-ISSUE-PLDEBUGGER-44`）として明示します。
- **分子変化**:
  - 既オープン PR `#960`（`25/79 → 26/79`）・`#961`（`26/79 → 27/79`）・`#962`（`27/79 → 28/79`）・`#963`（`28/79 → 29/79`）・`#964`（`29/79 → 30/79`）・`#966`（`30/79 → 31/79`）・`#967`（`31/79 → 32/79`）・並行オープンの dot 担当 `#968`（`PERMISSION-53`: `32/79 → 33/79`）を含めた合算: **`33/79 → 34/79`（+1件）**
  - `#845`（`25/79`）基準の単独増分: **`25/79 → 26/79`（+1件）**
  - ガバナンス不変条件: `approvedCount = 0/79`・`sentCount = 0/79`・`externalCommunications = 0`・`formalBindingCount = 0`・**HEAD非依存（候補コミットSHAへの束縛なし）**

## 公開一次資料の確認結果（2026-12-26 実測）
- **公式リポジトリ**: `https://github.com/EnterpriseDB/pldebugger`（`archived: false`, `disabled: false`, `has_issues: true`, `has_discussions: false`, `default_branch: master`, `pushed_at: 2026-12-01T10:39:46Z`）
- **対象バージョン**: リリースタグ `v1.11`（`pldbgapi.control` の `default_version = '1.2'`）
- **公式連絡経路**: `https://github.com/EnterpriseDB/pldebugger/issues/44`
  - 既存Issue `#44`（`Please add a LICENSE file (Artistic License 2.0) at the repository root`、2026-12-03T11:29:15Z 作成、状態 `open`、`locked: false`、**コメント 0 件** — 23日間返信なし）
- **ライセンス表記の現状**:
  - `README-pldebugger.md` の `## Licence` 節に `Artistic Licence v2.0`（`https://opensource.org/licenses/artistic-license-2.0`）および `Copyright (c) 2004-2024 EnterpriseDB Corporation. All Rights Reserved.` が明記されている。
  - しかしリポジトリルートに `LICENSE` ファイルが存在しないため、GitHub API 上の `license` は `null` となっており、各リリース・コミット固定の完全ライセンステキスト検証の障害となっている。

## 上流フォローアップ下書き（英語・未送信・承認待ち）
- **現在の姿勢**: `EXISTING_OPEN_ISSUE_FOLLOWUP_OR_PR_OFFER_READY`
  - 年末年始の休暇期間（同一組織 `EnterpriseDB/sslutils#25` にてメンテナより休暇遅延の言及あり）に配慮し、オーナー個別承認のうえで休暇明けの適切なタイミング（例: 2027年1月中旬以降）に既存Issue `#44` へ下記フォローアップコメントを投稿する（新規Issueの重複作成はしない）。
- **投稿先（案）**: 既存Issue `https://github.com/EnterpriseDB/pldebugger/issues/44` へのコメント
- **件名メモ**: `Follow-up on Issue #44: Adding a root LICENSE file (Artistic License 2.0) — PR offer`

```text
Hi EnterpriseDB / pldebugger maintainers,

Following up gently on this issue from December 3 (and wishing the team a great start to the new year).

`README-pldebugger.md` notes that `pldebugger` is released under the Artistic License 2.0, and adding the full license text as a root `LICENSE` file would allow downstream packagers (such as `pgextwin` for Windows binaries) to verify the license text directly per release tag (e.g., `v1.11`).

If it would save you time, I would be happy to open a minimal pull request adding only the standard Artistic License 2.0 `LICENSE` file at the repository root (with no code changes) for your review. Please let me know if a PR would be helpful, or if you prefer to add it directly when convenient.

Thank you again for maintaining `pldebugger`.

Best regards,
Shuten Oishi (pgextwin)
```

## 根拠リンク
- https://github.com/EnterpriseDB/pldebugger
- https://github.com/EnterpriseDB/pldebugger/issues/44
- https://github.com/EnterpriseDB/pldebugger/blob/master/README-pldebugger.md
- https://github.com/EnterpriseDB/pldebugger/blob/master/pldbgapi.control
- https://opensource.org/licenses/artistic-license-2.0
- https://pgextwin.github.io/catalog/
- https://github.com/pgextwin/catalog

## 未確認事項・承認前チェックリスト
1. **私的マスタ照合・区分確定**: 本件がオーナーのローカル私的マスタ（`PERMISSION-01..54`）の特定行に該当するか、母集団外の補足連絡として計上するかを確認すること（公開stagingへは私的マスタ情報を転記しない）。
2. **送信直前の最新スレッド・コミット確認**: 投稿前に `EnterpriseDB/pldebugger#44` に新規返信や `LICENSE` 追加コミット／PRがないことを再確認すること。
3. **休暇明けの送信タイミングとPR方針**: メンテナが最小PR（`LICENSE` 追加のみ）を歓迎するか、直接コミットを希望するかは未確認。また年末年始の休暇期間明けまで送信を控えるかをオーナー判断とする。
4. **明示的承認ゲート**: オーナーの個別承認なしにコメント投稿・PR作成・外部連絡を行わないこと。

## オフライン検証
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-33-to-34-pldebugger-v1/test_pldebugger_delta.py
```
