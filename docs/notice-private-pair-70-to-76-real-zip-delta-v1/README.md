# NOTICE Private BUILD_COMPARE Pair Real-ZIP Delta Verification (`70/83 → 76/83`)

PR `#833`（HEAD `db493dba3f3875a8d0128790b0454266650bcecd`、`70/83`）の後に `pgextwin/private-prep` 上で新たに完了した **`6` 枠**のみを非重複で実物ダウンロードし、同一 Run の `unsigned-inner.zip` + `readback.json` および PR `#601` / `#815` `deltaMembers` を SHA-256・バイト数で厳密照合した差分証跡パックです。

- **分子進捗**: **`70/83 → 76/83`（+6 件）**
- **既存 PR（`#815`/`#817`/`#827`/`#829`/`#831`/`#833`/`#834`）との重複**: **0 件**（`#831` の 43 枠＋`#833` の 5 枠 = 計 48 枠を除外した純差分 6 枠のみ収録。`#834` は workflow/runtime 結合 PR であり非重複）
- **同一 Run `unsigned-inner.zip` SHA-256・バイト数 == `readback.json`**: **`6/6`（100%）**
- **`readback.json` `verifiedNoticeMembers` == 実 ZIP メンバー SHA-256・バイト数**: **`6/6`（100%）**
- **PR `#601` / `#815` `deltaMembers` 実 ZIP 厳密照合（SHA-256 + bytes）**: **`9/9`（不一致 0 件）**
- **残り未完了枠**: **`7/83` 枠**（`remaining-missing-slots.csv` 参照）
- **ガバナンス**: `formalBindingCount=0`, `finalProductionNoticeClosure=0/83`, `workflowDispatched=false`, ドラフト PR のみ。

## 新規実測照合 6 枠（`#831`/`#833` 非重複）

| Slot | Run ID | Head SHA | `unsigned-inner.zip` SHA-256 | PR `#601`/`#815` delta 照合 |
|---|---:|---|---|---|
| `orafce|17` | `51880294787` | `1c802371c2` | `e53d85dce9b838d6...` | 2/2 MATCH |
| `orafce|18` | `51880436407` | `1c802371c2` | `833c50f44fc531d1...` | 2/2 MATCH |
| `orafce|19` | `51880604631` | `1c802371c2` | `d0e0de7ea6e980e0...` | 2/2 MATCH |
| `pg_stat_monitor|15` | `51880742589` | `1c802371c2` | `e57a17921158c5f9...` | 1/1 MATCH |
| `pg_stat_monitor|16` | `51880877555` | `1c802371c2` | `5b5b1e2054fc0e56...` | 1/1 MATCH |
| `pg_stat_monitor|17` | `51881046545` | `1c802371c2` | `3cb96bb68cb5f178...` | 1/1 MATCH |

## 残り 7 枠の不足内容

- `remaining-missing-slots.csv` に全 7 枠を列挙済み（`pgextwin/private-prep` 上での `single-slot-final` `BUILD_COMPARE` 同一 Run `unsigned-inner.zip` + `readback.json` 生成待ち）。
