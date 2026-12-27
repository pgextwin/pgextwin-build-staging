# Priority12 clean production inputs

Muse · 2026-12-27 · 0/12 production-ready. Audit only. No dispatch or merge.

Use the build-clean-candidate revision in manifest.json. Only extension and
pg_majors are workflow inputs. The other fields describe the expected Actions
artifact, existing #1310 dependencies and observed outcome. PG19 is outside this set.
No matching clean artifact was listed for any of the twelve keys. Diagnostic
producer evidence alone cannot establish a normal build and smoke result.

* pg_partman PG15–18 has four direct inputs with no listed prerequisites.
  #1207 comparison evidence does not establish clean production.
* pg_cron PG15–18 still needs the corresponding same-build NOTICE evidence
  described in #1314 for formal use.
* pgfr_record PG15–18 needs same-major cron and SDK evidence. The central
  driver and smoke script both stop on DEPENDENCY_RUNTIME_HOLD. The workflow
  has no provider input. See #1315.

Run from this directory with a clean checkout and a complete name list.

    gh api --paginate 'repos/pgextwin/build-clean-candidate/actions/artifacts?per_page=100' --jq '.artifacts[].name' > names.txt
    python3 test_offline.py /path/to/build-clean-candidate names.txt

A matching name invalidates this absence snapshot. Verify the same successful
normal run, smoke, package metadata, ZIP digest sidecar and validated SPDX SBOM
before crediting a slot. The test checks the supplied inventory and source text.
It does not authenticate the checkout or validate package contents.
