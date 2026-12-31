# Upstream Patch Notice Follow-up Draft: pg_squeeze (`Cybertec-PostgreSQL/pg_squeeze`)

- **Status**: Draft only (not sent upstream)
- **Target Repository**: `cybertec-postgresql/pg_squeeze`
- **Existing Sent Notice Thread**: Issue `#101` (`open`, `ShutenOishi`) — `https://github.com/cybertec-postgresql/pg_squeeze/issues/101`
- **Evidence Patch in `pgextwin/build`**:
  - `extensions/pg_squeeze/patches/pg_squeeze-win32.patch`
  - Blob SHA: `1bf7605b525a91ede138394d807814d312f5ff58` (`5,396` bytes)
  - URL: `https://github.com/pgextwin/build/blob/main/extensions/pg_squeeze/patches/pg_squeeze-win32.patch`

---

## English Draft (Follow-up Comment on Issue `#101`)

### Body

Hello `pg_squeeze` maintainers,

Following up on this issue, here is the Windows/MSVC compatibility patch we currently carry downstream in `pgextwin/build` for reference (no merge or official Windows support is requested):

- https://github.com/pgextwin/build/blob/main/extensions/pg_squeeze/patches/pg_squeeze-win32.patch

The patch touches `pg_squeeze.c`, `pg_squeeze.h`, `pgstatapprox.c`, and `worker.c`. Representative changes include removing redundant `extern Datum ... (PG_FUNCTION_ARGS);` forward declarations before `PG_FUNCTION_INFO_V1(...)` (e.g., `squeeze_table`, `get_heap_fillfactor`, `get_heap_freespace`, `squeeze_stop_worker`) and adjusting background worker initialization / `squeeze_worker_main` for Windows/MSVC builds.

*(Note: our downstream patch file also contains a version string line change in `PG_MODULE_MAGIC_EXT` that is specific to our build and not part of the MSVC compatibility fix.)*

Please feel free to use any part of this patch or disregard/close this issue if Windows/MSVC builds are outside the project's scope.

Best regards,
Shuten Oishi
Maintainer, pgextwin

---

## 日本語訳

`pg_squeeze` メンテナの皆様

本 Issue のフォローアップとして、現在 `pgextwin/build` で保持している Windows/MSVC 互換パッチを参考情報として共有いたします（取り込みや公式 Windows サポートをお願いするものではありません）。

- https://github.com/pgextwin/build/blob/main/extensions/pg_squeeze/patches/pg_squeeze-win32.patch

本パッチは `pg_squeeze.c`, `pg_squeeze.h`, `pgstatapprox.c`, `worker.c` を対象としています。代表的な変更として、`PG_FUNCTION_INFO_V1(...)` 直前の冗長な `extern Datum ... (PG_FUNCTION_ARGS);` 前方宣言の削除（`squeeze_table`, `get_heap_fillfactor`, `get_heap_freespace`, `squeeze_stop_worker` 等）および Windows/MSVC ビルド向けのバックグラウンドワーカー初期化・`squeeze_worker_main` の調整が含まれます。

（補足: パッチファイル内にはダウンストリームビルド固有の `PG_MODULE_MAGIC_EXT` バージョン表記変更も 1 行含まれていますが、これは MSVC 互換修正自体の一部ではありません。）

Windows/MSVC ビルドがプロジェクトの対象外であれば無視・クローズしていただいて問題ありません。必要な箇所があればご自由に参照してください。

Shuten Oishi
Maintainer, pgextwin

---

## 送信前チェック事項（Pre-send Checklist）

- **宛先確認**: `https://github.com/cybertec-postgresql/pg_squeeze/issues/101`（既存オープン Issue `#101` へのフォローアップコメント）。
- **根拠パッチとの整合**: `pgextwin/build` の `extensions/pg_squeeze/patches/pg_squeeze-win32.patch`（blob `1bf7605b525a91ede138394d807814d312f5ff58`）の対象ファイル一覧・冒頭 hunks と一致。
- **混入差分の注意**: パッチ冒頭 hunk に `PG_MODULE_MAGIC_EXT(.name = "pg_squeeze", .version = "1.9.5")` → `"1.9.6"` の変更が混入していることを確認済み。本文でダウンストリーム固有差分である旨を明記済み（送信前に必要に応じ分離確認すること）。
- **未確認事項・断定回避**:
  - 上流最新 `HEAD` への適用可否、テスト済み PostgreSQL / MSVC バージョン、外部連絡先は未記載。
- **送信禁止確認**: 上流への送信は未実施。人間の確認・承認後にのみ送信すること。
