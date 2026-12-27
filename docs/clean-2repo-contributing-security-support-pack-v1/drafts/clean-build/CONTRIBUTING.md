# Contributing to pgextwin build

[日本語](CONTRIBUTING_ja.md)

Thank you for your interest in `pgextwin/build`. pgextwin aims to make verified PostgreSQL 15–19 extensions available on Windows x64 through a single CLI and signed catalog.

## Core Requirements for Every Contribution

1. **License & Third-Party Notice Verification (Mandatory)**
   - Original pgextwin build tooling and documentation are licensed under the [PostgreSQL License](LICENSE).
   - Every third-party extension, bundled library, or upstream-derived patch MUST include verified license files under `extensions/<name>/licenses/` and reflect any required notices in `THIRD-PARTY-NOTICES.md`.
   - Do not submit packages whose upstream license terms or bundled dependency notices cannot be verified.
2. **Explicit Upstream Pinning & Patch Transparency**
   - Pin exact upstream tags or commit SHAs in `extensions/<name>/extension.json`.
   - Keep Windows x64 / MSVC compatibility patches minimal, isolated under `extensions/<name>/patches/`, and clearly documented with their purpose and upstream relation.
3. **Reproducible Windows x64 Build & Smoke Tests**
   - Provide or update `extensions/<name>/tests/smoke-test.ps1` and `test-contract.json` covering the target PostgreSQL major versions (15–19).
   - Verify that build outputs do not introduce unpinned external downloads or private/local path leakage.

## Pull Request Workflow

1. Open an issue at `{{BUILD_ISSUES_URL}}` before adding a new extension or changing packaging conventions.
2. Submit a focused pull request describing the target extension, PostgreSQL major versions, license review status, and any upstream patches.
3. Do not report security vulnerabilities in public issues or pull requests; see [SECURITY.md](SECURITY.md).
