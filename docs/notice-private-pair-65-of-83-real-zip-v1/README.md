# NOTICE Private BUILD_COMPARE Pair Real-ZIP Verification (`52/83 → 65/83`)

`pgextwin/private-prep`（`candidate/final-296-v1`, HEAD `4dae85aa636583999014a3821fd9c487fb8fb0c6`）上で完了済みの `single-slot-final` artifact（同一 Run の `unsigned-inner.zip` + `readback.json` 対）を実物ダウンロードし、実 ZIP・実メンバーの SHA-256／バイト数を PR `#601` / `#815` 期待値と全件照合した記録です。

- **分子進捗（Muse 基準 `52/83` 対比）**: **`52/83 → 65/83`（+13 件）**
- **分子進捗（PR `#810` / `#815` 基準 `22/83` 対比）**: **`22/83 → 65/83`（+43 件）**
- **同一 Run `unsigned-inner.zip` SHA-256・バイト数 == `readback.json`**: **`43/43`（100%）**
- **`readback.json` `verifiedNoticeMembers` == 実 ZIP メンバー SHA-256・バイト数**: **`43/43`（100%）**
- **PR `#601` / `#815` `deltaMembers` 実 ZIP 厳密照合（SHA-256 + bytes）**: **`85/85`（`43/43` 枠、不一致 0 件）**
- **残欠落枠**: **`18/83` 枠**（`pglogical|17..19` 3 枠 + PR `#827` 依存 15 枠）
- **ガバナンス**: `formalBindingCount=0`, `finalProductionNoticeClosure=0/83`, `workflowDispatched=false`, ドラフト PR のみ。

## 既存 PR との非重複確認

- `#810` / `#815`: private BUILD_COMPARE pair は `22/83` のみ記録（残り 61 枠は過去 staging ZIP のみ）。
- `#817` / `#827` / `#828` / `#829`: eligibility・外部入力 intake・producer 配線 PR であり、今回 `4dae85aa` 上で完了した実 Run 43 枠の同一 Run 実 ZIP・実メンバー SHA-256 照合記録は未収録。重複 **0 件**。

## 新規実測照合 43 枠の内訳（既存 22 枠と合算 65/83）

| Extension | 新規実測枠数 | 同一 Run SHA-256 一致 | PR `#601`/`#815` delta 実 ZIP 照合 |
|---|---:|---:|---|
| `hypopg` | 5 | 5/5 | PASS |
| `odbc_fdw` | 5 | 5/5 | PASS |
| `pg_cron` | 1 | 1/1 | PASS |
| `pg_show_plans` | 5 | 5/5 | PASS |
| `pg_squeeze` | 5 | 5/5 | PASS |
| `pglogical` | 2 | 2/2 | PASS |
| `pgmq` | 5 | 5/5 | PASS |
| `pgq` | 5 | 5/5 | PASS |
| `pldebugger` | 5 | 5/5 | PASS |
| `set_user` | 5 | 5/5 | PASS |

## 残り 18 枠の不足内容（`65/83 → 83/83`）

1. **現行 `4dae85aa` で dispatch 対象・Run 完了待ち（3 枠）**: `pglogical|17`, `pglogical|18`, `pglogical|19`
   - `pglogical|15`・`pglogical|16` は既に成功・実 ZIP 照合済み。残り 3 枠は同一 Run の `unsigned-inner.zip` + `readback.json` 生成待ち。
2. **PR `#827`（`990be16dc3`）適用＋dispatch 待ち（15 枠）**: `h3|15..19`（5 枠）、`orafce|15..19`（5 枠）、`pg_stat_monitor|15..19`（5 枠）
   - 固定 local wheel（`orafce`・`pg_stat_monitor`）および H3 core intake（`h3`）を `private-prep` に反映してから `single-slot-final` `BUILD_COMPARE` を実行する必要がある。

## オフライン検証

```bash
python3 -m py_compile docs/notice-private-pair-65-of-83-real-zip-v1/test_notice_private_pair_65.py
python3 docs/notice-private-pair-65-of-83-real-zip-v1/test_notice_private_pair_65.py
```
