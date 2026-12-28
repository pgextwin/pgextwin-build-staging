\encoding UTF8
CREATE EXTENSION pg_tokenizer;
SELECT 'extversion=' || extversion FROM pg_extension WHERE extname = 'pg_tokenizer';

-- 1. Text analyzer: Unicode segmentation + lowercase + NFKD + skip_non_alphanumeric + NLTK stopwords + Snowball Porter2 stemmer
SELECT tokenizer_catalog.create_text_analyzer('smoke_en_analyzer', $$
pre_tokenizer = "unicode_segmentation"
[[character_filters]]
to_lowercase = {}
[[character_filters]]
unicode_normalization = "nfkd"
[[token_filters]]
skip_non_alphanumeric = {}
[[token_filters]]
stopwords = "nltk_english"
[[token_filters]]
stemmer = "english_porter2"
$$);

SELECT 'analyzer_en=' || tokenizer_catalog.apply_text_analyzer(
    'PostgreSQL is a powerful, open-source object-relational database system. It has over 15 years of active development.',
    'smoke_en_analyzer'
)::text;

-- 2. Builtin pretrained tokenizers (Apache-2.0 bert_base_uncased, MIT llmlingua2; no Lindera dictionary needed)
SELECT tokenizer_catalog.create_tokenizer('smoke_bert', $$
model = "bert_base_uncased"
$$);
SELECT 'bert_tokens=' || tokenizer_catalog.tokenize(
    'PostgreSQL is a powerful, open-source object-relational database system. It has over 15 years of active development.',
    'smoke_bert'
)::text;

SELECT tokenizer_catalog.create_tokenizer('smoke_llmlingua2', $$
model = "llmlingua2"
$$);
SELECT 'llmlingua2_tokens=' || tokenizer_catalog.tokenize(
    'PostgreSQL is a powerful, open-source object-relational database system. It has over 15 years of active development.',
    'smoke_llmlingua2'
)::text;

-- 3. Jieba Chinese segmentation (embedded MIT dictionary from jieba-rs)
SELECT tokenizer_catalog.create_text_analyzer('smoke_jieba_full', $$
[pre_tokenizer.jieba]
mode = "full"
enable_hmm = false
$$);
SELECT 'jieba_full=' || tokenizer_catalog.apply_text_analyzer('我们中出了一个叛徒', 'smoke_jieba_full')::text;

-- 4. N-gram token filter
SELECT tokenizer_catalog.create_text_analyzer('smoke_ngram', $$
pre_tokenizer = "unicode_segmentation"
[[token_filters]]
[token_filters.ngram]
max_gram = 3
min_gram = 2
preserve_original = true
$$);
SELECT 'ngram_tokens=' || tokenizer_catalog.apply_text_analyzer('Quick fox', 'smoke_ngram')::text;

-- 5. Custom stopwords and synonym filters
SELECT tokenizer_catalog.create_stopwords('smoke_stop', $$
it
is
an
$$);
SELECT tokenizer_catalog.create_text_analyzer('smoke_stop_analyzer', $$
pre_tokenizer = "unicode_segmentation"
[[character_filters]]
to_lowercase = {}
[[token_filters]]
skip_non_alphanumeric = {}
[[token_filters]]
stopwords = "smoke_stop"
$$);
SELECT 'custom_stopwords=' || tokenizer_catalog.apply_text_analyzer('It is an apple.', 'smoke_stop_analyzer')::text;

SELECT tokenizer_catalog.create_synonym('smoke_syn', $$
pgsql postgres postgresql
index indices
$$);
SELECT tokenizer_catalog.create_text_analyzer('smoke_syn_analyzer', $$
pre_tokenizer = "unicode_segmentation"
[[token_filters]]
skip_non_alphanumeric = {}
[[token_filters]]
synonym = "smoke_syn"
$$);
SELECT 'custom_synonym=' || tokenizer_catalog.apply_text_analyzer('postgresql indices', 'smoke_syn_analyzer')::text;

-- 6. Custom corpus model (no pretrained model, no Lindera dictionary)
CREATE TABLE smoke_docs (
    id SERIAL PRIMARY KEY,
    passage TEXT
);
INSERT INTO smoke_docs (passage) VALUES
    ('PostgreSQL is a powerful, open-source object-relational database system.'),
    ('Full-text search indexes documents to allow fast text queries.');

SELECT tokenizer_catalog.create_custom_model('smoke_custom_model', $$
table = 'smoke_docs'
column = 'passage'
text_analyzer = 'smoke_en_analyzer'
$$);
SELECT tokenizer_catalog.create_tokenizer('smoke_custom_tok', $$
text_analyzer = 'smoke_en_analyzer'
model = 'smoke_custom_model'
$$);
SELECT 'custom_model_roundtrip=' || (
    array_length(tokenizer_catalog.tokenize('PostgreSQL database search', 'smoke_custom_tok'), 1) = 3
)::text;
