# Replay the eight public rows locally

Use a disposable pgextwin/catalog checkout at 69cebbe314d2f0ae44406d215c6184c30ded020b. Set D to the absolute path of this staging directory. From the catalog root run

```sh
curl -fsSL https://raw.githubusercontent.com/pgextwin/pgextwin-build-staging/df413f955c685eff3edf93c557c829455baa3c98/docs/display29/manifest.json -o seed.json
git apply "$D/catalog.patch"
python3 scripts/build_pages.py --inputs site/inputs.json --output build/pages-output
python3 "$D/check.py" seed.json build/pages-output
```

The patch maps the eight displayed #1198 seeds onto existing IDs. URLs double as bilingual link labels because the original labels describe different destinations. Review dates stay at 2026-12-21. The other 21 rows and five separate watch notes are outside this change. Review wording and destination suitability before use. This rehearsal verifies string parity only.
