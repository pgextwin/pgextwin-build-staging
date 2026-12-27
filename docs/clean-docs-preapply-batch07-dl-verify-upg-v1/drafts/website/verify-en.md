# Verify Guide — pgextwin

- Language: English | [日本語](verify-ja.md)
- Status: Pre-application polished draft (Phase B `0/2` — not yet published; final website URL/slug undetermined, placeholder `{{SITE_BASE_URL}}`)
- Source Draft: `pgextwin/pgextwin-build-staging` PR `#1326` (`docs/clean-website-download-verify-upgrade-pack-v1/drafts/website/verify-en.md`)

> **Read-Only Guarantee:** `pgextwin verify` inspects local files only. It never modifies downloaded files, PostgreSQL binaries, configuration files, Windows Registry entries, or databases.

## 1. Run Directory Verification

Pass the output folder created by a completed `pgextwin download` run to `pgextwin verify` (check command syntax anytime with `pgextwin verify --help` and `pgextwin --version`):

```powershell
pgextwin verify DIR [--json]
```

- `DIR`: Output directory produced by a completed `pgextwin download` run.
- `--json`: Emits structured verification results suitable for CI/CD logs and automated checks.
- `pgextwin verify DIR` validates the **entire directory** with **no architecture filter**.

## 2. What Is Verified

When a `pgextwin download` selection succeeds completely, `pgextwin` saves both a receipt and a signed `pgextwin.catalog.feed/v1` proof into `DIR`. Running `pgextwin verify DIR` validates:

1. **Signed feed proof**: Confirms the saved catalog proof against the signed `pgextwin.catalog.feed/v1` contract.
2. **Receipt integrity**: Confirms every expected package file recorded in the receipt is present.
3. **Original file bytes**: Rechecks every downloaded file's bytes against the verified SHA-256 metadata so corruption, truncation, or tampering is detected before manual deployment.

## 3. Handling Verification Failures

If `pgextwin verify DIR` reports any failure (such as a missing receipt from an interrupted download, a modified file, or a hash/signature mismatch):

1. **Do not deploy** files from that directory into your PostgreSQL installation.
2. Re-run `pgextwin download` into a **brand-new** output folder (`--output NEW_DIR`) following the `--output DIR` rules in [Download Guide](download-en.md).
3. Run `pgextwin verify NEW_DIR` again and confirm it succeeds before proceeding to manual deployment (`install-en.md`).

## 4. Related Documents

- Bilingual pair: [検証（Verify）ガイド (JA)](verify-ja.md)
- Companion workflow guides: [Download Guide](download-en.md) | [Upgrade & Uninstall Guide](upgrade-uninstall-en.md)
- Related required documentation: `docs-hub-en.md` (Docs Hub) | `install-en.md` | `faq-en.md` | `troubleshooting-en.md` | `SECURITY.md` | `terms-en.md`
