#!/usr/bin/env python3
"""Join the pg_jis public fixed source and all eight retained notice pins to five external inputs."""
import argparse
import json
from pathlib import Path

import prepare_pg_show_plans_source_evidence_input as previous

OBSERVATION = Path(__file__).with_name("pg-jis-source-evidence.public.json")


def prepare(repo, ledger, projection, renderer, old_catalog):
    return previous.previous.shared.bind(previous.prepare(repo, ledger, projection, renderer, old_catalog),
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

