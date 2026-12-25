# 残り10枠の採用設計と診断手順

設計を各拡張1案に確定する。Windows 実行判定は **HOLD**。診断 286/296、修正待ち 10、正式 0/296 を維持する。ここには自動適用、ワークフロー変更、既存 PR の更新、署名、公開、マージは含めない。

| 対象 | 採用する完全パッチ | 最初の判定順 |
|---|---|---|
| rum 1.3.15 | [限定B・複数キーの厳密整列](../../../extensions/rum/patches/final-ten.PROPOSAL.patch) | 16.16 → 19.0 → 15.20 / 17.12 / 18.7 |
| pg_tle 1.5.3 | [v3・ポリシー応答検査](../../../extensions/pg_tle/patches/final-ten.PROPOSAL.patch) | 17.12 → 19.0 → 15.20 / 16.16 / 18.7 |

[inputs.json](inputs.json) に全参照 HEAD、取得した readback.json の SHA-256、供給用の原本・パッチ・適用後各ファイル・fixture tree・SDK を固定した。旧 #531 と #532 の DLL は対象外。両パッチとも原本に一度だけ適用する。旧提案との重ね掛けは禁止。rum の PG19 のみ既存 pg19-compat.patch を追加する。

## 判断の根拠

- **rum** は #536 → #545 の限定Bを採用する。#538 が比較した #533 は先行案。#541 の通り、#529 の型互換性判定だけでは元の条件を満たす TID がすべて残ると証明できない。除外済みの行は executor で復元できない。#538 の指摘を取り込んだ #545 の型・所有元・演算子・float_ops 検査、EVERYTHING 駆動、fuzzy 無効化、materialized entry の RegularScan、元の条件と全距離の再検査を維持する。
- **追加の実測修正**。#542 のデータと #547 の pure_mixed_f4_f8_attno2 で、先頭の距離が共に NULL の場合に次の距離が 89,4,3,2 の順で返った。正解は 2,3,4,89。手元の PG19.0 の nodeIndexscan.c の cmp_orderbyvals は NULL 同士で直ちに 0 を返す。全キー一律の下限値で再整列キューに渡す方式ではこのケースを解消できない。
- 単一キーには型付き負の無限大を維持する。複数キーは同一 MVCC snapshot で候補を HOT 追跡し、検証済みの距離関数だけで全キーを先に整列する。数値・NaN・NULL の区分と値を既存の外部ソートに渡し、元の root TID と正確な距離を返す。両方の再検査を残す。追加のヒープ参照コストがある。対象は通常の heap の実列と検証済みの composite、float8、tsquery 距離に限定。未対応構成はエラーで停止。NULL query フィールドは Datum 変換前に検査し、元のエラーを条件再検査後まで遅延する。
- **pg_tle** は #469 v2 の所有権と終了状態に対する #534 / #535 の懸念を受け、#537 v3 の世代・要求所有者・DB・mode・READY・終端結果を分離する設計を採用する。passcheck は対応する handle の STOPPED または未登録を確認して再利用。終了不明時は隔離し、正常再起動で回復する。#539 の指摘に対して clientauth の非 NULL 入力には SPI の nulls=NULL を渡し、結果行・列を検査してから参照する。passcheck の未使用 Datum も初期化した。
- **診断用の互換性判断**。空文字と成功した void は許可、非空文字と例外は拒否。上流 TAP 004 case 5 に従って表の先頭行先頭列を評価する。NULL text、空集合、非対応型は拒否する。起動時 OFF から ON は再起動待ちを LOG に残し、REQUIRE は skip 以外を拒否する。後者と未定義の応答の扱いは診断案の決定であり、製品互換性について上流の承認は得ていない。

## GitHub Actions の実測

