# 上流連絡準備（HEAD非依存・公開一次資料ベース）: `pgroonga/pgroonga`（`pgroonga` v4.1.1）

## 概要・分子変化
- **対象拡張**: `pgroonga` v4.1.1（`pgroonga/pgroonga`）
- **対象行IDの位置づけ**:
  - PR `#610`（`unified-outreach-public-safe-worksheet.json`）および PR `#832`（`publicExistingWatchThreadsFromPr610`）に公開一次証拠として掲載されている既存公開スレッド4件のうちの1件（`https://github.com/pgroonga/pgroonga/issues/1078`）を対象とします。
  - `#610` の `rowWorksheet` では `PERMISSION-01..54` のうち `priorWatchOnly=true` が6行、そのうち `publicReferenceAvailableInPrivateMaster=true` がちょうど4行（**`PERMISSION-05`, `PERMISSION-34`, `PERMISSION-43`, `PERMISSION-45`**）です。
  - したがって本件は公開証拠により `{PERMISSION-05, PERMISSION-34, PERMISSION-43, PERMISSION-45}` のいずれか1行に対応し、dot 担当の PR `#960`（`PERMISSION-31`・非ウォッチ行）および PR `#963`（`PERMISSION-47`・非ウォッチ行）、既準備の PR `#961`（`adunstan/file_text_array_fdw#6`）および PR `#962`（`EnterpriseDB/sslutils#25`）、ならびに既存の `CONTRIBUTION-01..25`（`#832`/`#836`/`#845`）とは完全に非重複です。
  - **未確認事項の明示**: 4行のうち厳密にどの行番号か（1対1の行ID対応）はオーナーのローカル私的マスタのみに保持されており、本PRでは推測・捏造・転記を行わず `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED` として明示します。
- **分子変化**:
  - 既オープン PR `#960`（`25/79 → 26/79`）・`#961`（`26/79 → 27/79`）・`#962`（`27/79 → 28/79`）・`#963`（`28/79 → 29/79`）を含めた合算: **`29/79 → 30/79`（+1件）**
  - `#845`（`25/79`）基準の単独増分: **`25/79 → 26/79`（+1件）**
  - ガバナンス不変条件: `approvedCount = 0/79`・`sentCount = 0/79`・`externalCommunications = 0`・`formalBindingCount = 0`・**HEAD非依存（候補コミットSHAへの束縛なし）**

## 公開一次資料の確認結果（2026-12-26 実測）
- **公式リポジトリ**: `https://github.com/pgroonga/pgroonga`（`archived: false`, `disabled: false`, `has_issues: true`, `has_discussions: true`, `default_branch: main`, `license: NOASSERTION`, `pushed_at: 2026-12-10T12:15:30Z`）
- **最新公開リリース**: `4.1.1`（`PGroonga 4.1.1: 2026-12-10`、公開日時 `2026-12-10T13:55:48Z`、`https://github.com/pgroonga/pgroonga/releases/tag/4.1.1`）
- **公式連絡経路**: `https://github.com/pgroonga/pgroonga/issues/1078`
  - 既存Issue `#1078`（`[Windows] Include complete third-party license files (xxHash, mruby LEGAL / mruby-file-stat) and record exact bundled Groonga version in release zip`、2026-12-13T06:00:52Z 作成、状態 `open`、`locked: false`、コメント 2 件）
  - **メンテナ返信（`abetomo`、2026-12-13T07:59:12Z）**:
    - 詳細報告への謝意および **次回リリースで修正する方針** を明言（`https://github.com/pgroonga/pgroonga/issues/1078#issuecomment-7668584734`）。
  - **オーナー側一次応答（`ShutenOishi`、2026-12-13T11:09:24Z）**:
    - 次回リリースの Windows zip 公開後にライセンスファイル群と Groonga バージョン記録を検証する旨を返信済み（`https://github.com/pgroonga/pgroonga/issues/1078#issuecomment-7671104520`）。
