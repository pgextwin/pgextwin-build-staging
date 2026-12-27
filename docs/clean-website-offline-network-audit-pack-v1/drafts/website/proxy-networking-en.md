# Proxy and Corporate Networking Guide

This guide summarizes networking, proxy, and firewall considerations when running **pgextwin** inside restricted enterprise Windows networks.

## Outbound Network Scope

`pgextwin` requires outbound HTTPS access only during online discovery and download commands (`pgextwin list` and `pgextwin download`):

- **Signed catalog feed retrieval**: Fetches the published signed feed envelope from the official distribution endpoint (`{{PUBLIC_FEED_ENDPOINT_URL}}` — to be confirmed at post-G1 publication).
- **Artifact retrieval**: Downloads package bytes from the origin listed in the signed catalog (`central`, `external`, or `standalone`).
- **Offline verification**: `pgextwin verify DIR` checks the local staging directory without needing to modify PostgreSQL or install software.

## Windows Proxy and TLS Trust Considerations

- **OS-level proxy configuration**: Under the CLI 1.0 contract, `pgextwin` does not require custom proxy flags. Configure outbound HTTP/HTTPS proxy rules through standard Windows networking settings approved by your network team.
- **TLS inspection and root certificates**: If your organization performs outbound HTTPS inspection, ensure the corporate root certificate is properly installed in the Windows certificate store so TLS handshakes succeed cleanly.
- **Byte-integrity enforcement**: Even behind a caching proxy, every `pgextwin download` transfers and rechecks original bytes. Any proxy modification or truncated transfer causes verification to fail rather than silently accepting altered files.

## Firewall Allowlist Planning

When preparing firewall or proxy allowlists for `pgextwin`:

1. Confirm the official feed and distribution endpoints listed in `{{DISTRIBUTION_CHANNELS_GUIDE_URL}}` (to be confirmed upon public release).
2. If you restrict `--origin` to `central` (for example, `pgextwin download --all --origin central --pg 17 --arch x64 --output .\stage_central --json`), you can limit artifact traffic to central-origin packages instead of external origins.
3. If direct internet egress from database hosts is prohibited, use the two-stage staging approach documented in `{{OFFLINE_AIRGAPPED_GUIDE_URL}}`.

## Related Guides

- Offline and air-gapped transfer workflow: `{{OFFLINE_AIRGAPPED_GUIDE_URL}}`
- Environment variables and OS context: `{{ENVIRONMENT_VARIABLES_GUIDE_URL}}`
- Troubleshooting connection errors: `{{TROUBLESHOOTING_GUIDE_URL}}`
- Incident response for feed or verification failures: `{{INCIDENT_RESPONSE_GUIDE_URL}}`
