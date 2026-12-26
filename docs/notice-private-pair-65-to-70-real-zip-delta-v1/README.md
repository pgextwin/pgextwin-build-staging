# NOTICE Private BUILD_COMPARE Pair Real-ZIP Delta Verification (`65/83 → 70/83`)

PR `#831`（HEAD `6ca7cd0c1fedf0374041858a03af64dd552ad7af`、`65/83`）の後に `pgextwin/private-prep` 上で新たに完了した **`5` 枠**のみを非重複で実物ダウンロードし、同一 Run の `unsigned-inner.zip` + `readback.json` および PR `#601` / `#815` `deltaMembers` を SHA-256・バイト数で厳密照合した差分証跡パックです。

- **分子進捗**: **`65/83 → 70/83`（+5 件）**
- **PR `#831` との重複**: **0 件**（`#831` 収録の 43 枠を除外した純差分 5 枠のみ収録）
- **同一 Run `unsigned-inner.zip` SHA-256・バイト数 == `readback.json`**: **`5/5`（100%）**
- **`readback.json` `verifiedNoticeMembers` == 実 ZIP メンバー SHA-256・バイト数**: **`5/5`（100%）**
- **PR `#601` / `#815` `deltaMembers` 実 ZIP 厳密照合（SHA-256 + bytes）**: **`7/7`（不一致 0 件）**
- **残り未完了枠**: **`13/83` 枠**（`remaining-missing-slots.csv` 参照）
- **ガバナンス**: `formalBindingCount=0`, `finalProductionNoticeClosure=0/83`, `workflowDispatched=false`, ドラフト PR のみ。

## 新規実測照合 5 枠（`#831` 非重複）

| Slot | Run ID | Head SHA | `unsigned-inner.zip` SHA-256 | PR `#601`/`#815` delta 照合 |
|---|---:|---|---|---|
| `orafce|15` | `51879952850` | `1c802371c2` | `21d638cd78267925...` | 2/2 MATCH |
| `orafce|16` | `51880127296` | `1c802371c2` | `f1001fc810cc3bfc...` | 2/2 MATCH |
| `pglogical|17` | `51879408472` | `4dae85aa63` | `1c06a7cfe17e904e...` | 1/1 MATCH |
| `pglogical|18` | `51879583391` | `4dae85aa63` | `649b246deefdb2ce...` | 1/1 MATCH |
| `pglogical|19` | `51879753931` | `4dae85aa63` | `240c460ee6386c8e...` | 1/1 MATCH |

## 残り 13 枠の不足内容

- `remaining-missing-slots.csv` に全 13 枠を列挙済み（`pgextwin/private-prep` 上での `single-slot-final` `BUILD_COMPARE` 同一 Run `unsigned-inner.zip` + `readback.json` 生成待ち）。
