# Release notes and feed input audit · 2026-12-27

Use DRAFT.md as the scope appendix to #1312. Keep the release tag, date, CLI version, CLI URL and digest, published combination count and signed catalog digest unfilled. The planned matrix cannot supply those values. In the highlights, describe Windows x64 and separate optional PG19 from PG15–18. Follow with the reviewed package subset, known omissions, verification details and third-party notices. The absent column measures old feed coverage only.

## Offline replay

Run from this directory with the public build-clean-candidate checkout at 6d7e5e6d2511bb648e6062300570fb4b79b2553a and the public [historical JSON](https://github.com/pgextwin/catalog/releases/download/catalog-feed-5afd8cdade44b8c0fabb75f9d3aaac6d5740a994/catalog-latest.json).

    python3 render.py /path/to/build-clean-candidate catalog-latest.json > replay.md
    diff -u DRAFT.md replay.md

The renderer reads extension manifests including per-major versions for pg_hint_plan and pgaudit. It selects latest central packages at all three origin levels. This excludes four external pg_show_plans rows nested in a central entry. Five sslutils packages fall outside the plan. It checks tag consistency, asset ID presence, URL suffix and digest syntax. Neither ZIP integrity nor signatures were tested.

## Feed handoff

The fixed #1209 CLI source https://pgextwin.github.io/catalog/feed/v1/current.json returned HTTP 404 on a direct GET without redirects. Keep the fixed URL and identity verification. No fallback to release discovery. The historical v4 JSON and bundle matched their GitHub asset digests. That JSON reports publicationAuthorized and installAuthorized false.

For a future feed, join reviewed package metadata by extension and PG major to the actual release tag, repository and release IDs, asset name, ID, URL and SHA-256. Preserve license evidence, upstream verification, ZIP profile, origin and catalog commit. Compute the published count from that reviewed set. Neither old IDs nor matching version strings establish a new release. No feed, signature or publication is generated here.