- **依頼済み3点の検証対象（次回リリース zip で確認する項目）**:
  1. `xxHash` の `LICENSE` ファイルが公式 Windows zip に同梱されていること
  2. `mruby` の `LEGAL` および同梱 mrbgems（`mruby-file-stat` を含む）のライセンス表記が公式 Windows zip に含まれていること
  3. `.github/workflows/windows.yml` の `groonga-latest.zip` 依存がバージョン固定されるか、各 PGroonga リリースに同梱された正確な Groonga バージョン／アーカイブ情報が決定的に追跡可能になっていること

## 対応方針・次回リリース後確認コメント下書き（英語・未送信・リリース公開後用・承認待ち）
- **現在の姿勢**: `WATCH_UNTIL_NEXT_RELEASE_ZIP_VERIFICATION`
  - 2026-12-13 にメンテナから「次回リリースで対応する」旨の確定回答を受領し、オーナー側も「次回リリース後に確認する」と応答済みのため、**次回リリース（`> 4.1.1`）公開前は追加コメントを送信せず静観・監視**とする。
  - 次回リリース公開後、公式 Windows zip で上記3点の解消を実測確認したうえで、オーナー個別承認を経て既存Issue `#1078` へ確認・お礼コメント（未解消項目が残る場合は具体的な差分報告）を投稿する。
- **投稿先（案）**: 既存Issue `https://github.com/pgroonga/pgroonga/issues/1078` へのコメント（新規Issue重複作成はしない）
- **件名メモ**: `Post-release verification on Issue #1078: Windows zip third-party licenses & bundled Groonga version`

```text
Hi @abetomo,

Thank you for releasing PGroonga <NEXT_VERSION> and addressing the Windows zip license packaging!

We verified the official Windows release archive (`pgroonga-<NEXT_VERSION>-postgresql-*-x64.zip`) and confirmed:
- xxHash `LICENSE` file is included
- mruby `LEGAL` and bundled mrbgems (`mruby-file-stat`) license notices are present
- The exact bundled Groonga version can be deterministically identified for this release

Thank you again for your responsiveness and for maintaining PGroonga.

Best regards,
Shuten Oishi (pgextwin)
```

## 根拠リンク
- https://github.com/pgroonga/pgroonga
- https://github.com/pgroonga/pgroonga/releases/tag/4.1.1
- https://github.com/pgroonga/pgroonga/issues/1078
- https://github.com/pgroonga/pgroonga/issues/1078#issuecomment-7668584734
- https://github.com/pgroonga/pgroonga/issues/1078#issuecomment-7671104520
- https://github.com/pgroonga/pgroonga/blob/main/.github/workflows/windows.yml
- https://github.com/pgroonga/pgroonga/blob/main/meson.build
- https://pgextwin.github.io/catalog/
- https://github.com/pgextwin/catalog

## 未確認事項・承認前チェックリスト
1. **私的マスタ上の行番号確定**: オーナーのローカル私的マスタ側で `PERMISSION-05` / `PERMISSION-34` / `PERMISSION-43` / `PERMISSION-45` のいずれに該当するかを照合確認すること（公開stagingへは転記しない）。
2. **次回リリース公開待ち**: `4.1.1` より新しい公式リリースが公開されるまでは追加コメントを投稿しないこと（リリース公開日・次期バージョン番号は未確定）。
3. **実アーカイブ検証**: 次回リリース公開後、必ず実物の公式 Windows zip を取得・検査し、3点すべてが解消されていることを実測確認したうえで `<NEXT_VERSION>` を埋めること（未解消が残る場合は下書きを差分報告文へ差し替える）。
4. **明示的承認ゲート**: オーナーの個別承認なしにコメント投稿・外部連絡を行わないこと。

## オフライン検証
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/upstream-outreach-29-to-30-pgroonga-v1/test_pgroonga_delta.py
```
