# Formal-Integration Pre-HOLD Aggregation Validator (v1)

## Scope & Governance
- **Purpose**: Mechanically aggregate, classify (`owner-decision` / `data-missing` / `implementation-missing` / `live-check`), and deduplicate all HOLD items across the **15 open draft PRs (`#616`–`#630`)** on `pgextwin/pgextwin-build-staging`, isolate the **true formal-integration blockers** from post-publication / web / feature HOLDs, and audit for any counter-evidence to the current baseline (`diagnostic: 296/296`, `repairPending: 0`, `formalBinding: 0/296`).
- **Strict Constraints**: Read-only against all PR evidence files (`20/20` tracked files SHA-256 unchanged), zero new external lookups, zero fabrication, zero formal binding, zero publication, zero signing, zero merge, zero `workflow_dispatch`.
- **Validator Script**: `scripts/validate-formal-prehold-aggregation.py` (Python 3 stdlib only, built-in `--self-test` **8/8 PASS**).

## Aggregation Summary

| Category | Raw Signals (41) | Deduplicated Unique HOLDs (15) | True Formal-Integration Blockers (6) | Non-Blocker / Post-Pub / Feature HOLDs (9) |
|---|---:|---:|---:|---:|
| `owner-decision` | 3 | **3** | **1** | 2 |
| `data-missing` | 16 | **5** | **2** | 3 |
| `implementation-missing` | 10 | **3** | **1** | 2 |
| `live-check` | 12 | **4** | **2** | 2 |
| **Total** | **41** | **15** *(26 duplicates removed)* | **6** | **9** |

- **Governance Baseline Counter-Evidence Audit**: **`0` counter-evidence found** across all 15 audited PRs (`diagnostic: 296/296`, `repairPending: 0`, `formalBinding: 0/296`, `dispatches: 0` unchanged).

## True Formal-Integration Blockers (6 Unique HOLDs)

| ID | Category | Source PRs | Blocker Description |
|---|---|---|---|
| `HOLD-OWN-01` | `owner-decision` | `#630` *(+ `formalBindingCount=0` across `#616`–`#630`)* | Per-frame genuine owner approval & final formal binding authorization (`0/296`) |
| `HOLD-DATA-01` | `data-missing` | `#618`, `#630` | Trusted Windows host originals & SDK/local source intake unsupplied (`45/45` priority rows, `actualHostAdmissions=0`) |
| `HOLD-DATA-02` | `data-missing` | `#616`, `#617`, `#618`, `#628`, `#630` | Actual final private candidate outputs, recipe SHA-256 bindings & 83-slot final production NOTICE ZIP closures (`0/83`) unsupplied |
| `HOLD-IMPL-03` | `implementation-missing` | `#616`, `#617`, `#629` *(all `#616`–`#630` unmerged)* | Candidate/rehearsal verifier & manifest fixes remain unmerged draft PRs (`mergedPRs=0`) not yet applied to the authorized private formal workflow |
| `HOLD-LIVE-01` | `live-check` | `#616`, `#618`, `#620`, `#626`, `#628`, `#629`, `#630` | Actual final runtime & 28-edge dependency-bridge witness execution unobserved (`0` live runs / `12/45` bridge rows) |
| `HOLD-LIVE-02` | `live-check` | `#619`, `#622` | Live Windows host IPv4 TCP `dynamicport`/`excludedportrange` (`netsh`), bind & PostgreSQL start unobserved |

## Non-Blocker / Post-Publication / Web / Feature HOLDs (9 Unique HOLDs)
- **`owner-decision` (2)**: `HOLD-OWN-02` (PR `#624`: 79-row post-publication per-contact outreach approval), `HOLD-OWN-03` (PR `#627`: scope decision on 4 `research-only:candidate` items for non-included-29 page).
- **`data-missing` (3)**: `HOLD-DATA-03` (PR `#619`/`#621`/`#623`/`#624`/`#627`: private master & private-only staging assets not exported to public staging), `HOLD-DATA-04` (PR `#623`: missing `lastVerified`/`lastReviewed` field in `not-included.json`), `HOLD-DATA-05` (PR `#624`: residual 6/54 permission rows without confirmed public repo/issue reference).
- **`implementation-missing` (2)**: `HOLD-IMPL-01` (PR `#619`: deferred `metadata/postgresql.json` `testPort: 55432` update + 2 install guards + 3 smoke fallback removals), `HOLD-IMPL-02` (PR `#625`: canonical `--parity` `C/N/D/R/P` across catalog/CLI/Website).
- **`live-check` (2)**: `HOLD-LIVE-03` (PR `#621`/`#623`: live GitHub Pages HTTP headers & external/official URL reachability), `HOLD-LIVE-04` (PR `#624`: 2 existing-record-only permission references not live-rechecked).

## Files Included
- `scripts/validate-formal-prehold-aggregation.py` — Read-only aggregator, classifier, deduplicator & self-test script
- `docs/formal-prehold-aggregation-v1/README.md` — This report
- `docs/formal-prehold-aggregation-v1/summary.json` — Machine-readable summary, counts, PR manifest & baseline audit
- `docs/formal-prehold-aggregation-v1/deduplicated-holds.json` — 6 true formal-integration blockers + 9 non-blocker HOLDs
- `docs/formal-prehold-aggregation-v1/raw-hold-signals.json` — All 41 raw HOLD signals extracted verbatim from PRs `#616`–`#630`
- `docs/formal-prehold-aggregation-v1/self-test.json` — Built-in synthetic self-test evidence (`8/8` PASS)
