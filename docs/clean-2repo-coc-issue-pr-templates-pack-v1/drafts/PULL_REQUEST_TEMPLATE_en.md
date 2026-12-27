## Summary
Briefly describe the change and link any related issue.

## Target Scope
- [ ] `pgextwin/build` (extension recipe / patch / workflow / smoke test)
- [ ] `pgextwin/catalog` (CLI / signed catalog tooling / bilingual website / docs)

## Mandatory Checklist
- [ ] License files and third-party notices are verified and included (PostgreSQL License for original pgextwin files; upstream terms preserved).
- [ ] Any upstream tag/commit pins and Windows x64 compatibility patches are explicitly documented.
- [ ] Local unit tests / smoke tests pass for the affected PostgreSQL major versions (15–19) or CLI commands (`list` / `download` / `verify`).
- [ ] No fabricated URLs, SHA-256 hashes, credentials, or private local paths are introduced.
- [ ] Security vulnerabilities are NOT disclosed in this PR (see `SECURITY.md`).
