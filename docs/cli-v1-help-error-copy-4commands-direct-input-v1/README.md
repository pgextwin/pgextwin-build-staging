# CLI 1.0 Human Help & Error Copy Direct-Input Bundle (4 Commands, EN/JA)

CLI 1.0 の4コマンド（`list`・`download`・`verify`・`install`）について、実候補実装（`#1498` / `#1441` / `cli-v1-integrated-candidate` `1cfb2625`）の契約のみに基づく EN/JA ヘルプ／エラー文案をまとめた直接入力束です。

## 分子の進捗

- **CLI 1.0 人間向けヘルプ／エラー文案 直接入力**: `0/4 → 4/4` 件 ready（EN/JA 両方、重複 0・欠落 0）
- **CLI 1.0・署名フィード候補完成**: `0/1` 件を維持
- **clean 本適用**: `0/68` 文書を維持

## 同梱ファイル

- `cli-v1-help-error-copy-manifest.json`: 4コマンド×EN/JA 文案・実オプション・8種終了コード・19種エラーコード・JSON 契約・13種 `null` 維持台帳・ガバナンス定義
- `CLI-V1-HELP-ERROR-COPY-EN-JA.md`: 人間向け EN/JA `--help`／エラー文案・対応表・適用検証手順・`#1493`/`#1347` との差分整理
- `verify_cli_v1_help_error_copy.py`: オフライン機械検証スクリプト
- `test_cli_v1_help_error_copy.py`: 単体試験（6ケース）

## 実行方法

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s docs/cli-v1-help-error-copy-4commands-direct-input-v1 -p 'test_*.py' -v
PYTHONDONTWRITEBYTECODE=1 python3 docs/cli-v1-help-error-copy-4commands-direct-input-v1/verify_cli_v1_help_error_copy.py
```
