# Print-Friendly & Offline PDF Documentation Usage Guide

Last updated: {{LAST_UPDATED_DATE}}

Operations teams working in secure data centers or air-gapped server rooms often print official documentation pages or save them as PDFs for change binders. This guide explains how to export `pgextwin` documentation cleanly without losing command flags or version context.

## Exporting Official Pages to PDF Cleanly

When using your browser's **Print → Save as PDF** feature on {{PUBLIC_WEBSITE_URL}}:

- **Include headers and footers**: Enable page URL and print date headers so reviewers can trace when the PDF snapshot was captured.
- **Check code block wrapping**: Inspect `pgextwin` command examples in Print Preview to verify long flags (`--origin`, `--pg`, `--arch`, `--category`, `--output`, `--json`) are not truncated at the right margin; switch to Landscape orientation if needed.
- **Record the Last Updated date**: Confirm the `Last updated:` line at the top of each printed guide matches the current page on {{PUBLIC_WEBSITE_URL}}.

## Pairing Printed Guides With Built-In CLI Help

Printed runbooks can go stale if a newer `pgextwin` release is adopted later. Always pair offline PDFs with the live built-in CLI help from your deployed binary:

```powershell
pgextwin --version
pgextwin list --help
pgextwin download --help
pgextwin verify --help
```

## Refreshing Offline Documentation Binders

Whenever you upgrade `pgextwin.exe` from {{DOWNLOAD_PAGE_URL}}, re-export updated PDF copies of your team's core guides and retire superseded printouts so operators never follow outdated procedures.

## Additional Resources

- Official website: {{PUBLIC_WEBSITE_URL}}
- Downloads: {{DOWNLOAD_PAGE_URL}}
- Support: {{SUPPORT_CHANNEL_URL}}
