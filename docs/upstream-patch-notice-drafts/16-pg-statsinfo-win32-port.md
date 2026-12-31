# Upstream Patch Notice Draft: pg_statsinfo (`win32-port.patch` & `win32-compat.c`)

- **Status**: Draft only (not sent upstream)
- **Target Repository**: `ossc-db/pg_statsinfo` (GitHub Issues)
- **Upstream Search Check**:
  - `windows OR msvc OR win32 OR pgextwin`: `total_count: 0`
  - `author:ShutenOishi`: `total_count: 0`
- **Evidence Files in `pgextwin/build`**:
  - `extensions/pg_statsinfo/patches/win32-port.patch` — blob `8f18374008e7a60321167becf55976276ba40988` (`22,265` bytes) — `https://github.com/pgextwin/build/blob/main/extensions/pg_statsinfo/patches/win32-port.patch`
  - `extensions/pg_statsinfo/patches/win32-compat.c` — blob `682f4a241a942d87f1af34da11712409c3b384dc` (`1,435` bytes) — `https://github.com/pgextwin/build/blob/main/extensions/pg_statsinfo/patches/win32-compat.c`
  - `extensions/pg_statsinfo/extension.json` — confirms upstream ref `18.0` (commit `add354cc3ad2ef9ad0cb2bca9ac0beba026c81d7`), `postgresql.majors: [18]`, and packaging of `pg_statsinfo.dll`, `pg_statsinfod.exe`, `pg_statsinfo.exe`, and `pg_statsinfo.sql` — `https://github.com/pgextwin/build/blob/main/extensions/pg_statsinfo/extension.json`

---

## English Draft (GitHub Issue)

### Suggested Title

`[FYI] Downstream Windows/MSVC port files for pg_statsinfo (win32-port.patch & win32-compat.c)`

### Body

Hello `pg_statsinfo` maintainers,

I maintain `pgextwin`, an unofficial Windows x64 binary distribution project for PostgreSQL extensions. This is a brief informational note—not a request to add official Windows support or to merge these changes—sharing the Windows/MSVC port files we currently carry downstream in `pgextwin/build` (configured against `ossc-db/pg_statsinfo` ref `18.0`, commit `add354cc3ad2ef9ad0cb2bca9ac0beba026c81d7`, for PostgreSQL 18 only):

1. **`win32-port.patch`**
   - https://github.com/pgextwin/build/blob/main/extensions/pg_statsinfo/patches/win32-port.patch
   - Touches 12 files across the agent and reporter: `agent/bin/maintenance.c`, `agent/bin/pg_control.c`, `agent/bin/pg_statsinfod.c`, `agent/bin/pgut/pgut.h`, `agent/common.h`, `agent/lib/last_xact_activity.c`, `agent/lib/libstatsinfo.c`, `agent/lib/libstatsinfo.h`, `agent/lib/pg_control.c`, `agent/lib/port.c`, `agent/lib/wait_sampling.c`, and `reporter/pgut/pgut.h`.

2. **`win32-compat.c`**
   - https://github.com/pgextwin/build/blob/main/extensions/pg_statsinfo/patches/win32-compat.c
   - Provides a minimal MSVC implementation of `strptime()` (supporting `%Y`, `%m`, `%d`, `%H`, `%M`, `%S`, `%%`, whitespace, and literal characters) and a `pwrite()` wrapper delegating to PostgreSQL's `pg_pwrite()`.

Notes on scope:
- Our `extension.json` currently targets PostgreSQL 18 only (`pg_statsinfo.dll`, `pg_statsinfod.exe`, `pg_statsinfo.exe`, and `pg_statsinfo.sql`); other PostgreSQL major versions are not covered by our configuration.
- We have not checked whether `win32-port.patch` applies cleanly to the latest upstream `HEAD` beyond commit `add354cc3ad2ef9ad0cb2bca9ac0beba026c81d7`.
- No action is requested; please feel free to close this issue or reference any piece of these files as you see fit.

Thank you for maintaining `pg_statsinfo`.

Best regards,
Shuten Oishi
Maintainer, pgextwin

---

## 日本語訳

### タイトル案

`[FYI] pgextwin で保持している pg_statsinfo の Windows/MSVC 移植ファイルの共有（win32-port.patch / win32-compat.c）`

