# G1 Presentation Delta Update Direct-Input Bundle (v1)

`#1497`（G1 exact target 最終確認 提示パック最終更新版）以降に追加された3件の純増差分（`#1498`, `#1499`, `#1500`）のみを重複なく統合する直接入力束です。

## 分子の進捗

- **G1提示パック差分更新 直接入力**: `0/1 → 1/1` 件 ready
- **実 G1 確認**: `0/1` 件を維持
- **Phase B 実切替**: `0/2` リポを維持
- **非収録 実表示 / 実ページ切替**: `8/29` 件 / `0/21` 件を維持

## 同梱ファイル

- `g1-presentation-delta-update-manifest.json`: 差分3PR・差分なし9項目・placeholder 12種決定方針・`null` 維持台帳・ガバナンス定義
- `G1-PRESENTATION-DELTA-UPDATE.md`: オーナー向け差分統合サマリ
- `verify_g1_presentation_delta_update.py`: オフライン整合性検証スクリプト
- `test_g1_presentation_delta_update.py`: 単体試験（6ケース）

## 実行方法

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s docs/g1-presentation-delta-update-direct-input-v1 -p 'test_*.py' -v
PYTHONDONTWRITEBYTECODE=1 python3 docs/g1-presentation-delta-update-direct-input-v1/verify_g1_presentation_delta_update.py
```
