# Upstream Patch Notice Follow-up Draft: http (`pramsey/pgsql-http`)

- **Status**: Draft only (not sent upstream)
- **Target Repository**: `pramsey/pgsql-http` (follow-up to existing sent notice — **exact thread URL unverified in GitHub Issue/PR search**, see Pre-send Checklist)
- **Evidence Patch in `pgextwin/build`**:
  - `extensions/http/patches/win32-msvc-compat.patch`
  - Blob SHA: `059b22e6bfb91e4242ed69b37be489192f16316b` (`5,934` bytes)
  - URL: `https://github.com/pgextwin/build/blob/main/extensions/http/patches/win32-msvc-compat.patch`

---

## English Draft (Follow-up Comment)

### Body

Hello `pgsql-http` maintainers,

Following up on our earlier note about unofficial Windows x64 builds via `pgextwin`, here is the Windows/MSVC compatibility patch we currently carry downstream in `pgextwin/build` for reference (no merge or official Windows support is requested):

- https://github.com/pgextwin/build/blob/main/extensions/http/patches/win32-msvc-compat.patch

Summary of changes in `http.c`:
1. Guards `#include <regex.h>` with `#ifndef _MSC_VER` and provides an `#ifdef _MSC_VER` line-by-line parser in `header_string_to_array()` matching the existing header regex grammar.
2. Maps `strcasecmp` / `strncasecmp` to `_stricmp` / `_strnicmp` under `#ifdef _MSC_VER`.
3. Adds `PGDLLEXPORT` to `_PG_init`, `_PG_fini`, and the SQL-callable function declarations (`http_reset_curlopt`, `http_list_curlopt`, `http_set_curlopt`, `http_request`, `urlencode`, `urlencode_jsonb`, `bytea_to_text`, `text_to_bytea`).

Please feel free to use any part of this patch or disregard it if Windows/MSVC builds are outside the project's scope.

Best regards,
Shuten Oishi
Maintainer, pgextwin

---

## 日本語訳

`pgsql-http` メンテナの皆様

`pgextwin` による非公式 Windows x64 ビルドについて先にお送りしたご案内のフォローアップとして、現在 `pgextwin/build` で保持している Windows/MSVC 互換パッチを参考情報として共有いたします（取り込みや公式 Windows サポートをお願いするものではありません）。

- https://github.com/pgextwin/build/blob/main/extensions/http/patches/win32-msvc-compat.patch

`http.c` に対する変更概要:
1. `#include <regex.h>` を `#ifndef _MSC_VER` で囲み、`header_string_to_array()` 内に既存のヘッダ正規表現文法に合わせた `#ifdef _MSC_VER` 用の行単位パーサを追加。
2. `#ifdef _MSC_VER` 下で `strcasecmp` / `strncasecmp` を `_stricmp` / `_strnicmp` に対応付け。
3. `_PG_init`、`_PG_fini`、および SQL 呼び出し可能関数宣言（`http_reset_curlopt`, `http_list_curlopt`, `http_set_curlopt`, `http_request`, `urlencode`, `urlencode_jsonb`, `bytea_to_text`, `text_to_bytea`）に `PGDLLEXPORT` を追加。

Windows/MSVC ビルドがプロジェクトの対象外であれば無視していただいて問題ありません。必要な箇所があればご自由に参照してください。

Shuten Oishi
Maintainer, pgextwin

---

## 送信前チェック事項（Pre-send Checklist）

- **宛先・既存スレッド確認（要確認）**: `pramsey/pgsql-http` の GitHub Issues/PR 検索（`pgextwin` および `author:ShutenOishi`）では 0 件だった。送信済み案内の正確なスレッド URL（Discussion 等の別チャネルを含む）は未確認のため、送信前に必ず実スレッドを特定すること。
- **根拠パッチとの整合**: `pgextwin/build` の `extensions/http/patches/win32-msvc-compat.patch`（blob `059b22e6bfb91e4242ed69b37be489192f16316b`）の実体内容と一致。
- **未確認事項・断定回避**:
  - 上流最新 `HEAD` への適用可否は未検証。
  - テスト済み PostgreSQL / MSVC / libcurl の固定バージョン数値および外部連絡先は未記載。
- **送信禁止確認**: 上流への送信は未実施。人間の確認・承認後にのみ送信すること。
