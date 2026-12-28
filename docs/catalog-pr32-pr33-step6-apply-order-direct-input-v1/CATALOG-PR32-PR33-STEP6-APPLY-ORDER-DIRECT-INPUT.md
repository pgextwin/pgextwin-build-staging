# `catalog PR #32 / #33` と第6手パッチ `#1853` 競合・適用順序 直接入力（0/1 → 1/1, Draft Only）

- **対象**: `pgextwin/catalog` PR `#32`・PR `#33` および `pgextwin/pgextwin-build-staging` PR `#1853` の競合範囲・推奨適用順序・競合解消手順・適用後確認項目
- **進捗**: `0/1 → 1/1`（実マージ・実適用・公開・正式収録・署名・上流送信は未実施）
- **安全ガード**: `draftOnly: true` / `published: false` / `merged: false` / `formallyIncluded: false` / `signed: false` / `sendUpstream: false` / `containsPrivateMaster: false`
- **検証済みベース**: `pgextwin/catalog` `main@75b7d405f459c2a9afac62feb8b08974f950b27c`

## 1. 3 PR の役割と変更範囲（公開情報のみ）

| PR | リポジトリ / ブランチ / HEAD | 変更規模 | 変更対象と役割 |
| --- | --- | --- | --- |
| `catalog#32` | `pgextwin/catalog` / `feat/catalog-summaries-categories-119-v1` / `cbfd729ddde26f28519a395092b076c4dea29903` | 8 files (`+1,603 / -405`) | 119件の正規化カタログ紹介文・20カテゴリ・UI文言・`site/assets/filter.js`・`site/{en,ja}/index.html`・`tools/site/build_site.py`・`tools/site/test_catalog_summaries_v2.py` |
| `catalog#33` | `pgextwin/catalog` / `feat/in-progress-list-page-candidate-v1` / `5343284d8fe2379ce7a172a24da6fd3e92e2069f` | 10 files (`+679 / -120`) | 第6手：非収録30件の4分類（`10/7/5/8`）・`site/data/not-included.json`・`site/{en,ja}/not-included.html`・対応中10件候補ページ（`docs/website/in-progress-candidate/{en,ja}/in-progress.html`）・`tools/site/build_site.py`・`render_in_progress_candidate.py`・テスト2本 |
| `staging#1853` | `pgextwin/pgextwin-build-staging` / `rehearsal/step6-catalog-apply-patch-direct-input-v1` / `70baddd62a743b2fa87ab5fdc8f738eeae898a07` | 4 files (`+1,719 / -0`) | `catalog#33` の unified diff 実体（`catalog-pr33-step6.patch`、SHA-256 `593b77a2ee2baf2d79144206224bc64ac955638c74816de4ca031844cade5bd1`）と適用手順・リンク確認手順を同梱した staging 側直接入力パック |

> **二重適用禁止（重要）**: `staging#1853` に同梱された `catalog-pr33-step6.patch` は `catalog#33` の unified diff とバイト単位で同一です。したがって **`catalog#33` のマージ** と **`staging#1853` パッチの手動 `git apply`** は排他的な同一変更の適用手段であり、**両方同時には適用しないでください**（二重適用すると全10ファイルでパッチ適用エラーになります）。

## 2. 競合し得るファイル・箇所の実測結果

`pgextwin/catalog` `main@75b7d405f459c2a9afac62feb8b08974f950b27c` 上で `#32` と `#33`（＝`#1853`）の両順適用ドライランを実施した結果は以下のとおりです。

- **ファイル重複**: **1 ファイルのみ** — `tools/site/build_site.py`
  - `#32` 側の変更箇所: カタログ本体（119件紹介文・20カテゴリ・UI文言・`index.html` 生成）
  - `#33` / `#1853` 側の変更箇所: 非収録ページ 4 分類グループ化描画（`not-included.html` 生成）
- **両順ドライラン結果**:
  - **順序 A（`#32` → `#33` / `#1853`）**: `git apply --check #32` **PASS** → `git apply --check #33` **PASS（競合 0 件）** → `python3 tools/site/build_site.py --check` **PASS（`files=53`）** → `tools/site` 単体テスト **12/12 PASS（`0.053s`）**
  - **順序 B（`#33` / `#1853` → `#32`）**: `git apply --check #33` **PASS** → `git apply --check #32` **PASS（競合 0 件）**
- **将来的に競合し得る注意箇所**:
  1. `tools/site/build_site.py`: 現時点では変更ハンクが分離しており競合 0 だが、後続で対応中一覧を本番URL（`site/{en,ja}/in-progress.html`）へ昇格し共通ヘッダ／フッタのナビゲーション導線を追加する際は、`#32`・`#33` 双方の変更と隣接する可能性がある。
  2. `site/en/index.html`・`site/ja/index.html`（`#32`）と `site/en/not-included.html`・`site/ja/not-included.html`（`#33` / `#1853`）: 現時点では変更対象 HTML が完全に分離しているため競合 0 だが、共通ナビゲーション変更時は手編集せず生成スクリプトで再出力する必要がある。

