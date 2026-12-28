# 公開面既知欠陥 13 件 ライブ実測・最小直接適用入力パック（v1）

- **パック ID**: `public-known-defects-13-direct-apply-v1`
- **状態**: `direct-apply-input-only`（**本番未適用・正式収録／公開／実署名／マージ／上流送信／SEO 実登録なし**）
- **対象分母**: 既知欠陥 **13 件固定**（新規欠陥・分母・ゲート追加なし）
- **実測基準 HEAD**:
  - `pgextwin/build@main`: `05da3747ec06f635fd0c5fc2c3acadeba8259a8e`（`2026-12-28T09:25:41Z`）
  - `pgextwin/catalog@main`: `9ce12e301e2efe2de0b116612e871d22c3505ec8`（`2026-12-28T09:30:05Z`）
- **実測サマリー**: **解消済み 0/13 件** / **未解消（今回直接適用 ready）13/13 件** → 公開面既知欠陥 直接適用 ready **13/13 件**（未解決トークン 0 件・即適用可能）

## 13 件の内訳（全件未解消・現在 `main` へそのまま適用可能）

| ID | 出典 PR | 対象リポジトリ・ファイル | 実測行 | 現在 `main` 状態 | 修正概要 |
| --- | --- | --- | ---: | --- | --- |
| `DEFECT-01` | `#1688` (`NONINC-01`) | `pgextwin/catalog:site/data/not-included.json` | L270 | 未解消 | 誤字「対象バイト」→「対象バイナリ」 |
| `DEFECT-02` | `#1688` (`NONINC-02`) | `pgextwin/catalog:site/ja/index.html` | L25 | 未解消 | 誤字「対象バイト」→「対象バイナリ」 |
| `DEFECT-03` | `#1688` (`NONINC-03`) | `pgextwin/catalog:README_ja.md` | L25 | 未解消 | 誤字「対象バイト」→「対象バイナリ」 |
| `DEFECT-04` | `#1688` (`NONINC-04`) | `pgextwin/build:README.md` | L34 | 未解消 | `## 4. Related Documentation` 末尾へ非収録一覧（29件）リンク追加 |
| `DEFECT-05` | `#1688` (`NONINC-05`) | `pgextwin/build:README_ja.md` | L34 | 未解消 | `## 4. 関連ドキュメント` 末尾へ非収録一覧（29件）リンク追加 |
| `DEFECT-06` | `#1690` (`INC63-01`) | `pgextwin/catalog:site/en/index.html` | L43 | 未解消 | 旧見出し `## Central candidates` → `## Central extensions` |
| `DEFECT-07` | `#1690` (`INC63-02`) | `pgextwin/catalog:site/ja/index.html` | L43 | 未解消 | 旧見出し `## 中央ビルド候補` → `## 中央ビルド収録拡張` |
| `DEFECT-08` | `#1690` (`INC63-03`) | `pgextwin/catalog:README.md` | L47 | 未解消 | 旧見出し `## Central candidates` → `## Central extensions` |
| `DEFECT-09` | `#1690` (`INC63-04`) | `pgextwin/catalog:README_ja.md` | L43 | 未解消 | 旧見出し `## 中央ビルド候補` → `## 中央ビルド収録拡張` |
| `DEFECT-10` | `#1691` (`CLI-CMD-01`) | `pgextwin/catalog:site/en/docs/index.md` | L17 | 未解消 | `postgis --origin central` → `vector --origin central` |
| `DEFECT-11` | `#1691` (`CLI-CMD-02`) | `pgextwin/catalog:site/ja/docs/index.md` | L17 | 未解消 | `postgis --origin central` → `vector --origin central` |
| `DEFECT-12` | `#1691` (`CLI-CMD-03`) | `pgextwin/build:README.md` | L16 | 未解消 | `postgis --origin central` → `vector --origin central` |
| `DEFECT-13` | `#1691` (`CLI-CMD-04`) | `pgextwin/build:README_ja.md` | L16 | 未解消 | `postgis --origin central` → `vector --origin central` |

## 検証コマンド

```bash
python3 -m unittest discover -s docs/public-known-defects-13-direct-apply-v1 -p 'test_*.py' -v
```
