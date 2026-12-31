# Upstream Patch Notice Follow-up Draft: ip4r (`RhodiumToad/ip4r`)

- **Status**: Draft only (not sent upstream)
- **Target Repository**: `RhodiumToad/ip4r`
- **Existing Sent Notice Thread**: Issue `#31` (`open`, `ShutenOishi`) — `https://github.com/RhodiumToad/ip4r/issues/31`
- **Evidence Patch in `pgextwin/build`**:
  - `extensions/ip4r/patches/win32-msvc-compat.patch`
  - Blob SHA: `8bcd8cb21ae63c5811c97137fe1bcd1846154695` (`35,723` bytes)
  - URL: `https://github.com/pgextwin/build/blob/main/extensions/ip4r/patches/win32-msvc-compat.patch`

---

## English Draft (Follow-up Comment on Issue `#31`)

### Body

Hello `ip4r` maintainers,

Following up on this issue, here is the Windows/MSVC compatibility patch we currently carry downstream in `pgextwin/build` for reference (no merge or official Windows support is requested):

- https://github.com/pgextwin/build/blob/main/extensions/ip4r/patches/win32-msvc-compat.patch

The patch touches `src/ip4r.c`, `src/ip4r_funcs.h`, `src/ip6r.c`, `src/ip6r_funcs.h`, `src/ipaddr.c`, `src/ipr.h`, `src/ipr_internal.h`, `src/iprange.c`, and `src/raw_io.c`. Representative changes include removing `<sys/socket.h>` in `src/ip4r.c` and updating SQL-callable / GiST support function forward declarations (such as `gip4r_consistent` through `gip4r_fetch`) to use `extern IP4R_SQL_EXPORT`.

Please feel free to use any part of this patch or disregard/close this issue if Windows/MSVC builds are outside the project's scope.

Best regards,
Shuten Oishi
Maintainer, pgextwin

---

## 日本語訳

`ip4r` メンテナの皆様

本 Issue のフォローアップとして、現在 `pgextwin/build` で保持している Windows/MSVC 互換パッチを参考情報として共有いたします（取り込みや公式 Windows サポートをお願いするものではありません）。

- https://github.com/pgextwin/build/blob/main/extensions/ip4r/patches/win32-msvc-compat.patch

本パッチは `src/ip4r.c`, `src/ip4r_funcs.h`, `src/ip6r.c`, `src/ip6r_funcs.h`, `src/ipaddr.c`, `src/ipr.h`, `src/ipr_internal.h`, `src/iprange.c`, `src/raw_io.c` を対象としています。代表的な変更として、`src/ip4r.c` からの `<sys/socket.h>` 削除や、GiST サポート関数等の前方宣言（`gip4r_consistent`〜`gip4r_fetch` 等）を `extern IP4R_SQL_EXPORT` へ変更する処理が含まれます。

Windows/MSVC ビルドがプロジェクトの対象外であれば無視・クローズしていただいて問題ありません。必要な箇所があればご自由に参照してください。

Shuten Oishi
Maintainer, pgextwin

---

## 送信前チェック事項（Pre-send Checklist）

- **宛先確認**: `https://github.com/RhodiumToad/ip4r/issues/31`（既存オープン Issue `#31` へのフォローアップコメント）。
- **根拠パッチとの整合**: `pgextwin/build` の `extensions/ip4r/patches/win32-msvc-compat.patch`（blob `8bcd8cb21ae63c5811c97137fe1bcd1846154695`, `35,723` bytes）の対象ファイル一覧・冒頭 hunks と一致。
- **未確認事項・断定回避**:
  - パッチが大きいため（`35,723` bytes）、本文では確認済みの対象ファイル一覧と代表変更のみ記載し、全 hunks の網羅的要約は控えている。必要に応じて送信前に `src/ipr.h` の `IP4R_SQL_EXPORT` 定義等を補足確認すること。
  - 上流最新 `HEAD` への適用可否、テスト済み PostgreSQL / MSVC バージョン、外部連絡先は未記載。
- **送信禁止確認**: 上流への送信は未実施。人間の確認・承認後にのみ送信すること。
