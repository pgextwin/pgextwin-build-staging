# Container, VM, and Ephemeral Environment Usage Guide

This guide outlines reproducible patterns for using **pgextwin** inside Windows virtual machines, Windows containers, and short-lived developer or test environments.

## Reproducible Provisioning Pattern

Because `pgextwin` requires no persistent configuration file or registry state, it fits cleanly into ephemeral Windows images and VM templates:

1. **Stage outside or during image build**: Run `pgextwin download ... --output <DIR> --json` into a fresh ASCII folder name inside an existing parent directory, then run `pgextwin verify <DIR> --json`.
2. **Pass the verified bundle into ephemeral instances**: Mount or copy the complete verified directory (artifacts, receipt, and signed feed proof intact) into your Windows VM or container image, and re-run `pgextwin verify <DIR> --json` if your security policy requires post-copy validation.
3. **Keep PostgreSQL installation separate**: Apply files into PostgreSQL using your image-build or VM provisioning script after `pgextwin verify` exits with `0`.

## Example Ephemeral Staging Script

```powershell
$parent = "C:\stage"
New-Item -ItemType Directory -Force -Path $parent | Out-Null

$bundle = Join-Path $parent "pg17_x64_ephemeral"
pgextwin download <NAME> --pg 17 --arch x64 --output $bundle --json
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

pgextwin verify $bundle --json
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

## Avoiding Common Ephemeral Pitfalls

- **Reused mount paths**: Because `--output DIR` must not already exist, generate a fresh folder name per build or clean up prior runs in the parent directory before invoking `pgextwin download`.
- **Major-version drift**: Pin the numeric `--pg MAJOR` (`15`–`19`) and `--arch` (`x64` or `x86`) explicitly to match the PostgreSQL version installed in your VM or container image.
- **Standalone tools**: Remember that `standalone` tools are included only when no numeric PostgreSQL major version is selected.

## Related Guides

- CI/CD pipeline integration: `{{CICD_PIPELINE_GUIDE_URL}}`
- Offline and air-gapped transfer workflow: `{{OFFLINE_AIRGAPPED_GUIDE_URL}}`
- Resource management and storage planning: `{{RESOURCE_MANAGEMENT_GUIDE_URL}}`
- Multi-version PostgreSQL management on Windows: `{{MULTI_VERSION_PG_GUIDE_URL}}`
