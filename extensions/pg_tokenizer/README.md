# pg_tokenizer candidate (PG15-18, Windows x64)

Candidate-only staging build of `pg_tokenizer` 0.1.1
(`supervc-stack/pg_tokenizer.rs`, formerly `tensorchord/pg_tokenizer.rs`,
tag `0.1.1`, commit `2a3afc523353eff623b56aa8f911637476eabaf9`, tree
`239a33dba4b77d432d29a61d8c8ad6dc78989fb4`) for PostgreSQL 15-18 on Windows x64.
PostgreSQL 19 is not supported: upstream pins `pgrx =0.16.1` and defines no
`pg19` Cargo feature (PG19 support arrived in pgrx 0.19); PG19 needs a pgrx
major upgrade as a separate task.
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
  - **Builtin pretrained models**: Upstream embeds four model files into the
    DLL via `src/model/builtin.rs`. This candidate keeps `bert_base_uncased`
    (Apache-2.0) and `llmlingua2` (MIT, preloaded by default) and **removes**
    `gemma2b` (from `google/gemma-2b`, non-OSI **Gemma Terms of Use** with
    mandatory downstream terms flow-down) and `wiki_tocken` (trained on
    WikiText-103; provenance/licence unconfirmed) via
    `patches/drop-gemma2b-wiki-tocken-models.patch`; the build also deletes
    both asset files from the build copy and byte-scans the DLL for the model
    names. Referencing either removed model fails with `Model not found`;
    users can register their own tokenizer with
    `tokenizer_catalog.create_huggingface_model(name, config)` (config =
    `tokenizer.json` contents, no network download; the user obtains the file
    and complies with its terms). See `LIMITATIONS.md` (EN/JA) and
    `licenses/THIRD-PARTY-NOTICES.md`.
- **Build/smoke/package**: `build-candidate.ps1`, driven by
  `.github/workflows/pg_tokenizer-candidate.yml` (PG15/16/17/18 matrix,
  `windows-2022`, Chocolatey `postgresql<major>` - PG18 pinned 18.7.1, others
  latest minor at run time - Rust + `cargo-pgrx` 0.16.1 + MSVC x64 + LLVM
  `libclang`). Requires `shared_preload_libraries = 'pg_tokenizer'`.
- **Patches (applied in CI to a build copy; pinned upstream checkout remains
  unmodified)**: `patches/drop-gemma2b-wiki-tocken-models.patch` (model
  removal above) and the Windows compatibility patch:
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
- **Smoke test**: `tests/smoke.sql` against a disposable cluster per PG major
  covering `CREATE EXTENSION pg_tokenizer`, text analyzers (Unicode
  segmentation, lowercase, NFKD, NLTK stopwords, Snowball Porter2 stemmer,
  ngram, custom stopwords & synonyms), Jieba Chinese segmentation, builtin
  `bert_base_uncased` and `llmlingua2` models, a custom corpus model without
  any Lindera dictionary, `Model not found` for both removed models, and a
  user-supplied `create_huggingface_model` tokenizer.json round-trip.
- **Remaining conditions before any formal inclusion**: transitive Rust crate
  notice completeness (`Cargo.lock` is not pinned upstream), PG19 frame
  (pgrx major upgrade), catalog/registry integration, signing, and
  publication decisions.
