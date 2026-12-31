# Upstream Patch Notice Follow-up Draft: pglogical (`2ndQuadrant/pglogical`)

- **Status**: Draft only (not sent upstream)
- **Target Repository**: `2ndQuadrant/pglogical`
- **Existing Sent Notice Thread**: Issue `#536` (`open`, `ShutenOishi`) — `https://github.com/2ndQuadrant/pglogical/issues/536`
- **Upstream Attribution**: Patch header credits `ljackwilson` and `MickeyYadav` from `https://github.com/2ndQuadrant/pglogical/issues/442`.
- **Evidence Patch in `pgextwin/build`**:
  - `extensions/pglogical/patches/win32-msvc-compat.patch`
  - Blob SHA: `06f5797641f58b5ca3c30e3394f6c78dbb34d623` (`8,006` bytes)
  - URL: `https://github.com/pgextwin/build/blob/main/extensions/pglogical/patches/win32-msvc-compat.patch`

---

## English Draft (Follow-up Comment on Issue `#536`)

### Body

Hello `pglogical` maintainers,

Following up on this issue, here is the Windows/MSVC compatibility patch we currently carry downstream in `pgextwin/build` for reference (no merge or official Windows support is requested):

- https://github.com/pgextwin/build/blob/main/extensions/pglogical/patches/win32-msvc-compat.patch

This patch is derived from the community Windows build fixes contributed by `ljackwilson` and `MickeyYadav` in issue #442 (https://github.com/2ndQuadrant/pglogical/issues/442), wrapped in `#ifdef WIN32` so non-Windows behavior remains unchanged. It covers:
1. `pglogical.c`, `pglogical_output.c`, `pglogical_output_plugin.c`, `pglogical_worker.c`, `pglogical_worker.h`: `PGDLLEXPORT` declarations and `#if defined(WIN32) && PG_VERSION_NUM >= 150000` shared-memory startup hook wiring.
2. `pglogical_create_subscriber.c`: Windows build compatibility adjustments (including `sys/stat.h` exclusion and subscriber catchup start handling).
3. `pglogical_sync.c`: `QuoteWindowsArgvElement` / `exec_cmd_win32` linkage and type adjustments.

Please feel free to use any part of this patch or disregard/close this issue if Windows/MSVC builds are outside the project's scope.

Best regards,
Shuten Oishi
Maintainer, pgextwin

---

## 日本語訳

`pglogical` メンテナの皆様

本 Issue のフォローアップとして、現在 `pgextwin/build` で保持している Windows/MSVC 互換パッチを参考情報として共有いたします（取り込みや公式 Windows サポートをお願いするものではありません）。

- https://github.com/pgextwin/build/blob/main/extensions/pglogical/patches/win32-msvc-compat.patch

本パッチは Issue #442（https://github.com/2ndQuadrant/pglogical/issues/442）にて `ljackwilson` 氏および `MickeyYadav` 氏が共有された Windows ビルド修正をベースに、非 Windows の挙動を変えないよう `#ifdef WIN32` で囲んで整理したものです。主な変更箇所は以下の通りです。
1. `pglogical.c`, `pglogical_output.c`, `pglogical_output_plugin.c`, `pglogical_worker.c`, `pglogical_worker.h`: `PGDLLEXPORT` 宣言の追加、および `#if defined(WIN32) && PG_VERSION_NUM >= 150000` での共有メモリ起動フック設定。
2. `pglogical_create_subscriber.c`: Windows ビルド互換修正（`sys/stat.h` 除外および subscriber catchup 起動時の処理など）。
3. `pglogical_sync.c`: `QuoteWindowsArgvElement` / `exec_cmd_win32` のリンケージ・型修正。

Windows/MSVC ビルドがプロジェクトの対象外であれば無視・クローズしていただいて問題ありません。必要な箇所があればご自由に参照してください。

Shuten Oishi
Maintainer, pgextwin

---

## 送信前チェック事項（Pre-send Checklist）

- **宛先確認**: `https://github.com/2ndQuadrant/pglogical/issues/536`（既存オープン Issue `#536` へのフォローアップコメント）。
- **クレジット・ライセンス確認**: パッチ冒頭の記載どおり Issue `#442` の `ljackwilson` / `MickeyYadav` 氏への帰属を明記済み。`THIRD_PARTY_NOTICES.md` への言及がパッチコメントにあることも確認済み。
- **根拠パッチとの整合**: `pgextwin/build` の `extensions/pglogical/patches/win32-msvc-compat.patch`（blob `06f5797641f58b5ca3c30e3394f6c78dbb34d623`）の内容・diff ヘッダと一致。
- **未確認事項・断定回避**:
  - 上流最新 `HEAD` への適用可否は未検証。
  - テスト済みバージョンの固定数値はパッチヘッダの記載をそのまま外部事実として転記せず本文から除外済み。
  - 外部連絡先は未記載。
- **送信禁止確認**: 上流への送信は未実施。人間の確認・承認後にのみ送信すること。
