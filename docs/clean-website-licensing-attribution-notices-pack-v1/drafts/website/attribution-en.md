# Attribution Guide

How `pgextwin` credits upstream authors and what attribution records users should preserve when redistributing verified packages.

## 1. Upstream Ownership & Credit

`pgextwin` packages Windows builds and catalog metadata for extensions and tools created by independent upstream open-source projects across `central`, `external`, and `standalone` origins. Copyright and trademarks remain with their respective upstream authors and organizations.

## 2. Preserving Attribution When Redistributing

When copying or redistributing files from a verified `pgextwin` output folder (`--output DIR`):
1. **Keep copyright and license texts intact**: Preserve all bundled `LICENSE`, `COPYING`, and `NOTICE` files alongside the distributed binaries.
2. **Retain package provenance**: Keep the verified directory's saved **receipt** and **signed feed proof** (written into `DIR` on a completed `pgextwin download`) when archiving or passing bundles through internal release pipelines.
3. **Avoid misleading endorsement claims**: Clearly distinguish your own distribution or application from both `pgextwin` and the upstream extension authors.

## 3. Reporting Attribution Issues

If you notice a missing or inaccurate copyright holder or upstream reference, report it via the public issue tracker (`{{GITHUB_ISSUES_URL}}`). See also: Licensing Guide (`{{WEBSITE_LICENSING_EN_URL}}`) and Third-party Notices (`{{WEBSITE_THIRD_PARTY_NOTICES_EN_URL}}`).
