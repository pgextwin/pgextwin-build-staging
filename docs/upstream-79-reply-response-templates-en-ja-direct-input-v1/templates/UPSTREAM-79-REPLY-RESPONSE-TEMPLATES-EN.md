# Upstream Contact 79 Items — Reply Response Templates (EN)

- **Scope**: Polite, natural English reply templates (`RT-01` .. `RT-10`) for both **Permission-Request Track** (54 items: `watch 6` + `hold 48`) and **Contribution / Report Track** (25 items: `ready 24` + `defer 1`).
- **Authoritative References**: `#1418` (`460f6eca`), `#1420` (`2c2a36ab`), `#1505` (`32fe2122`), `#1515` (`bbdbee0a`).
- **Pre-Send Rule**: Never send automatically. Every reply must be reviewed and approved by the project owner, with all `null` placeholders replaced by verified facts and zero personal email addresses exposed (`mailto:` 0; route private security matters to GitHub Private Vulnerability Reporting and public questions to GitHub Discussions).
- **Progress**: Reply response templates direct input **`0/1 -> 1/1` ready**; upstream approval **`0/79`**, live send **`0/79`**, and live reply monitoring **`0/79`** remain unchanged.

---

### RT-01: Thank You & Acknowledgement
- **Applicable Track**: Both (Permission-Request / Contribution & Report)

Hi `{{UPSTREAM_MAINTAINER_NAME}}`,

Thank you very much for taking the time to reply regarding `{{EXTENSION_NAME}}` on `{{UPSTREAM_THREAD_URL}}`. We have reviewed your message carefully and will follow your guidance accordingly.

Please let us know if you have any additional preferences or questions at any time.

Best regards,
pgextwin maintainers

---

### RT-02: Permission Granted
- **Applicable Track**: Permission-Request

Hi `{{UPSTREAM_MAINTAINER_NAME}}`,

Thank you very much for granting permission to include Windows binary builds of `{{EXTENSION_NAME}}` in pgextwin. We truly appreciate your support and your work on the extension.

We will make sure all license and attribution notices (`{{LICENSE_OR_NOTICE_TEXT_REF}}`) are preserved accurately, and we will respect any future updates or requests from you.

Best regards,
pgextwin maintainers

---

### RT-03: Permission Declined (Respectful Closure)
- **Applicable Track**: Permission-Request

Hi `{{UPSTREAM_MAINTAINER_NAME}}`,

Thank you for getting back to us and sharing your decision clearly. We fully respect your preference and will not build or redistribute binaries for `{{EXTENSION_NAME}}`.

We have recorded this decision so we do not trouble you with duplicate requests in the future. Thank you again for your time and for maintaining `{{EXTENSION_NAME}}`.

Best regards,
pgextwin maintainers

---

### RT-04: Conditional Permission Confirmation
- **Applicable Track**: Permission-Request

Hi `{{UPSTREAM_MAINTAINER_NAME}}`,

Thank you for your reply and for outlining the conditions for `{{EXTENSION_NAME}}`. We understand and agree to follow the condition below:

- `{{UPSTREAM_CONDITION_SUMMARY}}`

Before proceeding, please let us know if we have captured your requirement accurately or if you would like any wording or attribution adjusted.

Best regards,
pgextwin maintainers

---

### RT-05: License & NOTICE Attribution Verification
- **Applicable Track**: Both

Hi `{{UPSTREAM_MAINTAINER_NAME}}`,

Thank you for checking on attribution for `{{EXTENSION_NAME}}`. We intend to include the license text and attribution notice referencing `{{LICENSE_OR_NOTICE_TEXT_REF}}` verbatim without altering any copyright headers.

If there is a preferred copyright line, trademark note, or upstream link you would like us to display alongside `{{LICENSE_OR_NOTICE_TEXT_REF}}`, we would be glad to update it.

Best regards,
pgextwin maintainers

---

### RT-06: Requesting Additional Information
- **Applicable Track**: Both

Hi `{{UPSTREAM_MAINTAINER_NAME}}`,

Thank you for your response on `{{EXTENSION_NAME}}`. To make sure we represent your project accurately and avoid any misunderstanding, could you briefly clarify the following point?

