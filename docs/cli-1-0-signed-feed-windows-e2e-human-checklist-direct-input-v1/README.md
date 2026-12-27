# CLI 1.0・署名フィード Windows E2E 人間向けチェックリスト文案（EN/JA）直接入力束（v1）

- **進捗分子**: CLI 1.0・署名フィード Windows E2E 人間向けチェックリスト文案（EN/JA）直接入力 **`0/1 → 1/1`件 ready**（CLI 候補完成 **`0/1`**・Windows 実機 E2E **`0/1`** 維持）
- **重複回避・切替根拠**:
  - 一次指定「G1 exact target 人間向け提示文案」は既存 `#1497`（`cd2804ee12d71c0269824f25460e598d78cda029`）・`#1501`（`383a162d508619378f6ee41c1bb89de3481938d7`）と重複するため回避。
  - 第1代替「公開ドキュメント68文書 clean本適用 実行チェックリスト」は既存 `#1493`（`5b112a0fe68fd54e3f02feb3266956dd1423e952`）・`#1504`（`54f7f9f094baa17ed6bf63e6df2befc6e6e9e14c`）・`#1511`（`e1ad8853a28638ebed79c3e51f851b68d0a3e2a7`）と重複するため回避。
  - 第2代替「CLI 1.0・署名フィード Windows E2E 人間向けチェックリスト文案（EN/JA）」は `#1412〜#1511` に重複ゼロのため本PRとして作成。
- **基準PR（実契約のみ使用・捏造ゼロ）**: `#1498`（`2d930f77`、候補 `1cfb2625`・Run `52130875900` 28/28 PASS・既存6項目残工程）、`#1503`（`b0433bcc`、4コマンド・8終了コード・JSON契約）、`#1506`（`0eb763b4`、Release Notes）、`#1441`、`#1448`。
- **未確定 `null` 維持**: 12項目（CLIバージョン・タグ・URL・SHA256・署名フィードURL/SHA256・オフライン信頼ルートSHA256・本番リポID 2件・Windows OSビルド・隔離PG配置先・確認者サインオフ）はすべて `null` 維持。

## オフライン検証コマンド

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest docs/cli-1-0-signed-feed-windows-e2e-human-checklist-direct-input-v1/test_cli_1_0_windows_e2e_human_checklist.py
PYTHONDONTWRITEBYTECODE=1 python3 docs/cli-1-0-signed-feed-windows-e2e-human-checklist-direct-input-v1/verify_cli_1_0_windows_e2e_human_checklist.py
```
