# Public exclusion table audit · 2026-12-27 UTC

Each manifest entry records [row present, missing fields, populated fields differing from #1198] in the cli-unsupported table. Exact string differences are review notes. The five self-built watch rows are separate. Both languages display 8/29 with names, labeled links and reasons. All eight lack review dates. The other 21 lack rows. All eight reasons and hrefs differ from the seed, plus four EN and five JA names.

In pgextwin/catalog at 69cebbe314d2f0ae44406d215c6184c30ded020b, .github/workflows/pages-deploy.yml runs
`python3 scripts/build_pages.py --inputs site/inputs.json --output build/pages-output`.
notIncludedPath selects site/data/not-included.json. validate_not_included_config expects tiers and bilingual officialLabel, absent from the flat #1198 seed. render_not_included_section emits three cells and no date. Review the mapping to tiers, link labels and date rendering before any switch.

Replay from this folder with public snapshots. Hashes pin the whole pages, so unrelated page updates also invalidate the snapshot.

```sh
curl -fsSL https://raw.githubusercontent.com/pgextwin/pgextwin-build-staging/df413f955c685eff3edf93c557c829455baa3c98/docs/display29/manifest.json -o seed.json
curl -fsSL https://pgextwin.github.io/catalog/en/ -o en.html
curl -fsSL https://pgextwin.github.io/catalog/ja/ -o ja.html
python3 test_pages.py seed.json en.html ja.html
```