| 対象と Run | 読み取った結果 | 次に直す点 |
|---|---|---|
| #542 [PG16](https://github.com/pgextwin/pgextwin-build-staging/actions/runs/51713774532) | 旧 #531、REGRESS 35/35、追加 13/53。39件は結果一致でも Index Order By 未確認。1件は rum_fuzzy_search_limit 未登録 | 順序付き走査の証拠がない。旧版の距離不一致とも判定できない。下記の実行計画検査を使う |
| #543 [PG17](https://github.com/pgextwin/pgextwin-build-staging/actions/runs/51714171276)・[PG19](https://github.com/pgextwin/pgextwin-build-staging/actions/runs/51714449174) | 旧 #532 v1。両方 10/10、内部の主要確認・停止は true。taskRemoved=true、egressRulesRemoved=false、workspaceRemoved=false で SUITE_INCOMPLETE。pending LOG 未観測、REQUIRE は ALLOWED | [pr-543.patch](pr-543.patch) は StrictMode 下で空の PID 検索結果を配列に保ち、外側の失敗箇所を記録。#549 と同じ箇所を含むので併用しない。元の例外行は不明。タイムアウトや無関係な拒否、旧版、未確認の供給を成功扱いしない |
| #544 [PG17](https://github.com/pgextwin/pgextwin-build-staging/actions/runs/51715398600) | STATIC_SDK_ABI_PREFLIGHT_COMPLETE_RUNTIME_HOLD。ヘッダー構文試験 exit 0 | 新しい DLL のコンパイル・ロードと PG19 callback は未証明 |
| #545 [PG16](https://github.com/pgextwin/pgextwin-build-staging/actions/runs/51715534117)・#548 [再設計版](https://github.com/pgextwin/pgextwin-build-staging/actions/runs/51716928815) | 前者は ACTUAL_TOOLCHAIN の ItemNotFoundException。後者は MSVC 検出成功、ABI_COMPILE_ONLY exit 2、リンク未到達 | [pr-548.patch](pr-548.patch) は IndexScanDesc 用 genam.h を明示し、追加の heap API、パッチ識別子、エラー番号のみの採取を追加。元の MSVC エラー番号は未取得。Linux PG19 向けに版・宣言を調整した構文試験で型未定義を再現し、補完後に解消 |

## 最短の再診断手順

1. **入力を固定する。** Muse が拡張ごとに先頭の1枠から、別の新規ドラフトと単一枠の build-only 実行を準備する。既存の供給処理は #531 / #532、SDK は #546、canary の検査内容は #542 / #543 / #547 を参照する。各 HEAD、patch blob と SHA、tar SHA、EDB の版・サイズ・SHA、SDK HEAD 200・redirect 0、取得権限を照合する。新しい ref、attempt 1、競合実行なし、個別承認原本を再ハッシュした 900 秒以内の sdk_preflight を実行ごとに使う。旧実行を再試行しない。
2. **同じ SDK で ABI 確認と供給を行う。** PG16 は #548 のコピーに pr-548.patch を適用し、本案の rum パッチを指定パスへ置く。プローブをロードせず compile/link/PE 照合に成功してから実パッチをビルドする。同一の検査を承認済みの供給ジョブ冒頭に組み込める場合は重複取得を省く。pg_tle は PG15–18 の既存領域専用 attach、PG19 の request/init/attach、ロック順と worker handle の寿命を、rum は planner、heap/HOT と再整列を、対応する EDB core または同等のベンダー証拠で確認する。未解決の ABI で実行しない。
3. **原本を再ビルドする。** 使い捨ての展開先に対し下記を実施。pg_tle の従来の win32-msvc-compat.patch は既に含まれるため適用しない。adapter 内の二重適用にも注意。各適用後 SHA を inputs.json と照合する。WinFlexBison 2.5.24 のアーカイブ、win_flex.exe、生成した guc-file.c、MSVC x64 の cl/link/dumpbin の実体と引数、ヘッダー、postgres.exe/lib、DLL の import/export 名を記録する。新しい未署名 ZIP、SPDX、SHA256SUMS、run/job/attempt、artifact ID・期限・内外 SHA、SQL/control/ライセンスの一覧を紐付ける。

   ```sh
   # ROOT は本提案の checkout、SRC は選択した原本の展開先
   patch="$ROOT/extensions/$ext/patches/final-ten.PROPOSAL.patch"
   git -C "$SRC" apply --check --whitespace=error "$patch" &&
     git -C "$SRC" apply --whitespace=error "$patch" || exit 1
   if [ "$ext" = rum ] && [ "$major" = 19 ]; then
     git -C "$SRC" apply "$ROOT/extensions/rum/patches/pg19-compat.patch" || exit 1
   fi
   ```

