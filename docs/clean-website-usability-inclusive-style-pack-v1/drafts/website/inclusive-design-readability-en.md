# Inclusive Design and Plain Language Guide

This guide establishes inclusive language, readability, and bilingual clarity standards for all public-facing **pgextwin** documentation.

## Plain Language and Readability Principles

- **Write direct, active sentences**: State what `pgextwin` does and does not do plainly. For example, explicitly state that `pgextwin verify DIR` checks the entire directory with no architecture filter and that `pgextwin` never modifies PostgreSQL.
- **Define technical terms before relying on them**: Introduce domain concepts such as `origin` (`central`, `external`, `standalone`), signed catalog feed, receipt, and `HOLD` clearly, and link to `{{GLOSSARY_GUIDE_URL}}`.
- **Avoid unnecessary idioms or assumptions**: Do not assume prior familiarity with Windows packaging internals, PowerShell quirks, or PostgreSQL build toolchains; avoid dismissive words such as "simply", "obviously", or "just".

## Inclusive Terminology Standards

- Use clear, neutral, and widely understood technical terms across both English and Japanese copy (for example, "allowlist" / "denylist", "primary" / "standby", and "placeholder" rather than outdated or exclusionary phrasing).
- Address readers neutrally without assuming gender, role seniority, or geographic location.
- Pair visual cues (such as status badges or color highlights) with explicit text labels so meaning never depends on color alone (see `{{ACCESSIBILITY_GUIDE_URL}}` for full accessibility commitments).

## Bilingual Respect and Multilingual Readiness

- Treat English and Japanese as first-class peer editions rather than treating one as a hasty afterthought (see `{{I18N_GUIDE_URL}}`).
- Keep command names, flags, and literal tokens (`--pg`, `--arch`, `--origin`, `--output`, `--json`, `HOLD`) identical across languages so users can cross-reference EN and JA guides effortlessly.
- Mark unconfirmed post-publication details explicitly as "to be confirmed" with tracked placeholders rather than guessing.

## Related Guides

- Accessibility statement: `{{ACCESSIBILITY_GUIDE_URL}}`
- Usability and information architecture: `{{USABILITY_NAVIGATION_GUIDE_URL}}`
- Documentation style and brand voice: `{{DOCUMENTATION_STYLE_GUIDE_URL}}`
- Internationalization and translation workflow: `{{I18N_GUIDE_URL}}`
