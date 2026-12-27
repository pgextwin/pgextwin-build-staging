# Accessibility Statement — pgextwin Catalog Website & CLI

- Language: English | [日本語](accessibility-ja.md)
- Status: Pre-application polished draft (Phase B `0/2` — not yet published; final website URL and slug undetermined, placeholder `{{SITE_BASE_URL}}`)
- Source Draft: `pgextwin/pgextwin-build-staging` PR `#1322` (`docs/clean-website-privacy-terms-accessibility-pack-v1/drafts/website/accessibility-en.md`)

## 1. Our Commitment

pgextwin aims to keep its bilingual (English and Japanese) Catalog Website and command-line documentation readable, lightweight, and accessible to developers and operators using assistive technologies, keyboard-only navigation, screen readers, and terminal tools.

## 2. Website Accessibility Design Practices

- **Semantic HTML**: Clear heading hierarchy (`h1`–`h3`), structural landmarks, and explicit document language attributes (`lang="en"` and `lang="ja"`).
- **Keyboard & Screen-Reader Friendly**: Static HTML without mandatory client-side JavaScript traps, descriptive link text, and clearly structured tables and code blocks.
- **Visual Clarity**: High-contrast text and responsive layouts that remain legible when zoomed in modern desktop and mobile browsers.

## 3. CLI Readability & Machine-Readable Output

Under the verified CLI 1.0 contract (`pgextwin.catalog.feed/v1`), `pgextwin list`, `pgextwin download`, and `pgextwin verify` provide plain-text terminal output as well as structured `--json` output, along with `pgextwin --version` and `pgextwin COMMAND --help`, so users relying on screen readers, braille displays, or custom terminal formatters can inspect results reliably without color-only indicators.

## 4. Conformance Note

The static website is designed with widely recognized web accessibility guidelines (such as WCAG 2.1 Level AA principles) in mind. **No third-party formal conformance audit, certification, or completed VPAT/ACR is claimed** prior to or at Phase B publication.

## 5. Feedback & Related Documents

If you encounter an accessibility barrier on `{{SITE_BASE_URL}}` or in CLI output, please report it via `{{CATALOG_ISSUES_URL}}` (using the templates in `issue-templates-en.md`) or `{{ACCESSIBILITY_CONTACT_EMAIL}}` (undetermined prior to Phase B) with the page path or CLI command and your browser, terminal, or assistive-technology details.

- Bilingual pair: [アクセシビリティ声明 (JA)](accessibility-ja.md)
- Companion policy documents: [Privacy Policy](privacy-en.md) | [Terms of Use](terms-en.md)
- Related required documentation: `docs-hub-en.md` (Docs Hub) | `SUPPORT.md` | `CODE_OF_CONDUCT.md` | `issue-templates-en.md` | `website-copy-en.md`
