# 通常180枠を正式審査に回すための設計案

設計は180/180枠。凍結ファイルのまま選択条件だけを置き換えた静的フレームは179/180枠。正式経路は0/180枠のまま。実行も承認の発行もしていない。

## どの枠をどう扱うか

#1077 の40拡張を、過去の選択条件の組み合わせで41組に分けた。#923 のみ72枠、#925 のみ34枠、両方74枠。design.json の各組は common の経路、承認、事前確認、却下理由を引き継ぐ。slots の値はソースの取得方式。重複枠でも指定した pr と head の helper を一つだけ使う。二つの過去版を合成した実行系はない。

#1076 の各行を枠名で引き、対象180枠に限って過去の route と slot_row に凍結計画、ホスト仕様、レシピを渡す。独立した BUILD_COMPARE として同一実行内で取得・比較する案。全行の build_compare は .github/workflows/single-slot-final.yml 21行の選択肢にあり、36–45行では通常側に進む。もう一つの runtime_witness は使わない。生成元は同じリポジトリの build-extension.yml → central-extension-attested.yml 42–51行 → single-slot-final.py。非公開の readback.json と unsigned-inner.zip を作る想定。正式採用の証拠はまだない。

## 凍結版で止まる場所と将来の変更範囲

以下のパスは scripts/final-private-prep/ からの相対位置。

- prepare-seq1-dispatch.py 20–30行の row_plan は21行で seq1-same-run-intake.py 68–72行の route を呼ぶ。専用分岐に入らず FIXED_SLOTS にもなく FIXED_FIRST_TEN_SLOT で止まる。通常枠は actions 検索の前に各 helper の slot_row へ渡す必要がある。
- slot_wave.py 66–73行の eligible は otherSlots による allowed 判定を通る。71行の slot in intake.SAME_RUN_SLOTS and slot not in intake.RECORD_SLOTS の前半が偽。上記 intake の同一実行用リストに対象を登録すれば、この条件自体は変更不要。
- single-slot-final.py 413–418行も対象分岐がなく EXACT_ONE_REVIEWED_PRIORITY_SLOT で止まる。将来の候補で同じ枠と helper を選び、548行以降の結果処理に各組の既存比較処理をつなぐ。intake の route、fields_for、approved、ソース取得と prepare のフレーム作成にも過去の対応分岐を移す。モード追加や検証条件の緩和・追加は不要。

所有者と Policy が決めるのは、この範囲と生成元を次の候補に採用するか、各枠の実行・試行・コミットに結び付いた比較結果と未署名出力を正式審査でどう扱うか。所有者の最終確認1/1と個別の実行承認は別。採用時は新しい HEAD で計画、レシピ、入力の対応を再計算し、実際の承認と実行証拠を取得する必要がある。

## 実行時に別途必要なもの

prepare-seq1-dispatch.py 79–164行の make_frame と165行以降の pack を参照。枠ごとに expected_commit、slot、mode、allow_pinned_get、sdk_preflight、private_input_envelope が必要。承認は実際のフレームのハッシュ、HEAD、枠、scope、モード、試行、時刻、SDK、ソースの取得方式と固定先に結び付ける。非公開診断限定、正式操作なし、指定外の取得・公開なし。SDK とソースの取得許可に各組の extraApproval を加える。envelope 欄のファイルは元のバイト列を base64 にして格納する。SDK 事前確認値は既存の validate_single_slot_frame から得る。

非公開リポジトリの実 ID、Windows x64、ガード確認、対象ブランチと HEAD、過去の実行数、同じ HEAD・ワークフロー・枠の既実行ゼロ、稼働・待機・秘密・変数・環境ゼロ、main 未統合、初回試行、観測時刻との差が −60〜900 秒であることを実測する。SDK と隔離の受領記録、ソース記述、NOTICE 一覧も必要。pg_hint_plan の PG15/16 は #920 の PG コア固定値・許可・受領記録を追加する。

唯一の失敗は pllua|16 の EXACT_PLLUA_RECIPE_BYTES。#1080 に従い #923 の splice を一時コピーに適用すると通る。変更後の adapter.ps1 は凍結レシピに結び付かないため、再現結果だけを unboundReplayOnly に残した。将来はアダプター変更の審査、再計算、Lua 固定値と取得許可、実測記録が必要。

## オフラインでの再現

信頼できるローカルの凍結候補を F、各組の head から scripts/final-private-prep/ を同じ階層で展開した親を H とする（例は H/923/scripts/final-private-prep/）。I は #1076 の b38b4e871638f4263c343ac38c48ba6ab6bf066d にある docs/ordinary180-frozen-095ebfc6-direct-input-v1/ordinary180-frozen-095ebfc6-slots.jsonl。このディレクトリから実行する。

    python3 -B test_offline.py "$F" "$H" "$I"
    python3 -B prototype.py "$F" "$H" "$I" > /tmp/ordinary180.jsonl

make_frame の静的部分を写し、凍結版の current_head、fixed_plan、ホスト仕様、recipe_row とハッシュ関数を直接使う。実測が必要な部分と pack は実行しない。各行の operator は全項目 null、fabricated は false。出力はローカル照合専用で、実行用フレームとしては使えない。
