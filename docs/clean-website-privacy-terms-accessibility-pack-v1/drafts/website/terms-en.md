# Terms of Use — pgextwin

[日本語](terms-ja.md)

> Draft for Phase B public cutover (`{{SITE}}en/terms/`). Effective Date: `{{EFFECTIVE_DATE}}`.

## 1. Unofficial Community Project
pgextwin (`pgextwin/build` and `pgextwin/catalog`) is an unofficial open-source project providing Windows x64 builds, a signed catalog, and a verification CLI for PostgreSQL 15–19 extensions. It is not affiliated with or endorsed by the PostgreSQL Global Development Group or upstream extension vendors.

## 2. Licensing & Third-Party Rights
- Original pgextwin tooling and documentation are licensed under the **PostgreSQL License**.
- Third-party extensions, bundled libraries, and upstream-derived patches remain subject to their respective upstream licenses and third-party notices included in each package.
- Users are solely responsible for reviewing and complying with all applicable third-party licenses before deployment.

## 3. Verification & No Warranty
All packages, scripts, and catalog entries are provided **"AS IS"** without warranty of any kind. Before deploying any archive into a PostgreSQL server, users should verify integrity using `pgextwin verify DIR` and validate compatibility in a non-production environment.

## 4. Non-Included Items & External Links
The catalog documents 29 reviewed non-included items with factual status and official upstream links for informational clarity only. pgextwin does not control or guarantee external sites or third-party binaries.
