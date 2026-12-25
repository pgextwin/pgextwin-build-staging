# PGPORT 単一枠の実入口適用リハーサル（NO-GO）

既存 #609 数値policyと #622 static証跡拒否を実コードとして再利用し、#592 固定単一枠frame（37 BUILD_COMPARE / 37 conditional runtime / 8 bridge）へ接続する読み取り専用入口を実装した。#619本体、既存診断結果、adapter、metadata、workflowに変更はない。実private標準workflowは現在不在、実trusted Windows host原本9/実受入0。**実適用は正式公開後、既存の個別許可・host/owned isolation・actual port ownershipを成立させてから。build-onlyや公開前の新gateにしない。** このscript自体は候補のofflineリハーサルのみで、実dispatch input・権限・PG起動・port予約を一切生成しない。

## 既存実コードへの具体挿入

- #609の実anchor：公開base 33e169cc の metadata/postgresql.json (blob 627b36b…) は PG14–19 の6行すべて旧55432。実private現候補でも中央5/5は55432、今回read-only確認。中央の選択済実rowを15432等の独立レビュー済み固定候補へ同期するのは将来。PG14 archiveはそのまま。旧行を読んだruntime rowは自動再割当せず全HOLD。
- [resolve-matrix.ps1](https://github.com/pgextwin/pgextwin-build-staging/blob/33e169ccceb5b2b73b289deba6874a5f6eaa44ab/scripts/resolve-matrix.ps1#L152) はmetadata rowを伝播。既存 #592 のexact frame/真正票/actual private route確認後、**実hostの既存隔離・所有確認後かつ startup前**でこの入口を組み込む。プラン上のBUILD_COMPAREにはlisten portを要求しない。フレームのmode・slot・scopeが固定 #592 と一致しない時はHOLD。普通251枠の実routeは未定なので、既存優先45以外に仮想新scopeを割り当てない。
- [invoke-central-build.ps1](https://github.com/pgextwin/pgextwin-build-staging/blob/33e169ccceb5b2b73b289deba6874a5f6eaa44ab/scripts/invoke-central-build.ps1#L170) 共通smoke呼出の既存 -PgPort 引数（実private候補にも同anchor）及び [invoke-windows-package.ps1 L46](https://github.com/pgextwin/pgextwin-build-staging/blob/33e169ccceb5b2b73b289deba6874a5f6eaa44ab/scripts/invoke-windows-package.ps1#L46) が挿入点。legacy installerの PGPORT=$TestPort export (#609 anchor) に任意fallbackを追加せず、未来の正規local SDK/owned smoke入口へ同じ確定値を明示引数で引渡す。旧Chocolatey/GET/finalizer routeを起動しない。child env allowlistを拡張しない。
- common smokeはmetadata-selected 1候補だけ。実sourceのstrict3（ip4r/pguint/q3c）は実routeの同port宣言へ同期、局所fallback3（pg_qualstats/pg_store_plans/pg_variables）は呼出側値のみとする。コメント/文字列の49152～65535を見つけただけでguard成立と判定しない。実script変更とレビューは未来の対象routeで行い、既存実private sourceを今回は変更しない。
- RUM/pg_tle等の既存owned allocatorはmain・補助clusterの事前宣言候補の中から選ぶ。bind(0)、無断のrange総当たり、競合後のconf/pgpass差替え、他service操作をしない。PG以外のHTTP fixture listener/client ephemeralには適用しない。選ぶ値は既定49152–65535、実dynamic・実excluded・実local TCP use・他owned clusterのいずれにも含まれないこと。候補後の競合raceは残り、実LocalService所有workerによるloopback exclusive bind、PID/creation/data-directory/port/正常停止確認は従来どおり別。候補結果をactual isolation/owned startup証跡として使わない（#622維持）。

## 入口の実行可能なデータリハーサル

固定public objectsを同一ローカルread-onlyディレクトリへ準備。#609 71818ca4 の scripts/check-pgport-policy.py、#592 89260da2 の docs/final-candidate-dispatch-preparation-v1/slot-plan.json、#622 a18792d4 の scripts/review-final-private-build-output.py を各basenameで置く。Git blob、bytes、SHA-256を実コードで固定。

    python3 -B scripts/rehearse-pgport-single-slot-entry.py --reviewed-inputs <absolute-reviewed-dir> --frame <exact-original-592-frame.json>

BUILD_COMPAREは NOT_APPLICABLE_BUILD_ONLY (exit0, portなし)のみ。runtimeでmetadata/route/observation/raw-readbacksがなければHOLD exit2。

    python3 -B scripts/rehearse-pgport-single-slot-entry.py \
      --reviewed-inputs <absolute-reviewed-dir> --frame <exact-original-592-runtime-frame.json> \
      --metadata <actual-reviewed-metadata.json> --route <reviewed-private-entry-record.json> \
      --observation <reviewed-private-host-observation-shape.json> --bound-readbacks <local-raw-path-map.json>

未来の私的入力項目（現実値は未供給、以下は型仕様であって実承認・証跡ではない）:
- frame: existing #592 original schema/slot_key/mode/scope。実frameと既存approval/route/hostの外部独立reviewは従来の前提。ここではそのshaを結合するが真正票を生成・認証しない。
- route: schema pgextwin.pgport-worker-entry-rehearsal/v1、frameSha256、metadataSha256、slot_key/mode/scope（frameと完全一致）、entry COMMON_SMOKE または OWNED_CLUSTER、argumentName PgPort または selectedLoopbackPort、consumerPortPolicy USE_EXACT_CALLER_PORT_NO_FALLBACK、declaredPorts（明示ordered unique整数）、strictPort（実review済みexact要求、なければnull）、otherOwnedPorts。commonでは1候補しか許さずmetadata値と一致必須。OWNED_CLUSTERはactual approved routeで意味付けされた別owned clusterだけ。typed contract自体は実script証明でない。
- observation: schema pgextwin.pgport-local-observation-rehearsal/v1、frameSha256、normalizedObservationIndependentlyReviewed、snapshot（既存#609 shape：Windows/IPv4/TCP dynamicIntervals/excludedIntervals/localTcpPorts）、readbacksは dynamicport/excludedportrange/localTcpPorts の3役、各 status completed、exitCode整数0、formatReviewed実確認、bytes整数とraw sha256。null/失敗/未観測を空配列にしない。成功・形式を独立確認済みの空列挙のみ許す。この3役は既存 #609 read-only command成功確認を構造化しただけで新条件でない。
- bound-readbacks: 上の3役 → 各actual private readback absolute local file path、余計なroleのファイルは読まない。既存の実host収集は別許可後 netsh/実local TCP read-only、今回は一切起動しない。言語化された生出力を字面から推定して正しい範囲としない。独立レビュー済み正規化値と実raw bytesを結合するだけ。#619 static summary/candidate、#609 candidate-only/HOLDを独立実host readbackに代用すると #622拒否をそのまま再利用する。

結果 REHEARSAL_CANDIDATE_ONLY_NOT_RESERVED (exit0) は plannedLocalArgument の名前・整数値と候補除外理由だけ。実workflow dispatch inputsではない。actualHostObservationIndependentlyProved/actualBindPerformed/actualPortReservation/actualPostgresStarted/actualWorkflowApplied/dispatchAllowed/actualDispatchPerformed はすべて false。HOLD時はexit2、候補なし、既route待ち/port競合等へ差し戻し。**この結果から直接PG開始しない。** 将来実装では実host/route/真正票、phase、actual独立所有証明を確認して同じ数値を既存 -PgPort 等へ渡す（new workflow inputではない）。実候補が拒否されたら明示別候補の実routeレビューまでHOLD。正式/署名/公開/マージ/dispatchなし。

## 実offline結果

Python3.12.16、固定3 input Git blob/bytes/SHA exact・改変3/3拒否。#592 build-only37/37 port不要、現実旧metadataのruntime/bridge45/45 HOLD、中央5のみ15432をメモリ上で同期した合成fixture45/45 candidate-only。既#609数値13/13・負例10/10、追加46/46負例、exact strict同期3/3、fallback廃止contract3/3、候補決定5/5、動的境界4/4、明示secondary1/1、観測済空列挙2/2、CLI入口5/5（誤role file未読）。既#619の文字pattern反例8再現→static summary代用8/8拒否、standalone static candidate/HOLD代用5/5拒否。本体 #619 を修改せず、patternの有無を新入口で合格に扱わない。

テスト再実行（strict read-only、fixture FSのみmemory）:

    python3 -B docs/pgport-single-slot-entry-rehearsal-v1/test-offline.py \
      --reviewed-inputs <absolute-reviewed-dir> --public-baseline-metadata <exact-base-postgresql.json> \
      --pgport-scanner-619 <exact-619-validator.py> --policy-fixture-609 <exact-609-test-offline.py>

実public metadata blob exact、実private retained worktree中央5/5旧55432と2引数anchorをactual read-only確認。実元ファイル変更0。host観測0/9、実bind/PG start0、実workflow適用0、実単一枠dispatch0、診断296/296、修正0、正式0/296。必要供給は実private standard route・実host実観測/真正承認・実port所有証明、中央metadata/strict3・fallback3同期後の実review（正式公開後）であり、新規検証gateではない。
