# pg_tokenizer candidate limitations / 制限事項

## Limitations (English)

- **PostgreSQL versions:** This pgextwin Windows x64 candidate build of `pg_tokenizer` 0.1.1 (Apache-2.0) supports PostgreSQL 15–18. PostgreSQL 19 is not supported because upstream pins `pgrx` 0.16.1 and defines no `pg19` Cargo feature.
- **Removed builtin models (`gemma2b`, `wiki_tocken`):** Upstream `pg_tokenizer` embeds four builtin pretrained models, but this distributed DLL removes `gemma2b` (from `google/gemma-2b`, under the Gemma Terms of Use, which require downstream terms to be passed on) and `wiki_tocken` (trained on WikiText-103, with unconfirmed provenance/licence). The names `gemma2b` and `wiki_tocken` are no longer reserved builtin names; referencing `model = "gemma2b"` or `model = "wiki_tocken"` fails with `"Model not found"` unless you register a model yourself.
- **Remaining builtin models and features:** `bert_base_uncased` (Apache-2.0) and `llmlingua2` (MIT; preloaded by default) remain built in. The English text analyzer, Jieba Chinese segmentation, ngram filter, custom stopwords/synonyms, and custom corpus models remain available.
- **Custom Hugging Face models:** You can register your own Hugging Face tokenizer model using `tokenizer_catalog.create_huggingface_model(name, config)`, where `config` is the contents of `tokenizer.json` passed as text. This function performs no network downloads. You must obtain the tokenizer file yourself and are responsible for complying with that model's licence and terms (for example, if you obtain a Gemma tokenizer yourself, the Gemma Terms of Use apply to you directly).
- **Lindera dictionaries:** Builtin Lindera dictionaries (e.g., `ipadic`) are not embedded; external Lindera dictionary paths remain supported.
- **Preloading and Windows behavior:** `shared_preload_libraries = 'pg_tokenizer'` is required. On Windows, preloaded models and Jieba load per backend process.

## 制限事項（日本語）

- **対応 PostgreSQL バージョン:** 本 Windows x64 向け pgextwin 候補ビルド（`pg_tokenizer` 0.1.1、Apache-2.0）は PostgreSQL 15〜18 に対応します。上流が `pgrx` 0.16.1 に固定しており `pg19` Cargo feature を定義していないため、PostgreSQL 19 は非対応です。
- **除外された組み込みモデル（`gemma2b`・`wiki_tocken`）:** 上流の `pg_tokenizer` は 4 つの事前学習済み組み込みモデルを内蔵していますが、本配布 DLL からは `gemma2b`（`google/gemma-2b` 由来。下流への条件引き継ぎを求める Gemma Terms of Use の対象）と `wiki_tocken`（WikiText-103 で学習。来歴・ライセンス未確認）を除外しています。`gemma2b` および `wiki_tocken` は組み込み予約名ではなくなっており、独自にモデルを登録しない限り `model = "gemma2b"` または `model = "wiki_tocken"` の参照は `"Model not found"` で失敗します。
- **引き続き利用可能な組み込みモデルと機能:** 組み込みモデルとして `bert_base_uncased`（Apache-2.0）および `llmlingua2`（MIT、既定でプリロード）が残ります。英語テキストアナライザー、Jieba 中国語分かち書き、ngram フィルター、カスタムストップワード／同義語、カスタムコーパスモデルも引き続き利用できます。
- **独自 Hugging Face モデルの登録:** `tokenizer_catalog.create_huggingface_model(name, config)` により、任意の Hugging Face トークナイザーモデルを登録できます（`config` には `tokenizer.json` の内容をテキストとして渡します）。この関数はネットワークからのダウンロードを行いません。トークナイザーファイルは利用者自身で入手し、当該モデルのライセンスおよび利用規約の遵守も利用者自身の責任となります（例: Gemma トークナイザーを自身で入手した場合、Gemma Terms of Use が利用者に直接適用されます）。
- **Lindera 辞書:** Lindera の組み込み辞書（`ipadic` など）は同梱していません。外部の Lindera 辞書パスの指定は引き続きサポートされます。
- **プリロードと Windows での動作:** `shared_preload_libraries = 'pg_tokenizer'` の設定が必須です。Windows では、プリロードされるモデルと Jieba はバックエンドプロセスごとに読み込まれます。
