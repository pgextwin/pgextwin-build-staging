# 上流連絡準備（HEAD非依存・公開一次資料ベース）: `EnterpriseDB/sslutils`（`sslutils` v1.4.2）

## 概要・分子変化
- **対象拡張**: `sslutils` v1.4.2（`EnterpriseDB/sslutils`）
- **対象行IDの位置づけ**:
  - PR `#610`（`unified-outreach-public-safe-worksheet.json`）および PR `#832`（`publicExistingWatchThreadsFromPr610`）に公開一次証拠として掲載されている既存公開スレッド4件のうちの1件（`https://github.com/EnterpriseDB/sslutils/issues/25`）を対象とします。
  - `#610` の `rowWorksheet` では `PERMISSION-01..54` のうち `priorWatchOnly=true` が6行、そのうち `publicReferenceAvailableInPrivateMaster=true` がちょうど4行（**`PERMISSION-05`, `PERMISSION-34`, `PERMISSION-43`, `PERMISSION-45`**）です。
  - したがって本件は公開証拠により `{PERMISSION-05, PERMISSION-34, PERMISSION-43, PERMISSION-45}` のいずれか1行に対応し、dot 担当の PR `#960`（`PERMISSION-31`、`priorWatchOnly=false`・非ウォッチ行）、既準備の PR `#961`（`adunstan/file_text_array_fdw#6`）、および既存の `CONTRIBUTION-01..25`（`#832`/`#836`/`#845`）とは完全に非重複です。
  - **未確認事項の明示**: 4行のうち厳密にどの行番号か（1対1の行ID対応）はオーナーのローカル私的マスタのみに保持されており、本PRでは推測・捏造・転記を行わず `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED` として明示します。
- **分子変化**:
  - 既オープン PR `#960`（`PERMISSION-31`: `25/79 → 26/79`）および PR `#961`（`file_textarray_fdw`: `26/79 → 27/79`）を含めた合算: **`27/79 → 28/79`（+1件）**
  - `#845`（`25/79`）基準の単独増分: **`25/79 → 26/79`（+1件）**
  - ガバナンス不変条件: `approvedCount = 0/79`・`sentCount = 0/79`・`externalCommunications = 0`・`formalBindingCount = 0`・**HEAD非依存（候補コミットSHAへの束縛なし）**

## 公開一次資料の確認結果（2026-12-26 実測）
- **公式リポジトリ**: `https://github.com/EnterpriseDB/sslutils`（`archived: false`, `disabled: false`, `has_issues: true`, `has_discussions: false`, `default_branch: master`, `pushed_at: 2026-12-17T08:33:57Z`）
- **対象バージョン**: `v1.4.2`（`sslutils.control` の `default_version = '1.4.2'`、タグ `v1.4.2`、`master` HEAD `33028767557f529f3fdda01009816d04ab7a12de`）
- **公式連絡経路**: `https://github.com/EnterpriseDB/sslutils/issues/25`
  - 既存Issue `#25`（`Clarification on licensing terms: PostgreSQL License vs. header in sslutils.c`、2026-12-21T12:33:08Z 作成、状態 `open`、`locked: false`、コメント 1 件）
  - **メンテナ一次返信（`edbjunwang`、2026-12-22T05:43:32Z）**:
    - 著作権・ライセンスヘッダの不整合が長期間存在していたことを認識した旨を回答。
    - プロダクトチームへ確認のうえ折り返す予定であり、休暇期間中のため通常より時間を要する可能性がある旨を明記（`https://github.com/EnterpriseDB/sslutils/issues/25#issuecomment-7938722691`）。
- **ライセンス表記の不整合（公開一次資料で確認済み）**:
  - ルート `LICENSE` ファイル、`README.sslutils`、および GitHub リポジトリメタデータ（`SPDX: PostgreSQL`）は **PostgreSQL License** を明記。
  - 一方、`sslutils.c` 冒頭コメントヘッダ（`Copyright (C) 2011 - 2026, EnterpriseDB Corporation. All rights reserved.`）には `EnterpriseDB Limited Use License` および `Redistribution is strictly prohibited.` と記載されており、バイナリ再配布可否について上流からの正式回答待ちの状態。

## 対応方針・上流フォローアップ下書き（英語・未送信・休暇明け待機用・承認待ち）
- **現在の姿勢**: `WATCH_WAIT_FOR_MAINTAINER_PRODUCT_TEAM_REPLY`
  - 2026-12-22 にメンテナから「休暇期間中のため確認に時間を要する」旨の返信を受領済みのため、**年末年始の休暇期間中は即時送信せず静観・待機**とする。
  - 休暇明け後（例: 2027年1月中旬以降）もプロダクトチームからの回答がない場合にのみ、オーナー個別承認のうえで既存Issue `#25` へ下記フォローアップコメントを投稿する（新規Issueの重複作成はしない）。
- **投稿先（案）**: 既存Issue `https://github.com/EnterpriseDB/sslutils/issues/25` へのコメント
- **件名メモ**: `Post-holiday follow-up on Issue #25: Licensing clarification (PostgreSQL License vs. sslutils.c header)`

```text
Hi @edbjunwang,

Thank you again for looking into this and checking with the product team.

Following up gently after the holiday break to see if there has been any update regarding the license header in `sslutils.c` versus the root `LICENSE` file (PostgreSQL License), and whether third-party redistribution of compiled Windows binaries is permitted.

There is no rush—we will keep `sslutils` on hold until we have confirmation from your team. Please let us know if any additional information from our side would be helpful.

Best regards,
Shuten Oishi (pgextwin)
```

## 根拠リンク
- https://github.com/EnterpriseDB/sslutils
- https://github.com/EnterpriseDB/sslutils/issues/25
- https://github.com/EnterpriseDB/sslutils/issues/25#issuecomment-7938722691
- https://github.com/EnterpriseDB/sslutils/blob/master/LICENSE
- https://github.com/EnterpriseDB/sslutils/blob/master/README.sslutils
- https://github.com/EnterpriseDB/sslutils/blob/master/sslutils.c
- https://github.com/EnterpriseDB/sslutils/blob/master/sslutils.control
- https://pgextwin.github.io/catalog/
- https://github.com/pgextwin/catalog

## 未確認事項・送信前チェックリスト
1. **私的マスタ上の行番号確定**: オーナーのローカル私的マスタ側で `PERMISSION-05` / `PERMISSION-34` / `PERMISSION-43` / `PERMISSION-45` のいずれに該当するかを照合確認すること（公開stagingへは転記しない）。
2. **休暇明けの待機期間と最新スレッド確認**: 2026-12-22 時点のメンテナ返信で休暇による遅延が予告されているため、十分な待機期間（例: 2027年1月中旬以降）を経たうえで、投稿直前に `EnterpriseDB/sslutils#25` に新規返信や `sslutils.c` ヘッダ修正コミット／PR がないことを再確認すること。
3. **プロダクトチーム回答内容による分岐**: 回答が「PostgreSQL License 適用・再配布可」の場合は必要なライセンス／著作権表記条件を確認し、「Limited Use License 適用・再配布不可」の場合は配布対象外として記録する（現時点では未確定）。
4. **明示的承認ゲート**: オーナーの個別承認なしにコメント投稿・外部連絡を行わないこと。

## オフライン検証
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-27-to-28-sslutils-v1/test_sslutils_delta.py
```
