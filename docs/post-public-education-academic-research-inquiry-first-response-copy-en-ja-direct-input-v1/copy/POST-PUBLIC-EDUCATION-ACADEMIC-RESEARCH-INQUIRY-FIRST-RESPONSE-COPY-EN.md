# Post-Public Education / Academic / Research Inquiry First-Response Copy (EN)

> Status: Staging draft direct-input copy (placeholder tokens remain unpopulated until formal public release verification).

## EA-01: Initial Acknowledgment & Open-Source Classroom / Research Use

Thank you for contacting pgextwin regarding classroom instruction, university lab environments, or academic research use. Starting with GA release {{GA_ID}} (release date: {{RELEASE_DATE}}), pgextwin is publicly available free of charge under its published open-source licenses ({{PUBLIC_LICENSE_NOTICE_URL}}) alongside the catalog website ({{PUBLIC_CATALOG_SITE_URL}}), documentation ({{PUBLIC_DOCS_URL}}), and CLI ({{CLI_RELEASE_TAG}}). No separate academic license fee or institutional registration is required to use pgextwin in courses or research projects.

## EA-02: Classroom Lab & Multi-Machine Deployment Guidance

For computer labs, student workstations, or repeatable research benches on Windows, please review our Classroom & Lab deployment guide at {{PUBLIC_CLASSROOM_LAB_GUIDE_URL}} once published. We recommend pinning specific PostgreSQL major versions, extension versions, and CLI release tags ({{CLI_RELEASE_TAG}}), and verifying artifact signatures and checksums before imaging multiple classroom machines.

## EA-03: Citation, Attribution & Research Reproducibility Metadata

When referencing pgextwin in a syllabus, technical report, or academic paper, please record the GA release identifier ({{GA_ID}}), CLI release tag ({{CLI_RELEASE_TAG}}), catalog URL ({{PUBLIC_CATALOG_SITE_URL}}), and the exact upstream PostgreSQL extension versions used. Because pgextwin distributes Windows builds of upstream open-source extensions, please also credit and cite the respective upstream extension authors according to {{PUBLIC_LICENSE_NOTICE_URL}}.

## EA-04: Required Details Checklist for Academic / Classroom Inquiries

If you have a question about classroom setup, lab constraints, or reproducible research environments, please share in a public GitHub thread:

1. Target Windows edition, PostgreSQL major version, and whether lab machines have internet access or require offline staging.
2. Specific extensions and pgextwin release / CLI version ({{GA_ID}} / {{CLI_RELEASE_TAG}}) you plan to use.
3. Relevant sections of {{PUBLIC_CLASSROOM_LAB_GUIDE_URL}} or {{PUBLIC_DOCS_URL}} you have already reviewed.

Please avoid posting student personal information or internal university network credentials in public threads.

## EA-05: No Personal Email, Official GitHub Channels & Security Reporting Boundary

pgextwin does not publish or accept inquiries via personal email addresses. Please use our official GitHub channels so educators and researchers can share solutions openly:

- Academic, classroom & research usage Q&A: {{DISCUSSIONS_URL}}
- Build, CLI, and packaging technical issues: {{PUBLIC_BUILD_ISSUES_URL}}
- Classroom & Lab guide / License notices: {{PUBLIC_CLASSROOM_LAB_GUIDE_URL}} / {{PUBLIC_LICENSE_NOTICE_URL}}

If your evaluation uncovers a potential security vulnerability rather than a classroom or research usage question, please report it confidentially via GitHub Private Vulnerability Reporting at {{SECURITY_ADVISORY_URL}} (initial response target: within 7 days on a best-effort basis).

## EA-06: Support Scope, Student Question Boundary & Post-Release Availability

Maintainers answer factual pgextwin packaging and documentation questions in GitHub Discussions ({{DISCUSSIONS_URL}}) on a best-effort basis, but cannot provide individual coursework tutoring, custom grading environments, or formal institutional approval letters. Live links and published guidance apply starting on {{RELEASE_DATE}}.
