# Translation Guide

Workflow and quality guidelines for translating and maintaining 1:1 English and Japanese documentation in `pgextwin`.

## 1. Terminology Alignment

Before translating or updating a page, check the Glossary (`{{GLOSSARY_URL}}`) so core concepts use consistent wording across all guides:
- Keep technical terms paired clearly when helpful (for example, `Receipt` / 受領記録, `Signed Feed Proof` / 署名付きフィード証明, `Slot` / 枠).
- Never translate CLI flags, subcommands, or enum values.

## 2. Maintaining EN/JA Structural Parity

When proposing documentation changes via Pull Request (`{{CONTRIBUTING_URL}}`):
1. Update both the English and Japanese files together whenever possible.
2. Keep H1/H2 heading structure and numbered workflow steps aligned 1:1 between EN and JA.
3. Verify that CLI 1.0 contract statements—especially the non-invasive guarantee (download and verify only; no automatic install/upgrade/uninstall)—remain accurate in both languages.

## 3. Proposing New Translations or Fixes

Report translation typos or suggest improvements via GitHub Issues (`{{GITHUB_ISSUES_URL}}`) or GitHub Discussions (`{{GITHUB_DISCUSSIONS_URL}}`). Formal community localization platform tooling beyond GitHub PRs is currently TBD (`{{ADDITIONAL_LOCALES_STATUS}}`).
