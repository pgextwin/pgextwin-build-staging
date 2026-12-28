# Post-Launch External Verification Report: Windows Fresh-Install E2E (EN)

- **Date**: `2026-12-28` (JST)
- **Execution Environment**: Linux `x86_64` (`6.12.105+`) — **No Windows x64 host available**
- **Native Windows E2E Status**: **Pending Windows x64 host (`0/1` unchanged)**
- **Anonymous Substitute Verification Status**: **PASS**

## 1. Windows Real-Machine Limitation

Native execution of `pgextwin.exe` (`list` / `download` / `verify`) and installation into a live Windows PostgreSQL 15–19 instance (`CREATE EXTENSION`) cannot be executed in this Linux `x86_64` environment (neither Windows, Wine, nor `.NET` is present). To avoid any fabricated execution claim, native Windows E2E remains **0/1**, and all verifiable anonymous public-path checks were executed as substitute measurements below.

## 2. Verified Anonymous Public-Path Measurements

| Artifact / Endpoint | Public URL | HTTP | Size (Bytes) | Verified SHA-256 | Result |
| --- | --- | --- | --- | --- | --- |
| CLI binary (`cli-v1.0.0`) | `https://github.com/pgextwin/catalog/releases/download/cli-v1.0.0/pgextwin.exe` | `200` | `9,881,600` | `c83dbc86efda9b4ec965127f636fbdaff1ee578eec33d05376ac1736d17f8233` | PASS (PE32+ `0x8664`, matches `SHA256SUMS.txt`) |
| CLI checksums | `https://github.com/pgextwin/catalog/releases/download/cli-v1.0.0/SHA256SUMS.txt` | `200` | `368` | `d9948afd0001a8bb8386f36eaa0d7a648f1d7933103b14e291564bbf0e41dd48` | PASS |
| Pinned signed feed envelope | `https://pgextwin.github.io/catalog/feed/v1/current.json` | `200` | `1,421,486` | `f887ec27d5080432125db6311b227439c3fae522080116127c90ebc1ae3fa09b` | PASS (`pgextwin.catalog.envelope/v1`) |
| Decoded feed payload (`catalog-latest.json`) | Embedded `feedBytesBase64` in `current.json` | — | `1,058,094` | `dfafe08bd54ad2a9d782521d86d7ad0b3bbb094d83b6b2386874c40b05e89fda` | PASS (matches DSSE subject digest) |
| Sample central package (`vector`, PG17 x64) | `https://github.com/pgextwin/build/releases/download/vector/v1.0.0-windows.1/vector-v1.0.0-pg17-windows-x64.zip` | `200` | `123,574` | `b123198dd1f56d54359d6e197aba258e2aa96d87866a11613eea1f2a0e26726b` | PASS (matches feed `sha256` & `bytes`) |

## 3. Feed Signature & Substitute `list` / `download` / `verify` / Install-Layout Results

- **Sigstore Bundle Verification**: `application/vnd.dev.sigstore.bundle.v0.3+json` (`application/vnd.in-toto+json`). Cryptographic `ECDSA(SHA-256)` verification of the DSSE PAE signature against the embedded Fulcio X.509 certificate **PASS**; certificate SAN confirmed as `https://github.com/pgextwin/catalog/.github/workflows/cli-signed-catalog-feed.yml@refs/heads/main`; DSSE subject digest matches `catalog-latest.json` exactly.
- **`list` (Substitute from verified feed)**: Total **318 items** (`central: 296`, `external: 19`, `standalone: 3`; `x64: 317`, `x86: 1`). Filter `--origin central --pg 17 --arch x64` yields **61 items**.
- **`download` (Substitute)**: Anonymous HTTP `200` retrieval of `vector-v1.0.0-pg17-windows-x64.zip` (`123,574` B).
- **`verify` & Install-Layout Check (Substitute)**: Exact SHA-256 match against the signed feed; ZIP CRC integrity check (`testzip()`) returned `None` (PASS) across **51 entries**, containing `lib/vector.dll`, `share/extension/vector.control`, `share/extension/vector--1.0.0.sql`, upgrade scripts, `LICENSE`, `PACKAGE-INFO.json`, and `central-signed-main-intent.json`.

## 4. Remaining Steps Required on a Windows x64 Host (to close `0/1 -> 1/1`)

1. Run `pgextwin.exe --version`, `pgextwin.exe list --origin central --pg 17 --arch x64`, `pgextwin.exe download vector --origin central --pg 17 --arch x64 --output C:\pgextwin-verify\pg17_x64_run01`, and `pgextwin.exe verify C:\pgextwin-verify\pg17_x64_run01` on a clean Windows x64 host.
2. Stage `lib/` and `share/extension/` into a Windows PostgreSQL 17 instance and confirm `CREATE EXTENSION vector;` succeeds.
