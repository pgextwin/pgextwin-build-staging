# CLI `install` 失敗時 復旧導線（EN/JA）直接適用入力パック (`cli-install-recovery-flow-direct-apply-v1`)

> **ステータス**: 公開前・直接適用入力（**CLI 本番動作 `5/6件`・`install` `0/1件` のまま未完了**。真正 grant/provenance + `install` 有効化 EXE + 実 Windows PG18 `hypopg` E2E の成立まで `0/1` 維持。合成 fixture 成功は本番 `install` 成立に数えません）。

## 1. 対象文書と修正規模（4 hunks / 4 ファイル・EN/JA 2 ペア）

既存 PR（`#1686` / `#1691` / `#1703` / `#1705` / `#1707` / `#1708` / `#1710`）で一切未変更だった復旧・問い合わせ導線 4 ファイルのみを対象に、`install` 失敗時の **切り戻し手順・`OWNERS.json` 台帳確認・再実行可否・問い合わせ先集約** を 1 対 1 直接適用 hunk 化しました。

| ペア | 対象リポジトリ | 対象文書（EN / JA） | Hunk ID | 追加・整合内容 |
| :--- | :--- | :--- | :--- | :--- |
| `RECOV-PAIR-01` | `pgextwin/catalog` | `site/{en,ja}/docs/troubleshooting.md` (L21-36) | `RECOV-01` / `RECOV-02` | セクション 2「CLI `install` 失敗時の切り戻し・`OWNERS.json` 確認・再実行可否」を新設し、自動ロールバック／中断トランザクション（`JOURNAL.json`・`pending`）5 ステップ手動復旧・`OWNERS.json` 台帳確認・再実行可否基準・問い合わせ先集約（`catalog/issues`・`build/issues`・`catalog/discussions`・Private Vulnerability Reporting）を整備 |
| `RECOV-PAIR-02` | `pgextwin/build` | `SUPPORT.md` / `SUPPORT_ja.md` (L12-21) | `RECOV-03` / `RECOV-04` | 問い合わせ時添付情報に `{{CLI_INSTALL_RELEASE_TAG}}` / `{{CLI_INSTALL_VERSION}}`・ドライラン `--json` 終了／エラーコード・`JOURNAL.json` / `pending` 有無・非秘密 `OWNERS.json` 概要・`troubleshooting.md` 導線を追記 |

## 2. 未解決トークンと置換条件（2 件・捏造なし）

| トークン | 内容 | 置換条件 |
| :--- | :--- | :--- |
| `{{CLI_INSTALL_RELEASE_TAG}}` | `install` 有効化再ビルド・再公開版タグ（`cli-v1.0.0` 再カットか `cli-v1.0.1` か未確定） | 再公開および実 Windows PG18 `hypopg` E2E 合格後に実タグへ置換 |
| `{{CLI_INSTALL_VERSION}}` | 再公開版 `pgextwin --version` 出力文字列 | 公開済み `pgextwin.exe` の実測 `--version` 出力から転記 |

## 3. 重複 0 の根拠・検証方法

- 対象 4 ファイル（`catalog:site/{en,ja}/docs/troubleshooting.md`・`build:SUPPORT{,_ja}.md`）は、`#1686`・`#1691`・`#1703`・`#1705`・`#1707`・`#1708`・`#1710` のいずれの hunk にも含まれていない完全未カバー領域であり、ファイル重複 `0`・行重複 `0` です。

```bash
python3 -m unittest discover -s docs/cli-install-recovery-flow-direct-apply-v1 -p 'test_*.py' -v
```
