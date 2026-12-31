# Site Minor Defects (4 Items + Official-Watch Separation) Fix Candidates

- **Status**: Staging draft candidate only (not applied to `pgextwin/catalog`, not merged, not published)
- **Target Repository & Base Commit**: `pgextwin/catalog` @ `ea8a8715b4ecfb2584d6df335e077994287a4fce`
- **Patched Files** (`site-minor-defects.patch`):
  - `tools/site/build_site.py` (`+47 / -16`)
  - `.github/workflows/pages-deploy.yml` (`+1 / -12`)
- **Regeneration Check**: `python3 tools/site/build_site.py --check` -> `PASS` (`56` files, including new styled `site/index.html`)

## Presence Audit on Latest `pgextwin/catalog@main` (`ea8a8715b4ecfb2584d6df335e077994287a4fce`)

All 4 minor defects from the 2026-12-29 EN/JA rendering check **remain present**, and the non-included page **needs explicit separation** for the 5 official-build watch items:

1. **JA top developer links still in English** — **PRESENT -> FIXED**
   - `build_site.py` hardcoded `build`, `architecture`, `catalog feed`, `recipes`, `API / JSON` (and `install` in user card / `cli.html`).
   - Localized JA labels: `ビルドレシピ（build）`, `アーキテクチャ`, `カタログフィード`, `運用レシピ`, `API / JSON` (plus `インストール手順`, `CLI リファレンス`).
2. **Language switcher jumps to top page instead of corresponding page** — **PRESENT -> FIXED**
   - `chrome()` hardcoded `<a href="{up}{other}/">`.
   - Verified 100% 1-to-1 EN/JA page parity (`26` EN + `26` JA = `52` pages: `index.html`, `cli.html`, `not-included.html`, `in-progress.html`, and all `22` `docs/*.html`).
   - Updated `chrome()` to take `path` and link to the exact counterpart (`52/52` verified resolving to existing counterpart files).
3. **Count display shows `85` (`78` included + `7` external/standalone) without breakdown** — **PRESENT -> FIXED**
   - Updated `pkg-count` template and `filter.js` to display exact breakdown dynamically:
     - EN: `85 packages shown (78 included by pgextwin · 7 external / standalone)`
     - JA: `85 件表示（収録 78 件・外部/スタンドアロン 7 件）`
4. **Root page is unstyled** — **PRESENT -> FIXED**
   - `pages-deploy.yml` wrote a bare HTML heredoc with no CSS or viewport.
   - Generated styled `site/index.html` in `build_site.py` (with `assets/styles.css`, `viewport`, GA `G-L47JPK7V99`, `meta refresh` to `en/`, and styled `English` / `日本語` buttons) and replaced the inline heredoc in `pages-deploy.yml` with `test -f build/pages-output/index.html`.
5. **Non-included page official-build watch (5 items) vs. non-included (23 items)** — **NEEDS CLARIFICATION -> FIXED**
   - Verified `not-included.json` has `23` items and `official-watch.json` has `5` items (`timescaledb`, `hypopg`, `pg_qualstats`, `pg_permissions`, `pg_squeeze`) with `0` ID overlap.
   - Added `(5)` to the `Official builds under observation` / `公式ビルド監視中` heading and added an explicit EN/JA note stating they are tracked separately from (and not counted toward) the 23 non-included items.