## 3. 推奨適用順序（オーナー承認後の実適用手順）

**推奨順序**: **`1. catalog PR #32`** → **`2. catalog PR #33`（または代替として `staging PR #1853` のパッチ適用）**

### 推奨理由
1. `#32` は変更規模が大きく（8ファイル `+1,603 / -405`）、Website のベースライン（119紹介文・20カテゴリ・UI文言・`index.html`）を確定させる基盤PRであるため、先に反映する方が後段の差分見通しが良い。
2. `#33`（または `#1853` パッチ）は非収録 4 分類と対応中候補ページを上乗せする構造であり、`#32` 適用後のツリーへ競合 0 でそのまま乗ることが実測確認済み。
3. 推奨順適用後に `tools/site` 全テスト 12/12 PASS・`build_site.py --check`（53ファイル）PASS を 1 回の検証で完結できる。

### 適用コマンド例（`#32` マージ後に `#1853` パッチ経路を使う場合）

```bash
# 前提: pgextwin/catalog の最新 main（#32 マージ済み）にいること
sha256sum catalog-pr33-step6.patch
# 期待値: 593b77a2ee2baf2d79144206224bc64ac955638c74816de4ca031844cade5bd1

git apply --check catalog-pr33-step6.patch
git apply catalog-pr33-step6.patch

python3 tools/site/build_site.py --check
python3 tools/site/render_in_progress_candidate.py --check
python3 -m unittest discover -s tools/site -p 'test_*.py' -v
```

> `catalog PR #33` を GitHub 上で直接マージする経路を採る場合は、`#1853` のパッチ適用コマンドは実行しないこと（二重適用防止）。

## 4. 競合が発生した場合の解消手順

`main` の進行等により `tools/site/build_site.py` または生成 HTML に競合が発生した場合は、以下の手順で解消する。

1. **`tools/site/build_site.py` の競合解消**:
   - `#32` 側の「119紹介文・20カテゴリ・UI文言・`index.html` 描画」変更と、`#33` 側の「非収録 30 件 4 分類グループ化描画」変更の**双方を保持**する（片方を捨てない）。
2. **生成 HTML の手マージ禁止（決定論的再生成）**:
   - `site/en/index.html`・`site/ja/index.html`・`site/en/not-included.html`・`site/ja/not-included.html` に競合が出た場合は手動マージせず、JSON データと `tools/site/build_site.py` を確定させたうえで以下を実行して再生成する。
   ```bash
   python3 tools/site/build_site.py
   python3 tools/site/render_in_progress_candidate.py
   ```
3. **差分・テスト再検証**:
   - `python3 tools/site/build_site.py --check`
   - `python3 tools/site/render_in_progress_candidate.py --check`
   - `python3 -m unittest discover -s tools/site -p 'test_*.py' -v`（12/12 PASS を確認）

## 5. 適用後の必須確認項目

- [ ] `catalog PR #32` と `catalog PR #33`（または `#1853` パッチ）が二重適用されず、1 回ずつ反映されていること
- [ ] `python3 tools/site/build_site.py --check` が `PASS`（全生成物とソースの一致）すること
- [ ] `python3 tools/site/render_in_progress_candidate.py --check` が `PASS` すること
- [ ] `python3 -m unittest discover -s tools/site -p 'test_*.py' -v` が全件 `PASS`（基準: 12/12 PASS）すること
- [ ] `site/en/not-included.html`・`site/ja/not-included.html` が 4 分類（`10/7/5/8`、計 30 件）で描画され、文面が `staging PR #1850` と整合していること
- [ ] 内部相対リンクおよび外部公式リンク（29固有URL / 30件）のリンク切れ確認（`staging PR #1853` 第6節コマンド）を通過すること
- [ ] オーナー承認前に実マージ・実公開・正式収録・署名・上流送信を行わないこと

## 6. 未確認事項

1. **実マージ時点の `pgextwin/catalog` `main` 最新化差分**: 本ドライランは `main@75b7d405f459c2a9afac62feb8b08974f950b27c` 時点で検証済みであり、実マージまでに他PRが先に入った場合は再度 `git apply --check` / `build_site.py --check` の実行が必要。
2. **`catalog PR #33` 直接マージか `staging PR #1853` パッチ適用かの最終経路選択**: オーナーがどちらの適用経路を採るかは実反映時に確定要（排他選択）。
3. **対応中一覧の本番URL昇格タイミング**: `docs/website/in-progress-candidate/{en,ja}/in-progress.html` を `site/{en,ja}/in-progress.html` へ昇格し共通ナビゲーションへ組み込む作業は本順序（`#32 → #33`）の後続ステップであり未実施。
4. **`pgagent` の分類再確認および外部公式リンクの公開直前 HTTP 到達確認**: `staging PR #1853` と同じく、実公開直前にオーナー確認および HTTP ステータス確認が必要。
5. **実マージ・実公開・正式収録・署名・上流送信**: いずれも未実施（オーナー承認待ち）。
