# Third-Party NOTICE Draft v2 (Verbatim Public Records Only — Extensions + Host-Only SDK Core)

> Builds on PR #682 by adding verbatim public SPDX verification (`pg_cron`, `set_user`), upstream/delta manifest provenance (17 NOTICE-83 extensions), and host-only PostgreSQL SDK archive & core PostgreSQL License metadata (`sdk:15`–`sdk:18`).
> Zero fabrication, zero placeholders. All remaining static/runtime gaps are separated with reasons in `remaining-gaps-v2.json`.

## Extension Components (21)

### h3
- Roles: `notice-83`
- Upstream repo: `zachasme/h3-pg` (GitHub API SPDX: `Apache-2.0`)
- Verified public SPDX: `Apache-2.0` (catalog label: `Apache-2.0`)
- NOTICE requirement: `REQUIRED_BASE_AND_DELTA_NOTICES`
- Base attributions (`origin/main`):
  - `Copyright 2017-2021 Uber Technologies, Inc.`

### http
- Roles: `notice-83`
- Upstream repo: `pramsey/pgsql-http` (GitHub API SPDX: `MIT`)
- Verified public SPDX: `MIT` (catalog label: `MIT`)
- NOTICE requirement: `REQUIRED_NOTICE_83_DELTA_FILES`
- Base attributions (`origin/main`):
  - `Copyright (C) 2025 Paul Ramsey <pramsey@cleverelephant.ca>`
  - `COPYRIGHT AND PERMISSION NOTICE`
  - `Copyright (c) 1996 - 2026, Daniel Stenberg, <daniel@haxx.se>, and many`
