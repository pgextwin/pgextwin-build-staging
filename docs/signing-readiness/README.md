# Hold signing and publication

Muse checked 8/8 readiness surfaces on 26 December 2026 UTC. Signing 0, publication 0. Keep both mains fixed through verification and readback. Hold Build #1053, #1052, #1051 and #1040. No operational action is authorized by this draft.

The latest Build signing run failed while building and smoke-testing pg_stat_monitor PG16. Its attestation and the entire claims check were skipped. The 254 signed package artifacts cannot establish a complete verified set. The run predates current main. The failed step alone does not identify the cause.

Catalog still serves both legacy release assets by metadata. The latest successful workflow skipped signing and publishing. The prior successful publisher used a different commit. The fixed CLI 1.0 endpoint returned HTTP 404, so neither the envelope nor its embedded bundle was available there. Keep clients closed on failure. No fallback to latest.

Epoch 3 is live until 6 January 2027 at midnight JST, exclusive. Renew to Epoch 4 before that boundary. Local authorization excludes publication. Owner approval 1/1 leaves production at 5/296. Keep frozen 095ebfc6 separate from legacy signing. Resolve #1202 evidence holds and #1216 class and license discrepancies first.

## Independent verification for a future authorized review

Run from the matching Build checkout with the original run environment and one ZIP and SPDX document per slot. Use the approved reusable workflow pin from that run and the original intent and run metadata. Require zero exits, both verified predicates, exact subject and claims matches and successful run binding for every slot. A missing claims report blocks promotion.

```bash
set -euo pipefail
flags=(--repo pgextwin/build --signer-workflow pgextwin/build/.github/workflows/central-extension-attested.yml --signer-digest "$SIGNER_PIN" --source-digest "$GITHUB_SHA" --source-ref refs/heads/main --deny-self-hosted-runners --format json)
gh attestation verify "$ZIP" "${flags[@]}" --bundle dist/slsa.sigstore.json --predicate-type https://slsa.dev/provenance/v1 > slsa.json
gh attestation verify "$ZIP" "${flags[@]}" --bundle dist/spdx.sigstore.json --predicate-type https://spdx.dev/Document/v2.3 > spdx.json
python3 scripts/verify-central-attestation-claims.py --zip "$ZIP" --sbom "$SBOM" --slsa-json slsa.json --spdx-json spdx.json --intent "$INTENT" --expected-event "$GITHUB_EVENT_NAME" --major "$PG_MAJOR" --output-table claims.json
python3 scripts/central-signed-main-audit.py --run-json run.json --intent "$INTENT" --claims-report claims.json --output audit.json
```

For the legacy pair set SOURCE to the full SHA after catalog-feed- in the approved release tag. Expect exit zero and true. For new publication independently repeat against the approved unchanged main. These checks do not validate a v1 envelope.

```bash
set -euo pipefail
gh attestation verify catalog-latest.json --repo pgextwin/catalog --bundle catalog-latest.sigstore.json --signer-workflow pgextwin/catalog/.github/workflows/cli-signed-catalog-feed.yml --source-ref refs/heads/main --source-digest "$SOURCE" --deny-self-hosted-runners --format json | jq -e 'length>=1'
```

Only metadata, workflow definitions, authority dates and endpoint availability were checked here. No bundle contents or signatures were verified. See manifest.json for ordered gates, proposed owners and recovery. Run `python3 test_offline.py` for snapshot checks.