### 本文

`pg_statsinfo` メンテナの皆様

PostgreSQL 拡張機能の非公式 Windows x64 バイナリ配布プロジェクト `pgextwin` を維持している大石です。本 Issue は公式 Windows サポートの追加や変更の取り込みをお願いするものではなく、`pgextwin/build` 側で保持している Windows/MSVC 移植ファイル（`ossc-db/pg_statsinfo` の `18.0` / commit `add354cc3ad2ef9ad0cb2bca9ac0beba026c81d7` を対象、PostgreSQL 18 のみ構成）の情報共有です。

1. **`win32-port.patch`**
   - https://github.com/pgextwin/build/blob/main/extensions/pg_statsinfo/patches/win32-port.patch
   - agent および reporter 配下の 12 ファイル（`agent/bin/maintenance.c`, `agent/bin/pg_control.c`, `agent/bin/pg_statsinfod.c`, `agent/bin/pgut/pgut.h`, `agent/common.h`, `agent/lib/last_xact_activity.c`, `agent/lib/libstatsinfo.c`, `agent/lib/libstatsinfo.h`, `agent/lib/pg_control.c`, `agent/lib/port.c`, `agent/lib/wait_sampling.c`, `reporter/pgut/pgut.h`）を対象としています。

2. **`win32-compat.c`**
   - https://github.com/pgextwin/build/blob/main/extensions/pg_statsinfo/patches/win32-compat.c
   - MSVC 向けの最小限の `strptime()` 実装（`%Y`, `%m`, `%d`, `%H`, `%M`, `%S`, `%%`, 空白およびリテラル文字に対応）と、PostgreSQL の `pg_pwrite()` へ委譲する `pwrite()` ラッパーを提供します。

補足:
- 私共の `extension.json` の対象は現時点で PostgreSQL 18 のみ（`pg_statsinfo.dll`, `pg_statsinfod.exe`, `pg_statsinfo.exe`, `pg_statsinfo.sql`）であり、他のメジャーバージョンは対象外です。
- コミット `add354cc3ad2ef9ad0cb2bca9ac0beba026c81d7` 以降の上流最新 `HEAD` に `win32-port.patch` がそのまま適用できるかは未確認です。
- 具体的な対応をお願いするものではありませんので、そのままクローズしていただいても、必要な箇所だけ参考にしていただいても構いません。

`pg_statsinfo` のメンテナンスに感謝いたします。

Shuten Oishi
Maintainer, pgextwin

---

## 送信前チェック事項（Pre-send Checklist）

- **宛先確認**: `https://github.com/ossc-db/pg_statsinfo/issues`（新規 FYI Issue）。
- **重複確認**: `windows OR msvc OR win32 OR pgextwin` 検索 0 件、`author:ShutenOishi` 検索 0 件。重複スレッドなし。
- **根拠ファイルとの整合**:
  - `extensions/pg_statsinfo/patches/win32-port.patch`（blob `8f18374008e7a60321167becf55976276ba40988`, `22,265` bytes）の対象 12 ファイル一覧を確認済み。
  - `extensions/pg_statsinfo/patches/win32-compat.c`（blob `682f4a241a942d87f1af34da11712409c3b384dc`, `1,435` bytes）の全文を確認済み。
  - `extensions/pg_statsinfo/extension.json` の記載（`upstream.ref: "18.0"`, `commit: "add354cc3ad2ef9ad0cb2bca9ac0beba026c81d7"`, `postgresql.majors: [18]`, パッケージ対象 4 ファイル）を確認済み。
- **未確認事項・断定回避**:
  - `win32-port.patch` が大きいため（`22,265` bytes）、本文では対象 12 ファイル一覧のみを記載し、個別の全 hunk 詳細は断定していない。
  - コミット `add354cc3ad2ef9ad0cb2bca9ac0beba026c81d7` 以降の上流最新 `HEAD` への適用可否は未検証。
  - PG18 単枠収録に関する公開リリース URL・テスト済み MSVC バージョン・外部連絡先は未確認のため本文に含めていない。
- **送信禁止確認**: 上流 `ossc-db/pg_statsinfo` への送信は未実施。人間の確認・承認後にのみ送信すること。