- `{{REQUESTED_DETAIL_SUMMARY}}`

There is no rush at all—we will hold any changes until we hear back from you.

Best regards,
pgextwin maintainers

---

### RT-07: Deferral / Later Follow-Up
- **Applicable Track**: Both

Hi `{{UPSTREAM_MAINTAINER_NAME}}`,

Thank you for letting us know. We completely understand that now may not be the right time to review `{{EXTENSION_NAME}}`.

We will keep this item on hold for now and refrain from sending reminders. If it is convenient, we can check in again around `{{FOLLOWUP_TARGET_DATE}}`, or simply wait until you reach out on `{{UPSTREAM_THREAD_URL}}`.

Best regards,
pgextwin maintainers

---

### RT-08: Polite Clarification / Correcting Misunderstanding
- **Applicable Track**: Both

Hi `{{UPSTREAM_MAINTAINER_NAME}}`,

Thank you for raising that concern regarding `{{EXTENSION_NAME}}`, and our apologies if our previous message was unclear. To clarify:

- pgextwin is an independent community effort providing Windows x64 binary builds and is not affiliated with or endorsed by the upstream project.
- Specific clarification: `{{REQUESTED_DETAIL_SUMMARY}}`

We want to make sure our description is completely accurate and respectful of your project. Please let us know if anything should be revised or removed.

Best regards,
pgextwin maintainers

---

### RT-09: Accepting Non-Inclusion / Removal Request
- **Applicable Track**: Both

Hi `{{UPSTREAM_MAINTAINER_NAME}}`,

Thank you for letting us know your preference regarding `{{EXTENSION_NAME}}`. We completely respect your decision and will keep `{{EXTENSION_NAME}}` excluded from pgextwin binary distribution.

If we list non-included extensions publicly for user transparency, we will only link to your official upstream repository without redistributing any binaries—or remove the entry entirely if you prefer. Please let us know what works best for you.

Best regards,
pgextwin maintainers

---

### RT-10: Post-Launch Update Notification
- **Applicable Track**: Both

Hi `{{UPSTREAM_MAINTAINER_NAME}}`,

As a brief follow-up to `{{UPSTREAM_THREAD_URL}}`, we wanted to let you know that the update for `{{EXTENSION_NAME}}` (`{{PUBLIC_RELEASE_VERSION}}`) was published on `{{PUBLIC_RELEASE_DATE}}` at:

- `{{PUBLIC_CATALOG_PAGE_URL}}`

If you notice anything that should be corrected—such as attribution, links, or compatibility notes—please reply here or open a thread in our GitHub Discussions and we will address it promptly.

Best regards,
pgextwin maintainers

---

## Unconfirmed `null` Tokens Maintained in These Templates (10 Items)

| Token | Value | Resolution Condition |
| --- | --- | --- |
| `{{UPSTREAM_MAINTAINER_NAME}}` | `null` | Confirmed public GitHub handle or maintainer name on the live thread. |
| `{{EXTENSION_NAME}}` | `null` | Exact PostgreSQL extension name from the approved 79-item ledger. |
| `{{UPSTREAM_THREAD_URL}}` | `null` | Confirmed public URL of the active upstream Issue/Discussion/PR. |
| `{{UPSTREAM_CONDITION_SUMMARY}}` | `null` | Exact condition stated verbatim by the upstream maintainer. |
| `{{LICENSE_OR_NOTICE_TEXT_REF}}` | `null` | Exact license identifier or NOTICE file reference verified in the repo. |
| `{{REQUESTED_DETAIL_SUMMARY}}` | `null` | Specific technical or policy detail requested for confirmation. |
| `{{FOLLOWUP_TARGET_DATE}}` | `null` | Owner-approved target date for revisiting a deferred item (YYYY-MM-DD). |
| `{{PUBLIC_CATALOG_PAGE_URL}}` | `null` | Live anonymous HTTP 200 URL of the published catalog or non-included page. |
| `{{PUBLIC_RELEASE_VERSION}}` | `null` | Confirmed published version string after formal release. |
| `{{PUBLIC_RELEASE_DATE}}` | `null` | Confirmed official public launch or update date (YYYY-MM-DD). |