- NOTICE-83 delta attributions (PR #601 pinned sources):
  - `Copyright (C) 1996-2022  Internet Software Consortium.`
  - `Copyright (c) Internet Software Consortium.`

### hypopg
- Roles: `notice-83`
- Upstream repo: `HypoPG/hypopg` (GitHub API SPDX: `NOASSERTION`)
- Verified public SPDX: `PostgreSQL` (catalog label: `PostgreSQL`)
- NOTICE requirement: `REQUIRED_NOTICE_83_DELTA_FILES`
- Base attributions (`origin/main`):
  - `Portions Copyright (c) 2015-2026, PostgreSQL GLobal Development Group`
  - `Portions Copyright (c) 1994, The Regents of the University of California`
- NOTICE-83 delta attributions (PR #601 pinned sources):
  - `Copyright (C) 2015-2026: Julien Rouhaud`
  - `Copyright (c) 2008-2026, PostgreSQL Global Development Group`

### odbc_fdw
- Roles: `notice-83`
- Upstream repo: `CartoDB/odbc_fdw` (GitHub API SPDX: `NOASSERTION`)
- Verified public SPDX: `PostgreSQL` (catalog label: `PostgreSQL`)
- NOTICE requirement: `REQUIRED_NOTICE_83_DELTA_FILES`
- Base attributions (`origin/main`):
  - `Copyright (c) 2011, The PostgreSQL Global Development Group`
  - `Copyright (c) 2016, CARTO`
- NOTICE-83 delta attributions (PR #601 pinned sources):
  - `Copyright (c) 2011, PostgreSQL Global Development Group`
  - `Copyright (c) 2011 - 2016, Geoff Montee`
  - `Portions Copyright (c) 1996-2016, The PostgreSQL Global Development Group`
  - `Portions Copyright (c) 1994, The Regents of the University of California`

### orafce
- Roles: `notice-83`
- Upstream repo: `orafce/orafce` (GitHub API SPDX: `NOASSERTION`)
- Verified public SPDX: `0BSD` (catalog label: `0BSD`)
- NOTICE requirement: `REQUIRED_NOTICE_83_DELTA_FILES`
- Base attributions (`origin/main`):
  - `Copyright (C) 2008-2026 by Pavel Stehule <pavel.stehule@gmail.com>`
- NOTICE-83 delta attributions (PR #601 pinned sources):
  - `Copyright (C) 1984, 1989-1990, 2000-2015, 2018-2021 Free Software Foundation,`
  - `Copyright (C) 2007 Free Software Foundation, Inc. <https://fsf.org/>`
  - `"Copyright" also means copyright-like laws that apply to other kinds of`
  - `"The Program" refers to any copyrightable work licensed under this`
  - `in a fashion requiring copyright permission, other than the making of an`
  - `feature that (1) displays an appropriate copyright notice, and (2)`
  - `copyright on the Program, and are irrevocable provided the stated`
  - `not control copyright.  Those thus making or running the covered works`
  - `your copyrighted material outside their relationship with you.`
  - `11 of the WIPO copyright treaty adopted on 20 December 1996, or`
  - `appropriately publish on each copy an appropriate copyright notice;`
  - `"aggregate" if the compilation and its resulting copyright are not`
  - `for which you have or can give appropriate copyright permission.`
  - `finally terminates your license, and (b) permanently, if the copyright`
  - `modify any covered work.  These actions infringe copyright if you do`
  - `APPLICABLE LAW.  EXCEPT WHEN OTHERWISE STATED IN WRITING THE COPYRIGHT`
  - `Copyright (C) <year>  <name of author>`
  - `<program>  Copyright (C) <year>  <name of author>`

### pg_cron
- Roles: `bridge-provider, notice-83`
- Upstream repo: `citusdata/pg_cron` (GitHub API SPDX: `PostgreSQL`)
- Verified public SPDX: `PostgreSQL` (catalog label: `PostgreSQL-style`)
- NOTICE requirement: `REQUIRED_NOTICE_83_DELTA_FILES`
- Base attributions (`origin/main`):
  - `Copyright (c) 2015, Citus Data`
- NOTICE-83 delta attributions (PR #601 pinned sources):
  - `Copyright 1988,1990,1993,1994 by Paul Vixie`
  - `Copyright (c) 1989 The Regents of the University of California.`
  - `"credit": "The packaged software incorporates bitstring code developed by the University of California, Berkeley. No endorsement is implied.",`

### pg_hint_plan
- Roles: `notice-83`
- Upstream repo: `ossc-db/pg_hint_plan` (GitHub API SPDX: `NOASSERTION`)
- Verified public SPDX: `none (compound; catalog: `BSD-style and PostgreSQL-derived notices`)` (catalog label: `BSD-style and PostgreSQL-derived notices`)
- NOTICE requirement: `REQUIRED_NOTICE_83_DELTA_FILES`
- Base attributions (`origin/main`):
  - `Copyright (c) 2012-2026, NIPPON TELEGRAPH AND TELEPHONE CORPORATION`
  - `Redistributions in binary form must reproduce the above copyright`
  - `Portions Copyright (c) 1996-2026, PostgreSQL Global Development Group`
  - `Portions Copyright (c) 1994, The Regents of the University of California`
- NOTICE-83 delta attributions (PR #601 pinned sources):
  - `Flex carries the copyright used for BSD software, slightly modified`
  - `Copyright (c) 2001, 2002, 2003, 2004, 2005, 2006, 2007 The Flex Project.`
  - `Copyright (c) 1990, 1997 The Regents of the University of California.`
  - `1. Redistributions of source code must retain the above copyright`
  - `2. Redistributions in binary form must reproduce the above copyright`
  - `Note that the "flex.skl" scanner skeleton carries no copyright notice.`
  - `for them, you are not even bound by the above copyright.`

### pg_partman
- Roles: `bridge-provider`
- Upstream repo: `pgpartman/pg_partman` (GitHub API SPDX: `NOASSERTION`)
- Verified public SPDX: `PostgreSQL` (catalog label: `PostgreSQL`)
- NOTICE requirement: `BASE_LICENSE_COPYRIGHT_RETENTION_ONLY`
- Base attributions (`origin/main`):
  - `Copyright (c) 2025-2026 Snowflake, Inc.`
  - `Copyright (c) 2018-2025 Crunchy Data Solutions, Inc.`
  - `Copyright (c) 2017 OmniTI, Inc.`

### pg_show_plans
- Roles: `notice-83`
- Upstream repo: `cybertec-postgresql/pg_show_plans` (GitHub API SPDX: `NOASSERTION`)
- Verified public SPDX: `PostgreSQL` (catalog label: `PostgreSQL`)
- NOTICE requirement: `REQUIRED_NOTICE_83_DELTA_FILES`
- Base attributions (`origin/main`):
  - `Copyright (c) 2019-2024, CYBERTEC PostgreSQL International GmbH`
- NOTICE-83 delta attributions (PR #601 pinned sources):
  - `Portions Copyright (c) 1996-2022, PostgreSQL Global Development Group`
  - `Portions Copyright (c) 1994, The Regents of the University of California`
  - `Copyright (c) 2008-2022, PostgreSQL Global Development Group`
  - `Copyright (c) 2019-2023, CYBERTEC PostgreSQL International GmbH`

### pg_squeeze
- Roles: `notice-83`
- Upstream repo: `Cybertec-PostgreSQL/pg_squeeze` (GitHub API SPDX: `NOASSERTION`)
- Verified public SPDX: `PostgreSQL` (catalog label: `PostgreSQL`)
- NOTICE requirement: `REQUIRED_NOTICE_83_DELTA_FILES`
- Base attributions (`origin/main`):
  - `Copyright (c) 2016-2023, CYBERTEC PostgreSQL International GmbH`
- NOTICE-83 delta attributions (PR #601 pinned sources):
  - `Copyright (c) 2016-2024, CYBERTEC PostgreSQL International GmbH`
  - `Copyright (c) 2014-2026, PostgreSQL Global Development Group`
  - `Copyright (c) 2016-2026, CYBERTEC PostgreSQL International GmbH`
  - `Copyright (c) 2014-2023, PostgreSQL Global Development Group`

### pg_stat_monitor
- Roles: `notice-83`
- Upstream repo: `percona/pg_stat_monitor` (GitHub API SPDX: `NOASSERTION`)
- Verified public SPDX: `PostgreSQL` (catalog label: `PostgreSQL`)
- NOTICE requirement: `REQUIRED_NOTICE_83_DELTA_FILES`
- Base attributions (`origin/main`):
  - `Portions Copyright © 2018-2020, Percona LLC and/or its affiliates`
  - `Portions Copyright (c) 1996-2020, PostgreSQL Global Development Group`
  - `Portions Copyright (c) 1994, The Regents of the University of California`
- NOTICE-83 delta attributions (PR #601 pinned sources):
  - `Portions Copyright © 2018-2025, Percona LLC and/or its affiliates`
  - `Portions Copyright (c) 1996-2025, PostgreSQL Global Development Group`
  - `Portions Copyright (c) 1994, The Regents of the University of California`

### pg_tle
- Roles: `notice-83`
- Upstream repo: `aws/pg_tle` (GitHub API SPDX: `Apache-2.0`)
- Verified public SPDX: `Apache-2.0` (catalog label: `Apache-2.0`)
- NOTICE requirement: `REQUIRED_BASE_AND_DELTA_NOTICES`
- Base attributions (`origin/main`):
  - `Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.`
- NOTICE-83 delta attributions (PR #601 pinned sources):
  - `Portions Copyright (c) 1996-2022, PostgreSQL Global Development Group`
  - `Portions Copyright (c) 1994, The Regents of the University of California`
  - `Portions Copyright (c) 1994, Regents of the University of California`
  - `Modifications Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.`
  - `Copyright (c) 2000-2022, PostgreSQL Global Development Group`
  - `Flex carries the copyright used for BSD software, slightly modified`
  - `Copyright (c) 2001, 2002, 2003, 2004, 2005, 2006, 2007 The Flex Project.`
  - `Copyright (c) 1990, 1997 The Regents of the University of California.`
  - `1. Redistributions of source code must retain the above copyright`
  - `2. Redistributions in binary form must reproduce the above copyright`
  - `Note that the "flex.skl" scanner skeleton carries no copyright notice.`
  - `for them, you are not even bound by the above copyright.`

### pgfr_analyze
- Roles: `bridge-consumer`
- Upstream repo: `neptunestation-com/pg_flight_recorder` (GitHub API SPDX: `Apache-2.0`)
- Verified public SPDX: `Apache-2.0` (catalog label: `Apache-2.0`)
- NOTICE requirement: `REQUIRED_BASE_NOTICE_FILE`
- Base attributions (`origin/main`):
  - `Copyright 2026 David A. Ventimiglia`

### pgfr_record
- Roles: `bridge-provider, bridge-consumer`
- Upstream repo: `neptunestation-com/pg_flight_recorder` (GitHub API SPDX: `Apache-2.0`)
- Verified public SPDX: `Apache-2.0` (catalog label: `Apache-2.0`)
- NOTICE requirement: `REQUIRED_BASE_NOTICE_FILE`
- Base attributions (`origin/main`):
  - `Copyright 2026 David A. Ventimiglia`

### pglogical
- Roles: `notice-83`
- Upstream repo: `2ndQuadrant/pglogical` (GitHub API SPDX: `NOASSERTION`)
- Verified public SPDX: `PostgreSQL` (catalog label: `PostgreSQL`)
- NOTICE requirement: `REQUIRED_BASE_AND_DELTA_NOTICES`
- Base attributions (`origin/main`):
  - `Portions Copyright (c) 1996-2018, PostgreSQL Global Development Group`
  - `Portions Copyright (c) 1994, The Regents of the University of California`
  - `Portions Copyright (c) 1996-2026, PostgreSQL Global Development Group`
  - `Portions Copyright (c) 1987, 1993, 1994`
  - `Portions Copyright (c) 2003`
  - `1. Redistributions of source code must retain the above copyright`
  - `2. Redistributions in binary form must reproduce the above copyright`
- NOTICE-83 delta attributions (PR #601 pinned sources):
  - `pglogical copyright is donated to PostgreSQL Global Development Group`

### pgmq
- Roles: `notice-83`
- Upstream repo: `pgmq/pgmq` (GitHub API SPDX: `PostgreSQL`)
- Verified public SPDX: `PostgreSQL` (catalog label: `PostgreSQL`)
- NOTICE requirement: `REQUIRED_NOTICE_83_DELTA_FILES`
- Base attributions (`origin/main`):
  - `Copyright (c) 2023, Tembo`

### pgq
- Roles: `notice-83`
- Upstream repo: `pgq/pgq` (GitHub API SPDX: `ISC`)
- Verified public SPDX: `ISC` (catalog label: `ISC`)
- NOTICE requirement: `REQUIRED_NOTICE_83_DELTA_FILES`
- Base attributions (`origin/main`):
  - `Copyright (c) 2007 Marko Kreen, Skype Technologies OÜ`
- NOTICE-83 delta attributions (PR #601 pinned sources):
  - `Copyright (c) 2016 Marko Kreen`
  - `Copyright (c) 2007 Marko Kreen, Skype Technologies OÜ`
  - `Copyright (c) 2003-2006, PostgreSQL Global Development Group`

### pldebugger
- Roles: `notice-83`
- Upstream repo: `EnterpriseDB/pldebugger` (GitHub API SPDX: `NONE`)
- Verified public SPDX: `Artistic-2.0` (catalog label: `Artistic-2.0`)
- NOTICE requirement: `REQUIRED_BASE_AND_DELTA_NOTICES`
- Base attributions (`origin/main`):
  - `Copyright (c) 2000-2006, The Perl Foundation.`
  - `(c) allow anyone who receives a copy of the Modified Version to make the Source form of the Modified Version available to others under`
  - `Copyright (c) 2004-2024 EnterpriseDB Corporation. All Rights Reserved.`

### roaringbitmap
- Roles: `notice-83`
- Upstream repo: `ChenHuajun/pg_roaringbitmap` (GitHub API SPDX: `Apache-2.0`)
- Verified public SPDX: `Apache-2.0` (catalog label: `Apache-2.0`)
- NOTICE requirement: `REQUIRED_NOTICE_83_DELTA_FILES`
- NOTICE-83 delta attributions (PR #601 pinned sources):
  - `Copyright 2016-2022 The CRoaring authors`
  - `Copyright (c) 2016-     Facebook, Inc            (Adam Paszke)`
  - `Copyright (c) 2014-     Facebook, Inc            (Soumith Chintala)`
  - `Copyright (c) 2011-2014 Idiap Research Institute (Ronan Collobert)`
  - `Copyright (c) 2012-2014 Deepmind Technologies    (Koray Kavukcuoglu)`
  - `Copyright (c) 2011-2012 NEC Laboratories America (Koray Kavukcuoglu)`
  - `Copyright (c) 2011-2013 NYU                      (Clement Farabet)`
  - `Copyright (c) 2006-2010 NEC Laboratories America (Ronan Collobert, Leon Bottou,`
  - `Iain Melvin, Jason Weston) Copyright (c) 2006      Idiap Research Institute`
  - `(Samy Bengio) Copyright (c) 2001-2004 Idiap Research Institute (Ronan Collobert,`
  - `1. Redistributions of source code must retain the above copyright`
  - `2. Redistributions in binary form must reproduce the above copyright`

### set_user
- Roles: `notice-83`
- Upstream repo: `pgaudit/set_user` (GitHub API SPDX: `NOASSERTION`)
- Verified public SPDX: `PostgreSQL` (catalog label: `PostgreSQL License`)
- NOTICE requirement: `REQUIRED_NOTICE_83_DELTA_FILES`
- Base attributions (`origin/main`):
  - `Copyright 2015-2025 Crunchy Data Solutions, Inc.`
- NOTICE-83 delta attributions (PR #601 pinned sources):
  - `Portions Copyright (c) 1996-2022, PostgreSQL Global Development Group`
  - `Portions Copyright (c) 1994, The Regents of the University of California`
  - `Copyright (c) 2010-2022, PostgreSQL Global Development Group`
  - `Copyright (c) 2010 Damien Miller.  All rights reserved.`

### timeseries
- Roles: `bridge-consumer`
- Upstream repo: `ChuckHend/pg_timeseries` (GitHub API SPDX: `PostgreSQL`)
- Verified public SPDX: `PostgreSQL` (catalog label: `PostgreSQL`)
- NOTICE requirement: `BASE_LICENSE_COPYRIGHT_RETENTION_ONLY`
- Base attributions (`origin/main`):
  - `Copyright (c) 2024, Tembo`

## Host-Only Selected PostgreSQL SDKs (4 — Not Redistributed)

### sdk:15 (`postgresql-15.20-4-windows-x64-binaries.zip`)
- Redistribution status: `HOST_ONLY_NOT_REDISTRIBUTED`
- Version: `15.20` | Bytes: `376090444` | SHA-256: `7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911`
- Official origin: `https://get.enterprisedb.com/postgresql/postgresql-15.20-4-windows-x64-binaries.zip`
- PostgreSQL core license: `PostgreSQL`
- PostgreSQL core copyright (`origin/main:extensions/pglogical/licenses/POSTGRESQL-COPYRIGHT`):
  - `Portions Copyright (c) 1996-2026, PostgreSQL Global Development Group`
  - `Portions Copyright (c) 1994, The Regents of the University of California`

### sdk:16 (`postgresql-16.16-4-windows-x64-binaries.zip`)
- Redistribution status: `HOST_ONLY_NOT_REDISTRIBUTED`
- Version: `16.16` | Bytes: `378074150` | SHA-256: `0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96`
- Official origin: `https://get.enterprisedb.com/postgresql/postgresql-16.16-4-windows-x64-binaries.zip`
- PostgreSQL core license: `PostgreSQL`
- PostgreSQL core copyright (`origin/main:extensions/pglogical/licenses/POSTGRESQL-COPYRIGHT`):
  - `Portions Copyright (c) 1996-2026, PostgreSQL Global Development Group`
  - `Portions Copyright (c) 1994, The Regents of the University of California`

### sdk:17 (`postgresql-17.12-4-windows-x64-binaries.zip`)
- Redistribution status: `HOST_ONLY_NOT_REDISTRIBUTED`
- Version: `17.12` | Bytes: `386261230` | SHA-256: `a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08`
- Official origin: `https://get.enterprisedb.com/postgresql/postgresql-17.12-4-windows-x64-binaries.zip`
- PostgreSQL core license: `PostgreSQL`
- PostgreSQL core copyright (`origin/main:extensions/pglogical/licenses/POSTGRESQL-COPYRIGHT`):
  - `Portions Copyright (c) 1996-2026, PostgreSQL Global Development Group`
  - `Portions Copyright (c) 1994, The Regents of the University of California`

### sdk:18 (`postgresql-18.7-4-windows-x64-binaries.zip`)
- Redistribution status: `HOST_ONLY_NOT_REDISTRIBUTED`
- Version: `18.7` | Bytes: `389514203` | SHA-256: `c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347`
- Official origin: `https://get.enterprisedb.com/postgresql/postgresql-18.7-4-windows-x64-binaries.zip`
- PostgreSQL core license: `PostgreSQL`
- PostgreSQL core copyright (`origin/main:extensions/pglogical/licenses/POSTGRESQL-COPYRIGHT`):
  - `Portions Copyright (c) 1996-2026, PostgreSQL Global Development Group`
  - `Portions Copyright (c) 1994, The Regents of the University of California`

