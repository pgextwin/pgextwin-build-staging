# pg_tokenizer candidate (PG18, Windows x64)

Candidate-only staging build of `pg_tokenizer` 0.1.1
(`supervc-stack/pg_tokenizer.rs`, formerly `tensorchord/pg_tokenizer.rs`,
tag `0.1.1`, commit `2a3afc523353eff623b56aa8f911637476eabaf9`, tree
`239a33dba4b77d432d29a61d8c8ad6dc78989fb4`) for PostgreSQL 18 on Windows x64.
This is not a formal pgextwin inclusion, not an official upstream release, and
not published anywhere; the CI artifact is the only output.

- **License & embedded data**:
  - Upstream project license: Apache-2.0 (`licenses/LICENSE`, byte-identical to
    upstream `LICENSE`, blob `f49a4e16e68b128803cc2dcea614603632b04eac`,
    verified in CI).
  - **Lindera dictionaries**: Built **without** `lindera-ipadic` or any other
    `lindera-*` Cargo features (matching upstream `tools/package.sh` /
    `release.yml`). `lindera-ipadic` fetches `mecab-ipadic-2.7.0-20070801` at
    build time over S3 (MD5-only check) under the non-standard NAIST + ICOT Free
    Software license. Accordingly, Lindera builtin models (`kind = "ipadic"`,
    etc.) are **not** embedded in this build; custom external Lindera
    dictionaries configured by path remain available.
  - **Jieba dictionary**: `jieba-rs` 0.7.2 (MIT) enables `default-dict` by
    default and embeds `src/data/dict.txt` (5.07 MB, compressed via
    `include-flate`, MIT).
  - **Blocking licensing finding on unconditionally embedded pretrained models**
    (`assets/model/` in `src/model/builtin.rs`): Unmodified upstream embeds
    four model files directly into the DLL: `bert_base_uncased.json`
    (Apache-2.0), `llmlingua2.json` (MIT), `wiki_tocken.json` (trained on
    WikiText-103; CC BY-SA 3.0 provenance needs confirmation), and
    `gemma2b.json` (11 MB, from `google/gemma-2b`, gated under the non-OSI
    **Gemma Terms of Use** with Prohibited Use Policy and mandatory downstream
    terms flow-down). Because this candidate is staging-only with no
    redistribution, upstream source is kept unmodified; resolving `gemma2b.json`
    (and confirming `wiki_tocken.json` provenance) is a **hard prerequisite**
    before any formal inclusion or public distribution. See
    `licenses/THIRD-PARTY-NOTICES.md` for full component and data accounting.
- **Build/smoke/package**: `build-candidate.ps1`, driven by
  `.github/workflows/pg_tokenizer-candidate.yml` (`windows-2022`, Chocolatey
  `postgresql18` 18.7.1, Rust + `cargo-pgrx` 0.16.1 + MSVC x64 + LLVM
  `libclang`). Requires `shared_preload_libraries = 'pg_tokenizer'`.
- **Windows compatibility patch (applied in CI to a build copy; pinned upstream
  checkout remains unmodified)**:
  `patches/win32-exec-backend-pg-init.patch` — changes `_PG_init()` in
  `src/lib.rs` from checking `IsUnderPostmaster` to checking
  `!process_shared_preload_libraries_in_progress`. On Windows (`EXEC_BACKEND`),
  PostgreSQL spawns each child process via `SubPostmasterMain()` with
  `IsUnderPostmaster = true` before calling `process_shared_preload_libraries()`,
  which caused unmodified upstream to abort cluster startup with
  `FATAL: pg_tokenizer must be loaded via shared_preload_libraries.` (observed
  in staging CI run `52312947230`). Note also that because Windows uses
  `EXEC_BACKEND` without Unix copy-on-write `fork()`, preloaded models
  (`llmlingua2` by default) and `Jieba` are loaded per PostgreSQL backend
  process.
- **Smoke test**: `tests/smoke.sql` against a disposable PG18 cluster covering
  `CREATE EXTENSION pg_tokenizer`, text analyzers (Unicode segmentation,
  lowercase, NFKD, NLTK stopwords, Snowball Porter2 stemmer, ngram, custom
  stopwords & synonyms), Jieba Chinese segmentation, builtin `bert_base_uncased`
  and `llmlingua2` models, and a custom corpus model without any Lindera
  dictionary.
- **Remaining conditions before any formal inclusion**: resolving `gemma2b.json`
  (Gemma Terms of Use) and `wiki_tocken.json` provenance, transitive Rust crate
  notice completeness (`Cargo.lock` is not pinned upstream), PG15-17/PG19
  frames, catalog/registry integration, signing, and publication decisions.
