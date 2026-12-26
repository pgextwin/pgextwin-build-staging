# 非収録ページ実表示 残り21件 直接適用入力パック（`8/29 → 29/29`, `+21件`）

## 分子の変化
- **非収録ページ実表示の直接入力**: **`8/29 → 29/29`（+21件）**
- **実表示・公開（別確認）**: **`8/29` のまま維持**（正式収録・公開・署名・マージ・dispatch・上流送信は一切行わない）

## 既存PRとの重複箇所と本PRの差分範囲（明記）
| 既存PR | 役割 | 本PRとの重複関係・差分 |
|---|---|---|
| `#907` | 非収録29件の5項目正本定義 | 正本定義を前提とし、再定義は行わない |
| `#1016`（4件）・`#1065`（6件）・`#1067`（11件） | 残り21件の3分割 公開可能切り出し補完バッチ | 個別バッチの公開可能5項目（`id`・表示名・理由・最終確認日・公式リンク）を統合し、内部補助フィールドを除去した **catalog 側 `site/data/not-included.json` へそのまま適用できる単一JSON＋表＋適用手順＋テスト** に一本化（現行公開済み8件・別枠5件は含まない差分のみ） |
| `#1073` | EN/JA 4面（HTMLパネル・README）の事前切替レビュー差分 | レビュー断片diffには触れず、データ層（`site/data/not-included.json` の `cli-unsupported` tier への残り21件追記入力）に特化 |

## 収録ファイル（4ファイル）
1. `not-included-remaining-21-catalog-apply-input.json`: 残り21件のみの `site/data/not-included.json`（`schemaVersion: 1`, `tier: cli-unsupported`）互換 直接適用JSON（SHA-256: `98944b0bf266c2ea320f139555604fb3967f25c6201cf6022d28c7b196a91f96`）
2. `not-included-remaining-21-catalog-apply-table.md`: 残り21件の公開可能5項目一覧表
3. `README.md`: 重複明記・適用手順・ロールバック手順・検証方法
4. `test_not_included_remaining_21_apply_input.py`: オフライン検証テスト（3件）

## catalog 側ページ表示への適用手順（オーナー承認後に実行）
1. **前提確認（読み取り専用）**:
   - 対象リポジトリ（承認済み `catalog` リポジトリ）の `site/data/not-included.json` に現行8件（`cli-unsupported`）と別枠5件（`official-not-adopted-self-built`）が存在し、残り21件の `id` と重複がないことを確認する。
   - 本パックの `not-included-remaining-21-catalog-apply-input.json` の SHA-256（`98944b0bf266c2ea320f139555604fb3967f25c6201cf6022d28c7b196a91f96`）を照合する。
2. **マージ適用**:
   - `site/data/not-included.json` の `tiers[id="cli-unsupported"].items` 末尾へ、本パック `items` 配列の21要素をそのまま追記する（既存8件および `official-not-adopted-self-built` 5件は変更しない）。
   - 追記後の `cli-unsupported` 件数が `8 + 21 = 29` 件、一意ID数が `29 + 5 = 34` 件であることを検証する。
3. **表示再生成と確認**:
   - `catalog` 側の既存サイト生成・HTML/README描画手順（`#1073` の4面レビュー差分と整合）を実行し、EN/JA両面で29件の表示・リンク切れゼロを確認する。
4. **ロールバック手順**:
   - 表示崩れや意図しない差分が出た場合は `site/data/not-included.json` の追記コミットをリバートし、現行8件状態（`liveNotIncludedJsonSha256: ed962aceaaaebcd29a86d0a638949b79bd6c96d70c47176803537c5227edb855`）へ即時復旧する。

## オフライン検証テスト
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/not-included-remaining-21-catalog-apply-direct-input-v1/test_not_included_remaining_21_apply_input.py
```
