# WinGet / Scoop 提出入力 新 EXE（`cli-v1.0.0`）SHA-256 整合 直接入力（2/2）

- **パック ID**: `seo-winget-scoop-new-sha-direct-input-v1`
- **状態**: `direct-input-only`（**実登録・実提出なし／SEO 外部施策 0/6 件維持**）
- **進捗**: **winget／Scoop 提出入力の新 SHA 整合 0/2 件 → 2/2 件**（分母・ゲート・未完了項目の追加なし）
- **対象外・非重複**: 既存 staging PR `#1663`（テンプレート文面）および `#1685`（旧 EXE `9,881,600 bytes` / `c83dbc86...` 時点マニフェスト）を改変・重複させず、新 EXE 差し替え後の確定値（実測済み）へ揃える最小直接入力のみを収録しています。

## ライブ実測した新 `cli-v1.0.0` 資産事実（`pgextwin/catalog`）

| 項目 | ライブ実測値 |
| --- | --- |
| Release タグ | `cli-v1.0.0`（`https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0`） |
| `pgextwin.exe` URL | `https://github.com/pgextwin/catalog/releases/download/cli-v1.0.0/pgextwin.exe` |
| `pgextwin.exe` サイズ | `10,091,520 bytes`（更新日時 `2026-12-28T09:22:52Z`） |
| `pgextwin.exe` SHA-256（小文字・Scoop 用） | `a86f8fc14f0ca887b039afe87c82d57ea523be8a0730d2d2a002eb36c878fbbe` |
| `pgextwin.exe` SHA-256（大文字・WinGet 用） | `A86F8FC14F0CA887B039AFE87C82D57EA523BE8A0730D2D2A002EB36C878FBBE` |
| `SHA256SUMS.txt` SHA-256 / サイズ | `07d112b2b56b0b114af1272d800332268360be039c07c488ddf5fefd75131d64` / `368 bytes`（`pgextwin.exe` 行と完全一致） |

## 収録ファイル

1. `winget-new-sha-direct-input.md` — WinGet（1/2）：`1.28.0` 確定版 3 YAML・`microsoft/winget-pkgs` 提出 PR 文面・`#1663`/`#1685` からの最小差分
2. `scoop-new-sha-direct-input.md` — Scoop（2/2）：確定版 `bucket/pgextwin.json`・Path B 独自バケット README / Path A Main PR 文面・`#1663`/`#1685` からの最小差分
3. `winget-scoop-new-sha-sync.json` — WinGet / Scoop 2 件の機械可読直接適用入力（`#1685` 向け exact hunk 差分＋確定値）
4. `test_winget_scoop_new_sha_direct_input.py` — ライブ `cli-v1.0.0` API / `SHA256SUMS.txt` 整合検証テスト

## 検証コマンド

```bash
python3 -m unittest discover -s docs/seo-winget-scoop-new-sha-direct-input-v1 -p 'test_*.py' -v
```
