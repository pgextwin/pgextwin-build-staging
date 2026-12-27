# Licensing Guide

This guide explains how `pgextwin` verifies licenses for distributed PostgreSQL extensions and related tools, and what users should check before deploying or redistributing packages.

> **Informational Note:** This page summarizes `pgextwin` project policies for general reference and does not constitute legal advice. Consult your organization's legal or compliance team for specific obligations.

## 1. Per-Extension, Per-Version License Verification

Each extension or utility listed in the `pgextwin` catalog remains governed by its own upstream license—not a single umbrella license. `pgextwin` verifies license information **per extension and per release version** against primary upstream sources before inclusion.

## 2. Unknown or Contradictory Licenses (Not Included / HOLD)

When an upstream repository or release version has a missing, ambiguous, or contradictory license declaration (for example, conflicting license headers and metadata), `pgextwin` does **not** guess or assume a permissive license. Such entries are **excluded from distribution or placed on HOLD** until primary upstream evidence resolves the ambiguity.

## 3. What Users Should Verify Before Redistribution

If you redistribute verified `pgextwin` packages internally or as part of a downstream product:
1. Review the exact upstream license text bundled with each downloaded package and its dependencies.
2. Confirm whether the package carries permissive or copyleft obligations (such as preserving notices or providing corresponding source where required by the upstream license).
3. Keep the downloaded output folder verified with `pgextwin verify DIR` and do not strip bundled license or notice files.

See also: Attribution Guide (`{{WEBSITE_ATTRIBUTION_EN_URL}}`), Third-party Notices (`{{WEBSITE_THIRD_PARTY_NOTICES_EN_URL}}`), and Terms (`{{TERMS_URL}}`).
