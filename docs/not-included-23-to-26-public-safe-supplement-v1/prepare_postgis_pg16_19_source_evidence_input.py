#!/usr/bin/env python3
"""Join the four PostGIS 3.7.0 bundle inputs to their actual historical source observations."""
import argparse
import json
from pathlib import Path

import prepare_shared_external_source_evidence as shared
import prepare_postgis_pg15_source_evidence_input as previous

OBSERVATION = Path(__file__).with_name("postgis-pg16-19-source-evidence.public.json")


def prepare(repo, ledger, projection, renderer, old_catalog):
    return shared.bind(previous.prepare(repo, ledger, projection, renderer, old_catalog),
                       json.loads(OBSERVATION.read_text(encoding="utf-8")))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("candidate-repo", "central-ledger", "projection", "renderer", "old-catalog"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    print(json.dumps(prepare(a.candidate_repo, a.central_ledger, a.projection, a.renderer, a.old_catalog),
                     ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