4. **新しい単一枠 canary を別承認で実行する。** 新規供給物に全 pin を更新し、実際にロードした DLL のパスと SHA を照合する。一時 LocalService、外向き通信遮断、ループバック限定、固定 REGRESS、独立した使い捨て DB の順で実施する。旧 pin のラベル変更や旧版 PASS の流用は不可。
   - rum は固定 **35/35** と実際の順序比較の両方を要求する。#542 の SETUP_SQL を使い、#547 の rank_contract.py と canary-rebuild-supply.json の SHA を照合する。[ordered_pairs.py](ordered_pairs.py) の read_pairs に JSON の元バイト列を渡し、各 case で run_pair(case, psql, rank_contract) を呼ぶ。psql は新しい専用セッションで標準入力から実行し、非ゼロ終了なら失敗。各組は同じ REPEATABLE READ で LOAD、GUC 読戻し、実 Index Scan の全 Order By と Seq Scan + Sort、型別バイト、同順位、件数を検査する。未知の計画表現は HOLD。LIMIT 0 は結果だけを検査。明示的 suffix の順序、各 stock index を分離した通常経路、NULL とエラー、generic plan、LATERAL、並行更新と HOT/VACUUM、実バックエンドのメモリ・キャンセルと復旧を別途必須とする。
   - pg_tle は固定 **10/10** と全ライフサイクル検査を要求する。#543 のコピーに pr-543.patch を適用する。OFF 起動時の遷移、skip、READY、許可・拒否の実呼出回数、同時要求、再起動、異常 DB、同一・別 DB の passcheck、キャンセル、世代一致、正常終了と slot 回収を確認する。#546 の分類に従いポリシー拒否と基盤障害を分離する。提案の probe は実 DLL の同一性と終了証拠を検証する新規処理が入るまで意図的に HOLD を返す。これらの証拠と全検査の成立を新しい実行側で結合する。
5. **各枠を独立判定する。** PID・タスク・対象プロセス・規則・作業領域の消失を再照会し、外側の cleanup も必須とする。メタデータだけを返す。全条件合格した枠だけを診断加算する。先頭が通れば別 ABI の PG19、両方が通れば残り3枠を1枠ずつ進める。いずれも正式収録とは分離する。

## 手元での確認範囲

- gh で指定14件の OPEN / draft、HEAD、差分、レビュー、Actions の記録を照合。#529 / #533 / #536 / #545 と #469 / #537 は固定原本への個別適用を検査した。追加の #546–549 も参照した。
- 新規2パッチは原本に厳密適用し、実際にコンパイルしたソースと一致。rum の PG19 互換パッチは逆順でも同じ結果。#542 の 92/92 と #543 の 26/26 は原本と Git blob 一致。上流 SQL と expected は無改変。
- Linux x86-64 PostgreSQL 19.0、一般ユーザーの隔離クラスタ、ローカルソケット、PGXS。rum は 35/35、追加31/31（実順序付き30件と LIMIT 0）。work_mem=64kB でも31/31。別途 4 ループの LATERAL、更新・削除後の外部ソートで 2,907 行かつ distinct ID 2,907、NULL query の XX000 と該当なし0行を確認。pg_tle は 10/10、pending LOG、pending REQUIRE 拒否、再起動後の2 worker、許可・拒否、NULL text と空集合の拒否、void と表の先頭値、拒否後の復旧を確認。両クラスタを正常停止。
- 付属の検証差分は指定 HEAD に適用可能。Windows PowerShell、EDB/MSVC、EXEC_BACKEND、全 worker 終了経路、全負荷条件は今回未検証。単一キーの再整列キューのメモリと複数キーの追加ヒープ参照コストは実機で測る。新規供給物・実行承認は未取得。
