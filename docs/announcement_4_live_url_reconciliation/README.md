# Public Announcement Copy (4 Pieces, EN/JA) — Live URL Final Reconciliation Pack

- **Source Baseline**: Draft PR `#1672` (`761a773e52e8b2970970de1fb0326f2884f8eb88`), which retained `{{CUTOVER_DATE}}` and `{{OFFICIAL_RELEASE_URL}}` placeholders prior to public cutover.
- **Pivot Reason**: Primary `ready` 24 upstream approval mapping was confirmed already complete 1-to-1 in existing draft PRs `#1666` (`5ed24474a140a94611a2e2fa260dee2499938874`, 24/24 `rowId` + `destinationUrl` + `subjectEn` + `bodyEn`) and `#1675` (`787508331045d2815e62045f4fe70e78e1b6b0c5`, 24/24 exact `rowId` & `subjectEn` match; `hold` 48 masked to count/category only; `approved 0/79`, `sent 0/79` maintained).
- **Responsible Authoring Role**: GeminiアプリTask担当（人の目に届く文章の最終照合・清書）。

## Reconciled Live Public URLs (All Verified HTTP `200` on `2026-12-28`)

| Item | Placeholder in `#1672` | Verified Live Value | HTTP |
| --- | --- | --- | --- |
| Cutover Date | `{{CUTOVER_DATE}}` | `2026-12-28` | — |
| CLI Official Release | `{{OFFICIAL_RELEASE_URL}}` | `https://github.com/pgextwin/catalog/releases/tag/cli-v1.0.0` | `200` |
| Extension Releases (63 extensions / 296 central slots) | `{{OFFICIAL_RELEASE_URL}}` | `https://github.com/pgextwin/build/releases` | `200` |
| Catalog Website | — | `https://pgextwin.github.io/catalog` | `200` |
| Pinned Signed Feed | — | `https://pgextwin.github.io/catalog/feed/v1/current.json` | `200` |
| Build Repository | — | `https://github.com/pgextwin/build` | `200` |
| Catalog Repository | — | `https://github.com/pgextwin/catalog` | `200` |

## Files
- `DISCUSSION-EN.md` — GitHub Discussion announcement (English, live URLs resolved)
- `DISCUSSION-JA.md` — GitHub Discussion announcement (Japanese, live URLs resolved)
- `SHORT-EN.md` — Short public announcement (English, live URLs resolved)
- `SHORT-JA.md` — Short public announcement (Japanese, live URLs resolved)
- `test_announcement_4_live_url_reconciliation.py` — Automated URL, placeholder-zero, and leak-prevention tests
