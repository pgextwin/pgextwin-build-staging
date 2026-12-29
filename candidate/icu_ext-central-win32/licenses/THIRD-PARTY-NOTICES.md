Third-party notices for the icu_ext 1.11.0 Windows x64 candidate

1. icu_ext (dverite/icu_ext v1.11.0, commit 707adfc7b96cac212f37bc30aea655df22a66c6f)
   Copyright (c) 2018-2025, Daniel Verite. PostgreSQL License; the
   verbatim text is in LICENSE.md at the ZIP root and in
   licenses/LICENSE.md in the staging repository.

2. ICU (International Components for Unicode) 77.1
   NOT redistributed in this ZIP. icu_ext.dll links icuuc77.dll
   and icuin77.dll by name and uses the copies bundled with the
   PostgreSQL Windows installation (bin directory) at runtime, i.e.
   the same ICU the PostgreSQL server itself uses. ICU 77.1
   headers and import libraries from the official ICU4C Win64 MSVC2022
   release archive (unicode-org/icu) were used at build
   time only.
   Copyright and permission notice: Unicode License v3,
   Copyright (c) 2016-2025 Unicode, Inc. The verbatim license text
   from the ICU4C 77.1 archive is in licenses/ICU-LICENSE.txt
   in the staging repository and is reproduced in the candidate ZIP
   as ICU-LICENSE.txt, satisfying the condition that the copyright
   and permission notice appear with copies or in associated
   documentation.