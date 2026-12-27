# Nine public build observations

Use observations.json to locate the exact uploads in pgextwin/build-clean-candidate and compare candidate evidence for #1314. Each row identifies attempt 1 of .github/workflows/build-extension.yml, normal mode. Select the matrix job by slot. Match artifactSha256 against the downloaded Actions archive and zipSha256 against its zipName member and sidecar. The job log records both hashes and the artifact ID.

Recompute matrixRowSha256 from the parsed MATRIX_ROW passed to invoke-central-build.ps1. Recompute observedLicenseSetSha256 from members, a map of ZIP-only notice paths to lowercase SHA-256 of raw member bytes including README files. Both object digests use Python json.dumps with sort_keys=True, separators=(',',':'), ensure_ascii=True and UTF-8 without trailing newline.

The matrix omits other recipe inputs. VerifyLicense was requested, but a switch alone cannot establish upstream verification of this exact roster. Keep the two null bindings open. Do not substitute the matrix digest for an effective recipe or submit these observations as final receipts. No workflow changes or formal closure.
