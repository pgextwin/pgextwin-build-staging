# Upstream Patch Notice Follow-up Draft: credcheck (`HexaCluster/credcheck`)

- **Status**: Draft only (not sent upstream)
- **Target Repository**: `HexaCluster/credcheck`
- **Existing Sent Notice Thread**: Issue `#132` (`open`, `ShutenOishi`) — `https://github.com/HexaCluster/credcheck/issues/132`
- **Evidence Patch in `pgextwin/build`**:
  - `extensions/credcheck/patches/win32-msvc-compat.patch`
  - Blob SHA: `691b67462c8bae3aeeac949bb11892eeb860966c` (`4,485` bytes)
  - URL: `https://github.com/pgextwin/build/blob/main/extensions/credcheck/patches/win32-msvc-compat.patch`

---

## English Draft (Follow-up Comment on Issue `#132`)

### Body

Hello `credcheck` maintainers,

Following up on this issue, here is the Windows/MSVC compatibility patch we currently carry downstream in `pgextwin/build` for reference (no merge or official Windows support is requested):

- https://github.com/pgextwin/build/blob/main/extensions/credcheck/patches/win32-msvc-compat.patch

Summary of changes in `credcheck.c`:
1. Guards `#include <unistd.h>` and `#include <sys/mman.h>` with `#ifndef WIN32`, and defines `MS_ASYNC`, `MS_SYNC`, and `strtok_r` (`strtok_s`) on Windows.
2. Adds `PGDLLEXPORT` to `_PG_init` and `_PG_fini` declarations.
3. Adapts `lastlog_mmap_attach`, `lastlog_msync`, `pgph_mmap_attach`, and `pgph_msync` for Windows/MSVC compilation.

Please feel free to use any part of this patch or disregard/close this issue if Windows/MSVC builds are outside the project's scope.

Best regards,
Shuten Oishi
Maintainer, pgextwin

---

## 日本語訳

`credcheck` メンテナの皆様

本 Issue のフォローアップとして、現在 `pgextwin/build` で保持している Windows/MSVC 互換パッチを参考情報として共有いたします（取り込みや公式 Windows サポートをお願いするものではありません）。

- https://github.com/pgextwin/build/blob/main/extensions/credcheck/patches/win32-msvc-compat.patch

`credcheck.c` に対する変更概要:
1. `#include <unistd.h>` および `#include <sys/mman.h>` を `#ifndef WIN32` で囲み、Windows 向けに `MS_ASYNC`、`MS_SYNC`、`strtok_r`（`strtok_s`）を定義。
2. `_PG_init` および `_PG_fini` 宣言に `PGDLLEXPORT` を追加。
3. `lastlog_mmap_attach`、`lastlog_msync`、`pgph_mmap_attach`、`pgph_msync` を Windows/MSVC ビルドに対応。

Windows/MSVC ビルドがプロジェクトの対象外であれば無視・クローズしていただいて問題ありません。必要な箇所があればご自由に参照してください。

Shuten Oishi
Maintainer, pgextwin

---

## 送信前チェック事項（Pre-send Checklist）

- **宛先確認**: `https://github.com/HexaCluster/credcheck/issues/132`（既存オープン Issue `#132` へのフォローアップコメント）。
- **根拠パッチとの整合**: `pgextwin/build` の `extensions/credcheck/patches/win32-msvc-compat.patch`（blob `691b67462c8bae3aeeac949bb11892eeb860966c`）の diff ヘッダおよび主要変更と一致。
- **未確認事項・断定回避**:
  - 上流最新 `HEAD` への適用可否は未検証。
  - `lastlog_mmap_attach` / `pgph_mmap_attach` の詳細 API 挙動はパッチ全文レビューを送信前に軽く確認してもよい（本文では関数名のみ記載し未検証の挙動断定を回避）。
  - テスト済み PostgreSQL / MSVC バージョン・外部連絡先は未記載。
- **送信禁止確認**: 上流への送信は未実施。人間の確認・承認後にのみ送信すること。
