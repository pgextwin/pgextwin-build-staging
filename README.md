# pgextwin build

Build and verify selected PostgreSQL extensions on Windows x64. Choose a package for your PostgreSQL major version and check its SHA-256 and available provenance before use.

The [catalog](https://pgextwin.github.io/catalog/en/) describes installation, compatibility and licensing. The [release page](https://github.com/pgextwin/build/releases) lists the central packages that have been published. Upstream providers maintain the extensions themselves. License terms and third-party notices accompany each distributed package.

**Staging Policy.** This repository is the staging workspace for `pgextwin/build`; all experiments, candidate builds, and pre-release checks stay here so production `main` stays clean.
Only definitions that pass full approved PostgreSQL-matrix builds and package inspection move to `pgextwin/build` via clean PRs, single `windows.1` tags for new extensions, and full artifact/catalog/CLI verification.
See [AGENTS.md](AGENTS.md) for the full clean production migration workflow and exception rules.

**License.** Original pgextwin build tooling and documentation are under the [PostgreSQL License](LICENSE). Third-party extensions, bundled libraries, patches containing upstream code, and their notices retain their own terms. See [third-party notices](THIRD-PARTY-NOTICES.md).

[日本語](README_ja.md)
