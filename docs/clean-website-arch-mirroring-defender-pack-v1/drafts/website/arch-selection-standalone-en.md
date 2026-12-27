# Architecture Selection (`x64` vs `x86`) & Standalone Tools

Last updated: {{LAST_UPDATED_DATE}}

This guide explains how `pgextwin` handles Windows processor architectures (`x64` and `x86`) and how `standalone` tools behave differently from PostgreSQL-major-bound packages.

## Supported Architecture Flags

In `pgextwin`, the `--arch` flag controls which architecture entries are returned or downloaded:

- `pgextwin list` accepts `--arch x64|x86|all`.
- `pgextwin download NAME` accepts `--arch x64|x86`.
- `pgextwin download --all` requires an explicit `--arch x64|x86|all` (along with an explicit `--origin`).

Always match `--arch` to the bitness of your target PostgreSQL server binary on Windows. Loading an `x86` extension binary into an `x64` PostgreSQL server (or vice versa) fails at runtime even when the file downloads cleanly.

## Checking Available Architectures Before Download

Use `pgextwin list` with `--query` and `--arch` to inspect which architecture builds exist in the signed catalog feed (`pgextwin.catalog.feed/v1`) before staging files:

```powershell
pgextwin list --query postgis --pg 17 --arch x64
pgextwin list --query postgis --pg 17 --arch all --json
```

When you pass `--json`, you can inspect the exact architecture and origin fields returned for each entry before running `pgextwin download`.

## How `standalone` Tools Interact With `--pg`

Catalog entries belong to one of three origins (`central`, `external`, `standalone`), or `all` when querying across origins. Unlike PostgreSQL-bound extensions that target a specific numeric major version (`15` through `19`), `standalone` tools are not bound to a single PostgreSQL major version:

- **Single download (`pgextwin download NAME`)**: PostgreSQL-bound packages require a numeric `--pg MAJOR` (`15`–`19`).
- **Standalone selection rule**: `standalone` tools are included only when no numeric `--pg MAJOR` is selected. If you specify a numeric major such as `--pg 17`, `standalone` entries are excluded from that query or bulk selection.

To list or stage `standalone` tools explicitly, select `--origin standalone` without a numeric `--pg` value:

```powershell
pgextwin list --origin standalone --arch x64
pgextwin download --all --origin standalone --pg all --arch x64 --output .\stage-standalone-x64
```

## Separating `x64`, `x86`, and `standalone` Staging Folders

Because `--output DIR` must be a brand-new directory name (using ASCII letters, digits, `-`, or `_` inside an existing parent directory, and avoiding Windows reserved device names), keep architectures and standalone tools in distinct folders:

```powershell
pgextwin download --all --origin central --pg 17 --arch x64 --output .\stage-pg17-x64
pgextwin download --all --origin standalone --pg all --arch x64 --output .\stage-standalone-x64
```

## Verification Behavior Across Architectures

`pgextwin verify DIR` validates the entire staging directory against its completion receipt and signed feed proof without an architecture filter:

```powershell
pgextwin verify .\stage-pg17-x64
pgextwin verify .\stage-standalone-x64 --json
```

Remember that `pgextwin` never installs, upgrades, or uninstalls software and never modifies PostgreSQL installations or databases. After `pgextwin verify` passes, your deployment workflow is responsible for placing `x64` and `x86` artifacts onto matching target hosts.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
