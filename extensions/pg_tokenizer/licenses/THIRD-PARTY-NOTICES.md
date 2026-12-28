# Third-party notices: pg_tokenizer candidate

This candidate ZIP is an unofficial pgextwin Windows x64 staging build. It is
not an official upstream release, not a formal pgextwin inclusion, and **not
cleared for public redistribution** until the licensing items noted in Section 3
are resolved.

---

## 1. pg_tokenizer 0.1.1

- **Upstream**: `supervc-stack/pg_tokenizer.rs` (formerly
  `tensorchord/pg_tokenizer.rs`), tag `0.1.1`, commit
  `2a3afc523353eff623b56aa8f911637476eabaf9`, tree
  `239a33dba4b77d432d29a61d8c8ad6dc78989fb4`.
- **License**: Apache License, Version 2.0 (`Apache-2.0`). The full license text
  is reproduced byte-identically in `LICENSE` at the root of this ZIP and in
  `extensions/pg_tokenizer/licenses/LICENSE` in the staging repository (upstream
  blob `f49a4e16e68b128803cc2dcea614603632b04eac`).
- **Source modifications**: The pinned upstream checkout is kept unmodified;
  one minimal Windows compatibility patch (`patches/win32-exec-backend-pg-init.patch`)
  is applied in CI to the temporary build copy (`src/lib.rs`: check
  `!process_shared_preload_libraries_in_progress` instead of `IsUnderPostmaster`
  for Windows `EXEC_BACKEND` compatibility). In addition, `@CARGO_VERSION@` in
  `pg_tokenizer.control` is substituted with `0.1.1` during packaging (matching
  upstream `tools/package.sh`).

---

## 2. Dictionary Data Decision (Lindera vs. Jieba)

### Lindera (`lindera` 0.42.4, Cargo.toml `0.42.2`) — Built WITHOUT embedded dictionaries
- **Crate**: `lindera` 0.42.4 / `lindera-dictionary` 0.42.4 (`https://github.com/lindera/lindera`), License:
  MIT (`Copyright (c) 2019 by the project authors`).
- **Decision**: This candidate is built with `--no-default-features --features pg18`,
  **excluding** `lindera-ipadic`, `lindera-ipadic-neologd`, `lindera-unidic`,
  `lindera-ko-dic`, and `lindera-cc-cedict` (matching upstream `tools/package.sh`
  and `release.yml`).
- **Rationale**: Enabling `lindera-ipadic` causes `lindera-ipadic` 0.42.2's
  `build.rs` to download `mecab-ipadic-2.7.0-20070801.tar.gz` at build time over
  the network (verified only by MD5) and embeds IPADIC binary data into the DLL.
  Per `lindera-ipadic/NOTICE.txt`, `mecab-ipadic` is governed by the custom
  **NAIST + ICOT Free Software** license (non-OSI, requires verbatim attachment
  of Section 3 "NO WARRANTY" and compliance with export/local-jurisdiction
  distribution terms). Excluding `lindera-*` keeps dictionary licensing clean
  and avoids network-fetched binary dictionary blobs at compile time.
- **Limitation**: Builtin Lindera models (`kind = "ipadic"`, etc.) are not
  available in this build; external Lindera dictionary paths remain supported by
  `lindera`.

### Jieba (`jieba-rs` 0.7.4, Cargo.toml `0.7.2`) — Embedded MIT dictionary
- **Crate**: `jieba-rs` 0.7.4 (`https://github.com/messense/jieba-rs`), License:
  MIT.
  - `Copyright (c) 2018 - 2019 messense`
  - `Copyright (c) 2019 Paul Meng`
  - Derived from `fxsjy/jieba` (MIT, `Copyright (c) 2012 - 2013 Sun Junyi`).
- **Embedded data**: `jieba-rs` enables feature `default = ["default-dict"]` by
  default and embeds `src/data/dict.txt` (5.07 MB raw, compressed via
  `include-flate`) into `pg_tokenizer.dll`. (`src/data/idf.txt` is gated behind
  the `tfidf` feature, which `pg_tokenizer` does not enable.)

---

## 3. Embedded Assets in Upstream `assets/` (IMPORTANT LICENSING AUDIT)

Unmodified upstream `src/model/builtin.rs` and `src/token_filter/stopwords.rs`
unconditionally embed the following files from `assets/` into `pg_tokenizer.dll`
via `include_bytes!` / `include_str!`:

### 3.1 Pretrained models (`assets/model/`)
1. **`assets/model/bert_base_uncased.json`** (456 KB)
   - Origin (per upstream `docs/06-model.md`):
     `https://huggingface.co/google-bert/bert-base-uncased`
   - License: `Apache-2.0`.
2. **`assets/model/llmlingua2.json`** (8.7 MB, default preloaded model)
   - Origin (per upstream `docs/06-model.md`):
     `https://huggingface.co/microsoft/llmlingua-2-xlm-roberta-large-meetingbank`
   - License: `MIT`.
