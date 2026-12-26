# 優先12枠で必要な証拠と入力モードの訂正

凍結版 095ebfc6f48b97d6163b190e1e4e95f8feb2608f で、12枠の証拠の受け渡しを設計した。実物がそろった枠は 0/12。正式採用は 0/296 のまま。実行や承認は行っていない。

## 不足しているファイル

各行の記号はすべて不足。各組は receipts/ 以下の記述書、生成時の入力原本、承認原本の順。拡張子はすべて .json。design.json の missingByProvider に枠別の完全な名前と対象を記載した。

- C は provider、producer-frame、producer-approval
- R は record-output、record-frame、record-approval
- T は cron、cron-frame、cron-approval
- P は partman、partman-frame、partman-approval

|計画番号|対象|PostgreSQL|不足|
|---|---|---|---|
|20|pgfr_record|16.16|C|
|21|pgfr_record|15.20|C|
|22|pgfr_record|17.12|C|
|23|pgfr_record|18.7|C|
|38|pgfr_analyze|16.16|C、R|
|39|pgfr_analyze|15.20|C、R|
|40|pgfr_analyze|17.12|C、R|
|41|pgfr_analyze|18.7|C、R|
|42|timeseries|16.16|T、P|
|43|timeseries|15.20|T、P|
|44|timeseries|17.12|T、P|
|45|timeseries|18.7|T、P|

## 同じ PostgreSQL メジャー内での手順

pgextwin/private-prep の .github/workflows/single-slot-final.yml を想定。生成側の入力は build_compare。pg_cron と pg_partman は diagnostic、pgfr_record は provider-diagnostic。今回の12枠はすべて provider-diagnostic を使う。以下のスクリプトは凍結版の scripts/final-private-prep/ 以下にある。

1. pg_cron の成功した初回実行の ZIP、readback.json、生成時の原本2点と承認の独立したハッシュを照合する。bridge-first-inputs.py の provider_reference で record 宛ての C を作る。prepare-seq1-dispatch.py が verify_provider_descriptor_inputs で検査する。record は C を provider_inputs に入れ、記述書の正規 JSON と末尾改行を合わせた SHA-256 を actual_provider_descriptor_sha256 に設定する。承認には同じ値を provider_input_sha256 として含める。
2. record の build_compare が完了してから、同ファイル bridge-first-inputs.py の record_output_reference で R を作る。元の C、ソース取得記録、NOTICE、SDK 選択分、導入前後のファイル一覧を結び付ける。analyze-runtime.py の receipt_check は C の宛先を record のまま保持し、上記検査と verify_record_descriptor_inputs を行う。PAIRS の順は cron、record。analyze 自身の取得承認と SDK 選択分の記録が別途必要。
3. timeseries は record を待たずに cron と partman をそろえる。timeseries-inputs.py の provider_reference で timeseries 宛てに T、P を作る。C は流用できない。fixed_provider の PAIRS と導入数（10、104）、partman の生成結果を照合する。timeseries-runtime.py の receipt_check はこの順で verify_provider_descriptor を呼ぶ。各 grant と approved で取得範囲を照合する。Policy A の結果は上流回帰試験3件中1件に限る。

analyze と timeseries は実行番号と成果物 ID の組が固定されている。まず原本を探す。新規実行の別 ID では代替できない。原本の HEAD や生成条件が異なる場合も書き換えず保留する。

## 原本の照合

design.json の descriptorFields は凍結版の各生成関数が返す全項目。producerFixtureFields は試験で使った入力と承認の項目。生成元ごとに producerPins、受取側に frozenRecipeAndSourcePins を記録した。

- metadata/final-private-prep/slot-plan.json の枠と範囲を使う。effective-recipes.json の recipe_path を build/ 以下で読み、原文の SHA-256 を manifest_sha256 と照合する。これを含む #1083 の KEYS を正規化して計算した値を effective_recipe_sha256 と照合する。マニフェストはこの経路で入力に結び付く。
- pgextwin.final-candidate-private-frame/v1 の candidate_source_head、workflow.head、承認の workflow_head、記述書の生成元 HEAD を凍結値に合わせる。ワークフローの ref、Git blob、原文ハッシュ、ソースのコミット、SDK のサイズとハッシュ、隔離と直前確認の記録も照合する。
- pgextwin.final-candidate-private-approval/v1 は同じ枠、範囲、モード、リポジトリ ID、初回実行、記録時刻、取得許可、非公開限定、正式操作禁止を明記した個別承認。入力原本の SHA-256 を candidate_input_manifest_sha256 と producer_frame_sha256 に、承認原本の SHA-256 を true_producer_approval_rehash に結ぶ。single-slot-final.py の recipe_row と validate_single_slot_frame を使う。受取側の取得許可は対象ごとのリポジトリ、実行番号、成果物 ID、HEAD、外側 ZIP のサイズとハッシュ、記述書のハッシュに限定する。
- 実物の受入時は各生成関数で外側 ZIP、内側 ZIP、readback、導入一覧、後片付けを再照合する。実行側の validate には新しい事前確認、SDK、隔離、ソース、NOTICE、個別承認も必要。生成成功だけでは実行試験の合格にならない。

## 訂正と再現

#1086 は手順表で訂正済み。corrected.jsonl は #1079 の38〜45番を slot で置換する8行。追加しない。内部の BRIDGE_WITNESS を維持し、dispatchTarget.mode を runtime_witness に訂正した。操作者の入力値は null、approved と fabricated は false。requiredLocalInputs は必要資料の説明。

#1083 の監査ディレクトリと sources.json に記された原文4件（ファイル名は PR 番号のみ）、#1081 の priority.jsonl を用意して実行する。

    python3 -B prototype.py FROZEN AUDIT_DIR PACKS_DIR PRIORITY_JSONL

監査原本の一致を確認後、置換前288枠、置換後296枠のモード一致を確認した。生成側の入力と記述書の試験は12/12枠、延べ20組。原本の入力と承認をそれぞれ1バイト変えた40件を拒否した。承認済み分岐を通す試験値は fixture=true としてメモリ内だけで破棄する。実物の取得、ZIP の照合、受取側の実行試験は対象外。

## 採用前に決めること

- pg_cron の生成と原本保管の責任者を決める。
- 生成処理を実行するか、どの取得を許可するかを個別に決める。オーナー最終確認とは別に扱う。
- timeseries の4枠に Policy A の限定された試験範囲を採用するか決める。
