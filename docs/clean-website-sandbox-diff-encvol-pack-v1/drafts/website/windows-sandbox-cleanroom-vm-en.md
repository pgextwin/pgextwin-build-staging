# Windows Sandbox & Clean-Room VM Verification Guide

> Publication URL: `{{SITE_BASE_URL}}` | CLI Release: `{{CLI_RELEASE_TAG}}` | Last Reviewed: `{{REVIEW_DATE}}`

## 1. Purpose and Use Case

Security engineers and database administrators often want to verify staged PostgreSQL extension directories inside a disposable, network-isolated environment before promoting them to internal servers. Windows Sandbox and Hyper-V clean-room VM snapshots provide an ephemeral OS state that pairs naturally with `pgextwin`.

## 2. Why Clean-Room Verification Works Offline

Every completed `pgextwin download` writes the downloaded binaries, completion receipt, and signed `pgextwin.catalog.feed/v1` proof into a single brand-new `--output DIR`. Because `pgextwin` requires no installation, no Windows Registry entries, no external configuration files, and no custom `PGEXTWIN_*` environment variables, you can copy `pgextwin.exe` and a staged directory into a fresh disposable VM with networking disabled and run offline verification immediately.

## 3. Mapping a Staged Directory Read-Only into Windows Sandbox

To verify a host-staged directory inside Windows Sandbox without allowing the sandbox to alter host files, map the CLI folder and the staged directory as read-only in a `.wsb` configuration file:

```xml
<Configuration>
  <Networking>Disable</Networking>
  <MappedFolders>
    <MappedFolder>
      <HostFolder>C:\Tools\pgextwin</HostFolder>
      <SandboxFolder>C:\Users\WDAGUtilityAccount\Desktop\cli</SandboxFolder>
      <ReadOnly>true</ReadOnly>
    </MappedFolder>
    <MappedFolder>
      <HostFolder>C:\pgextwin-staging\pg17_x64_batch01</HostFolder>
      <SandboxFolder>C:\Users\WDAGUtilityAccount\Desktop\stage_ro</SandboxFolder>
      <ReadOnly>true</ReadOnly>
    </MappedFolder>
  </MappedFolders>
</Configuration>
```

Inside the offline sandbox session, run:

```powershell
C:\Users\WDAGUtilityAccount\Desktop\cli\pgextwin.exe --version
C:\Users\WDAGUtilityAccount\Desktop\cli\pgextwin.exe verify C:\Users\WDAGUtilityAccount\Desktop\stage_ro --json
```

`pgextwin verify DIR` validates the entire directory without an architecture filter and needs zero outbound network connectivity.

## 4. Clean-Room Download Testing in a Disposable VM

If you also want to test `pgextwin list` and `pgextwin download` in an isolated clean-room VM with controlled outbound access before reverting to a clean snapshot:

1. Boot from a known-good VM checkpoint containing only the base Windows image and the approved `pgextwin.exe` binary.
2. Stage into a brand-new `--output DIR` inside an existing parent folder (ASCII letters, digits, `-`, `_`; no Windows reserved device names `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`):

```powershell
pgextwin list --origin central --pg 17 --arch x64 --json
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\clean_stage\pg17_x64_test01 --json
pgextwin verify C:\clean_stage\pg17_x64_test01 --json
```

3. Export the verified directory and `--json` verification log to your internal review store (`{{CLEANROOM_EVIDENCE_STORE}}`), then discard or revert the VM snapshot.

## 5. Handling Standalone Tools and Bulk Selections

When testing `pgextwin download --all` in a clean-room VM, always pass explicit `--origin` (`central`, `external`, `standalone`, or `all`) and `--arch` (`x64`, `x86`, or `all`) flags. Remember that `standalone` tools are included only when no numeric `--pg MAJOR` (`15`–`19`) is selected.

## 6. Clean-Room Verification Checklist

- Confirm networking is disabled when performing offline `pgextwin verify DIR --json` checks.
- Mount host staging directories as `ReadOnly` whenever inspecting them inside Windows Sandbox.
- Archive `pgextwin --version` alongside the verification JSON before closing the disposable session.
- Use `pgextwin COMMAND --help` offline if you need to check command flags inside the clean-room VM.
