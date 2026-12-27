# CI/CD Pipeline Integration Guide

This guide explains how engineering teams can integrate **pgextwin** into Windows CI/CD pipelines (such as hosted or self-hosted Windows runners) to stage, verify, and archive PostgreSQL extension bundles reproducibly.

## Recommended Pipeline Stages

Keep artifact retrieval and verification isolated from deployment jobs:

1. **Pin and record CLI version**: Run `pgextwin --version` in your job log so every pipeline run records the exact CLI binary used.
2. **Query and log catalog state**: Run `pgextwin list --pg <MAJOR> --arch <ARCH> --json` and upload the output as a build log or audit artifact.
3. **Stage into a unique per-run directory**: Use a run-specific ASCII folder name under an existing workspace directory (for example, `.\stage_pg17_x64_<RUN_ID>`) so parallel or retried jobs never collide with existing folders.
4. **Gate downstream jobs with `pgextwin verify`**: Run `pgextwin verify <STAGE_DIR> --json` immediately after download. Only publish or hand off the staged bundle when exit code `0` is returned.

## Example Windows Runner Step Sequence

```powershell
$ErrorActionPreference = "Stop"

pgextwin --version
pgextwin list --pg 17 --arch x64 --origin central --json > catalog_snapshot.json
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$stageDir = ".\stage_pg17_x64_run1"
pgextwin download --all --origin central --pg 17 --arch x64 --output $stageDir --json > download_result.json
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

pgextwin verify $stageDir --json > verify_result.json
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

## Artifact Archiving and Re-Verification

- Archive the entire staging directory intact—including all downloaded files, the receipt, and the signed feed proof—rather than stripping metadata files.
- Re-run `pgextwin verify <STAGE_DIR> --json` in downstream release or deployment environments before applying files via your organization's PostgreSQL deployment procedure.
- Remember that `pgextwin verify` checks the entire directory with no architecture filter and never modifies PostgreSQL.

## Related Guides

- PowerShell and shell scripting patterns: `{{POWERSHELL_SHELL_GUIDE_URL}}`
- Supply-chain and audit evidence collection: `{{SUPPLY_CHAIN_AUDIT_GUIDE_URL}}`
- Offline and air-gapped handoff workflow: `{{OFFLINE_AIRGAPPED_GUIDE_URL}}`
- Exit status and JSON output contract: `{{EXIT_STATUS_JSON_GUIDE_URL}}`
