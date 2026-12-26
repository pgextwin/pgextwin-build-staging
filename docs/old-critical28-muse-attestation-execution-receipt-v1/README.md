# 旧主要28資産：Museの真正署名検証実測受領

#1109 HEAD `68904ec902a416606c31ca654312b121ad2f7fc5` で用意した11個の保存済みSigstore bundle入力、および別手番のCLI確認について、Museの実行結果を受領した。本PRは新しい実測の受領記録のみで、#1109の検証入力や復旧manifestを再生成しない。

|分子|変更|
|---|---:|
|Muse実測、指定条件の `gh attestation verify` 成功回数|0/12 → 12/12（保存済み11＋CLI別1）|
|直接署名subjectの異なる旧資産|0/7 → 7/7|
|旧主要28資産を分母とする直接subjectの真正検証受領数|**0/28 → 7/28**|
|dot側独立再実行・元verification JSONの独立読戻し|0（今回なし）|
|実原本再hash・復旧manifest入力|28/28（既存維持）|
|真ブロッカー技術閉鎖|5/6（維持）|
|最終復旧実行・正式結合|0、0/296（維持）|

### 実測された検証条件

- Museの `gh 2.108.0` で `gh attestation trusted-root` から取得した `trusted_root.jsonl` 39,439 bytes、SHA-256 `b751601b8a079b8cbacff365715fa4f4dd769f90aed105cf517debc3903fcd91`。保存済み11入力では `--custom-trusted-root` を指定し #1109 の個別固定argvどおり、公式asset IDの原本SHAを照合して11/11 exit 0・JSON結果ありと報告された。
- 旧feed SLSA 1、pg_statviz PG15–19各ZIPのSLSAおよびSPDX 10（両predicateが成功した**5 ZIPを一度ずつ**数える）。
- CLI `pgextwin.exe` asset 904085314（10,241,536 B、SHA `540e53863567bddcd24cf5a64ce5f385b53bfa6f94c3d2ff21406e56d27caa56`）は、ローカルbundle指定なしでGitHub API取得のattestationを、`pgextwin/catalog/.github/workflows/cli-candidate.yml`・source ref `refs/heads/main`・source digest `5d909a6b0d92fc67667cc33db0d59a67b9266200` 等の条件で検証しexit 0と報告された。この別コマンドの全引数、raw JSONの有無、bundleの独立ハッシュ、root指定有無は個別に提示されていないため推定で補わない。
- #1109の実物から確認済みのsubject/predicate対応にこの実測exitを結んだ。元JSON、root原bytes、CLI bundle、実JSON SHAの新規供給はなく、dotが独立にtrust rootや証明書chain・ログ、実JSON claimsを再検証したという扱いにしない。今回の受領分はMuseによる真正なgh実行成功の報告。既存の厳格原物再審査や正式採用と分離する。

### 28分母の正しい区分

直接署名対象は7個（ZIP5、feed1、CLI EXE1）。残21個は、検証に使った証拠のbundle11、署名されたSPDX predicateと照合した別置きSPDX5、checksumで照合される補助・manifest5。署名検証12回を12資産と加算せず、bundleやSPDX別ファイルを独立した署名subjectとして二重計上しない。補助21個が「署名失敗」だという意味でもない。#1106の28/28実原本照合とは独立。

### 真ブロッカーへの寄与

HOLD-OWN-01の前提である旧28主要資産の署名確認に新規実測が届いた。全1,080件のうち必要最小集合の原本保全、独立した復旧実行証跡、旧設定/権限/route、操作別・最終採否の実決裁（A/B/C、対象範囲、timeseries Policy A、SPDX採否、HOLD-OWN-01明示終了）は別のまま。00:46の正式結合開始限定承認1/1を再取得せず、広いHOLD-OWN-01を閉じたことにはしない。**5/6維持、厳格原物レビュー3/6、正式0/296・NOTICE正式0/83。**

凍結候補 `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` は不変。演算結果のreceiptのみ、原本、私的保全場所、秘密情報、元verification JSONは含めない。マージ、署名、公開、dispatch、正式収録、リポジトリ操作、上流実送信を行わない。
