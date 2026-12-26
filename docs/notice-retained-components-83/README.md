# NOTICE component 用の派生 ZIP をオフラインで生成する

Muse · Staging draft only · Do not merge

[枠別の分類と入出力 SHA-256](components.csv) は #873 の診断 ZIP と #815 の差分を対応付けたもの。#873 の原本と同一 Run の readback は変更しない。派生 ZIP は component 照合専用で、元の Run の出力として扱えない。

| 排他的分類 | 枠 | CRLF 差分ファイル | README 本文差分ファイル |
|---|---:|---:|---:|
| 改行のみ | 38 | 43 | 0 |
| README 本文のみ | 10 | 0 | 10 |
| 両方 | 30 | 30 | 30 |
| その他 | 0 | 0 | 0 |
| 差分あり合計 | 78 | 73 | 40 |

set_user の PG15–19 は各枠で upstream README と changelog の2件が該当。残る pldebugger の PG15–19 は入力 ZIP をそのまま使う。

## 置換するバイト

入力 ZIP のハッシュと #815 の各メンバーの両側のハッシュを照合する。保持側の CRLF を一時的に LF に置き換えて一致するものだけを改行差と分類する。出力には保持バイトをそのまま使う。ライセンス、NOTICE、delta、PACKAGE-INFO、バイナリなど、対象外メンバーの内容は変えない。

8拡張の `PGEXTWIN-README.md` は本文が異なる。指定位置に保持版を置き、現行版の全文を同じ ZIP の `PGEXTWIN-README.current.md` に保存する。この追加文書は #664 の宣言済み NOTICE スライスの対象外。たとえば pglogical の現行版には Windows 版の著作権・BSD 告知の保持案内があり、削除できない。hypopg の保持版には 1.4.5 とあるが、現行版と PACKAGE-INFO のバージョンは 1.4.6。保持版は歴史的な参照資料であり、この二版併存の ZIP は配布に使用しない。

## ローカルでの再現

Python 3.12 で実測。単体テストは標準ライブラリのみで動く。

```sh
python3 -B scripts/notice-sidecar/test_prepare_components.py -v
```

全枠の再現には既に保持する次の入力を使用する。作業場所 `$D` はリポジトリ外の非公開ディレクトリとし、`components` は新規作成する。CSV と JSON は Git blob の改行を維持する。

| 入力 | 固定した出所 |
|---|---|
| `diff.csv` | #815 `6d60d56d0a1049c262ad175a58ea599df2e3166e` の `docs/notice-61-staging-zip-delta-and-22-sidecars-v1/non-delta-differences.csv` |
| `native.csv`, `native/` | #873 `a12c97b2de88926af41bb0fceec27c9ea8f46a51` の `docs/true-blockers-live-rejudgment-v3/notice-verification.csv` と対応する診断 ZIP・sidecar |
| `ref.json`, `verify.py`, `old/` | #664 `78309f856ce370e66b0a1954cd7e22b887f13122` の `docs/notice-83-final-closure-verifier-v1/slot-results-83.json`、`scripts/verify-notice-final-closure.py`、参照先の保持 ZIP |
| `spec.json`, `base/`, `selected/`, `sources/` | #601 `48dcb41d52e9e5bd862f6594ccba088ebb61fb6c` の `docs/notice-final-zip-rehearsal-v1/input-lock.json` と #664 用の 17+17 manifest、33 source |
| `notice_sidecar.py`, `lock.json`, `syft` | #829 `f103556e856044868f860c309b90e5a1e474b8e0` の `scripts/notice-sidecar/notice_sidecar.py`、同階層の `notice-83-standard-package-info-inputs.json`、固定済み Syft 1.54.1 |

ZIP 名は両ディレクトリとも `<extension>-pg<major>.zip`。入力不足時は生成を中止する。生成途中のディレクトリは再利用しない。

```sh
set -eu
umask 077
: "${D:?set D to your private workspace}"
python3 scripts/notice-sidecar/prepare_components.py \
  --differences "$D/diff.csv" --ledger "$D/native.csv" --reference "$D/ref.json" \
  --native "$D/native" --retained "$D/old" --out "$D/components"
python3 "$D/notice_sidecar.py" --manifest "$D/lock.json" generate \
  --zip-dir "$D/components" --syft "$D/syft" > "$D/generated.json"
python3 "$D/notice_sidecar.py" --manifest "$D/lock.json" validate \
  --zip-dir "$D/components" --selected-dir "$D/selected" \
  --verifier "$D/verify.py" --validate-sbom scripts/validate-sbom.py > "$D/validated.json"
for input in native components; do
  rc=0
  python3 "$D/verify.py" --mode final-closure --spec "$D/spec.json" \
    --baseline-dir "$D/base" --selected-dir "$D/selected" --source-dir "$D/sources" \
    --retained-reference-index "$D/ref.json" --retained-zip-dir "$D/old" \
    --zip-dir "$D/$input" --out-slots "$D/$input-slots.json" \
    > "$D/$input-summary.json" || rc=$?
  echo "$input exit $rc"
done
```

## 実測結果

| オフライン試験 | 合格 | 不一致・失敗 |
|---|---:|---:|
| `test_prepare_components.py` | 7/7 | 0 |
| 原本・保持版・派生版の全メンバー照合と再生成 ZIP の同一性 | 83/83 | 0 |
| #829 `generate` の SPDX ルート SHA-256 と標準 PACKAGE-INFO | 各 83/83 | 0 |
| #829 `validate` の #664 sidecar と `validate-sbom.py` | 各 83/83 | 0 |
| #664 `final-closure` の原本 component | 5/83 | 78 |
| 同じ #664 の派生 component | 83/83（+78） | 0 |
| 同じ派生版で `--retained-zip-dir` を省いた固定スライス照合 | 83/83 | 0 |

原本の `HOLD_FINAL_NOTICE_COMPONENTS_INCOMPLETE` から派生版の `NOTICE_83_COMPONENTS_MATCHED_FINAL_PRODUCER_HOLD` に変化。判定は summary の `counts.finalNoticeComponentMatchedSlots` と各枠の `closureProof.finalNoticeComponentMatched` で確認した。delta は 163/163 一致、派生版の非 delta は 234/234 一致。#664 は正式生成元・レシピ・ライセンス検証との結合を別工程とするため、いずれも終了コード 2。正式 NOTICE 閉包 0/83、正式結合 0/296 を維持する。