3. **`assets/model/wiki_tocken.json`** (1.4 MB)
   - Origin (per upstream `docs/06-model.md`): vocabulary trained on
     `https://huggingface.co/datasets/iohadrubin/wikitext-103-raw-v1`
     (WikiText-103, derived from Wikipedia).
   - License status: **Needs owner confirmation before redistribution**. The
     Hugging Face dataset card omits a `license` field; WikiText-103 is
     ordinarily distributed under `CC-BY-SA-3.0`.
4. **`assets/model/gemma2b.json`** (11 MB) — **BLOCKING FOR PUBLIC REDISTRIBUTION**
   - Origin (per upstream `docs/06-model.md`):
     `https://huggingface.co/google/gemma-2b` (`gated: manual`, `license: gemma`).
   - License status: Governed by the **Gemma Terms of Use**
     (`https://ai.google.dev/gemma/terms`), which is **not an OSI-approved
     open-source license** and imposes a Prohibited Use Policy plus mandatory
     downstream distribution of the Gemma Terms of Use and modification notices.
     Upstream `pg_tokenizer.rs` embeds `gemma2b.json` without reproducing the
     Gemma Terms of Use.
   - **Action required before any formal inclusion or public distribution**:
     Owner decision on whether to strip `gemma2b.json` (via a separate build
     patch) or decline inclusion unless upstream decouples non-OSI model assets.

### 3.2 Stopword lists (`assets/stopwords/`)
- `assets/stopwords/lucene_english` (33 words): Apache Lucene English stopwords
  (`Apache-2.0`).
- `assets/stopwords/nltk_english` (179 words): NLTK English stopwords
  (`Apache-2.0`).
- `assets/stopwords/iso_english` (1298 words): `stopwords-iso/stopwords-en`
  (`MIT`).

---

## 4. Bundled Direct & Notable Rust Dependencies

Upstream `Cargo.toml` does not commit a `Cargo.lock`; the exact resolved
versions for this CI run are recorded in `build-info.json`. Direct and notable
compiled components include:

- **`pgrx` =0.16.1** (`pgcentralfoundation/pgrx`) — License: `MIT`
  (Portions Copyright 2019-2021 ZomboDB, LLC; Portions Copyright 2021-2023
  Technology Concepts & Design, Inc.; Portions Copyright 2023-2025 PgCentral
  Foundation, Inc.).
- **`rust-stemmers` 1.2.0** (pinned git rev
  `51696378e352688b7ffd4fface615370ff5e8768` at
  `https://github.com/tensorchord/rust-stemmers.git`, fork of
  `CurrySoftware/rust-stemmers`) — License: `MIT` / `BSD-3-Clause`
  (`Copyright (c) 2017 Jakob Demler`; embeds generated Snowball stemming
  algorithms under `BSD-3-Clause`, `Copyright (c) 2001, Dr Martin Porter` and
  contributors).
- **`tokenizers` 0.21.4** (Cargo.toml `0.21.0`, `huggingface/tokenizers`) — License: `Apache-2.0`.
  Default features compile:
  - `onig` 6.5.3 / `onig_sys` 69.9.3 (Oniguruma C library) — License: `MIT` (Rust bindings) /
    `BSD-2-Clause` (Oniguruma, Copyright (c) 2002-2023 K.Kosako).
  - `esaxx-rs` 0.1.10 (with `cpp` feature, derived from `esaxx` C++ suffix array
    library) — License: `MIT OR Apache-2.0` (`esaxx` by Daisuke Okanohara,
    MIT).
  - `spm_precompiled` — License: `Apache-2.0`.
- **`tocken` 0.1.0** (`kemingy/tocken`) — License: `Apache-2.0`.
- **`regex` 1.13.2** (Cargo.toml `1.11.1`, `rust-lang/regex`) — License: `MIT OR Apache-2.0`
  (embeds Unicode character property tables under `Unicode-3.0`).
- **`unicode-normalization` 0.1.26** (Cargo.toml `0.1.24`, `unicode-rs/unicode-normalization`) —
  License: `MIT OR Apache-2.0` (embeds Unicode normalization tables under
  `Unicode-3.0`).
- **`unicode-segmentation` 1.14.0** (Cargo.toml `1.12.0`, `unicode-rs/unicode-segmentation`) —
  License: `MIT OR Apache-2.0` (embeds Unicode UAX #29 tables under
  `Unicode-3.0`).
- **`dashmap` 6.1.x** — License: `MIT`.
- **`validator` 0.20.x** — License: `MIT`.
- **`anyhow` 1.0.x**, **`serde` 1.0.x**, **`serde_json` 1.0.x**, **`toml` 0.8.x**
  — License: `MIT OR Apache-2.0`.

> **Note**: Because upstream does not commit `Cargo.lock`, a full transitive
> crate license/notice inventory (plus lockfile pinning) must be completed prior
> to any public redistribution or formal pgextwin inclusion.
