#!/usr/bin/env python3
"""Fixture-only observation of the existing pack_envelope CLI file boundary.
No actual feed, signature, key, registry, release, network, or publication.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

PINS = {
    "compile_feed.py": "6d7e457fe3f1337b6bf532dfbdc0ba6871f2ea9ca092ab1ec687dc192930eb20",
    "pack_envelope.py": "a93cb030eb58e11429a94603fd2887670479bcf42f35441c80813ac42d19fe1e",
    "test_contract.py": "69256015ea6a55eb1e2d2455f09e3825f4af6df5095e0d567e3ea0c463f89117",
}
MARKER = b"BOUND_BYTES_ONLY independent_signature_verification_required=true"


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def source_bytes(source: Path) -> dict[str, bytes]:
    originals = {name: (source / name).read_bytes() for name in PINS}
    assert {name: digest(raw) for name, raw in originals.items()} == PINS, "unreviewed source preimage"
    return originals


def run(source: Path):
    originals = source_bytes(source)
    with tempfile.TemporaryDirectory(prefix="pgextwin-envelope-cli-fixture-") as temp:
        scratch = Path(temp)
        copied = scratch / "source"
        copied.mkdir()
        for name, data in originals.items():
            (copied / name).write_bytes(data)

        # These exact existing fixture functions build the synthetic payload
        # (repository IDs 101/102, synthetic assets); no production feed read.
        sys.path.insert(0, str(copied))
        import compile_feed as compiler
        import test_contract as fixtures
        assert Path(compiler.__file__).resolve() == (copied / "compile_feed.py").resolve()
        assert Path(fixtures.__file__).resolve() == (copied / "test_contract.py").resolve()
        feed = fixtures.compile_sample(fixtures.fixture())
        assert feed["catalogRepositoryId"] == 101 and feed["buildRepositoryId"] == 102
        assert not any(feed[k] for k in ("extensionSignatureVerified", "publicationAuthorized", "installAuthorized"))
        raw = compiler.canonical(feed)

        def dummy_bundle(payload):
            statement = {"_type": "https://in-toto.io/Statement/v1",
                         "predicateType": "https://slsa.dev/provenance/v1",
                         "subject": [{"name": "catalog-latest.json",
                                      "digest": {"sha256": digest(payload)}}]}
            # Same deliberately invalid structural marker as existing tests.
            # Never create a real cryptographic signature, certificate or key.
            return {"mediaType": "application/vnd.dev.sigstore.bundle.v0.3+json",
                    "verificationMaterial": {},
                    "dsseEnvelope": {"payloadType": "application/vnd.in-toto+json",
                                     "signatures": [{"sig": "INVALID"}],
                                     "payload": base64.b64encode(compiler.canonical(statement)).decode("ascii")}}

        original_feed = scratch / "fixture-a.json"
        original_bundle = scratch / "fixture-a-bundle.json"
        second_feed = scratch / "fixture-b.json"
        second_bundle = scratch / "fixture-b-bundle.json"
        # Distinct, valid JSON serialization with an independently bound fake
        # subject: useful to make an output replacement visibly different.
        alternate = raw + b" "
        inputs = {original_feed: raw, original_bundle: compiler.canonical(dummy_bundle(raw)),
                  second_feed: alternate, second_bundle: compiler.canonical(dummy_bundle(alternate))}
        for path, data in inputs.items():
            path.write_bytes(data)

        def command(feed_path, bundle_path, output):
            return [sys.executable, "-B", str(copied / "pack_envelope.py"),
                    "--feed", str(feed_path), "--bundle", str(bundle_path), "--output", str(output)]

        def invoke(feed_path, bundle_path, output):
            return subprocess.run(command(feed_path, bundle_path, output), cwd=scratch,
                                  capture_output=True, timeout=15)

        def success(result):
            return result.returncode == 0 and result.stdout.strip() == MARKER and not result.stderr

        def denied(result):
            # The old CLI may contain a local path in the denial. Never emit it.
            return result.returncode == 2 and not result.stdout and result.stderr.startswith(b"DENY ")

        def check_output(path, payload, bundle):
            wrapped = path.read_bytes()
            expected = compiler.canonical({
                "schemaVersion": "pgextwin.catalog.envelope/v1",
                "feedBytesBase64": base64.b64encode(payload).decode("ascii"), "bundle": bundle})
            assert wrapped == expected, "wrong envelope bytes"
            unwrapped = json.loads(wrapped)
            assert base64.b64decode(unwrapped["feedBytesBase64"], validate=True) == payload
            assert unwrapped["bundle"] == bundle
            return wrapped

        checks = {}
        out = scratch / "fixture-output.json"
        good = invoke(original_feed, original_bundle, out)
        assert success(good) and out.is_file(), "exclusive create did not report bytes-only success"
        first = check_output(out, raw, dummy_bundle(raw))
        checks["exclusive_create_and_exact_bytes_only_marker"] = True

        collision = invoke(second_feed, second_bundle, out)
        assert denied(collision) and out.read_bytes() == first, "existing output changed or did not fail"
        checks["existing_output_refused_and_unchanged"] = True

        invalid_output = scratch / "fixture-invalid-output.json"
        mismatch = invoke(second_feed, original_bundle, invalid_output)
        assert denied(mismatch) and not invalid_output.exists(), "mismatch created output"
        assert b"statement does not name and SHA-256 bind the exact feed bytes" in mismatch.stderr
        checks["mismatched_subject_denied_without_output"] = True

        # Two fixture-only producers target one fresh name. Exactly one may
        # create it; read only after both processes have exited.
        racing = scratch / "fixture-contended-output.json"
        argv = [command(original_feed, original_bundle, racing),
                command(second_feed, second_bundle, racing)]
        children = []
        results = []
        try:
            for a in argv:
                children.append(subprocess.Popen(a, cwd=scratch, stdout=subprocess.PIPE, stderr=subprocess.PIPE))
            for proc in children:
                so, se = proc.communicate(timeout=15)
                results.append(subprocess.CompletedProcess(proc.args, proc.returncode, so, se))
        finally:
            for proc in children:
                if proc.poll() is None:
                    proc.kill()
                    proc.communicate()
        winners = [i for i, result in enumerate(results) if success(result)]
        losers = [i for i, result in enumerate(results) if denied(result)]
        assert len(winners) == len(losers) == 1 and winners[0] != losers[0]
        winner_payload = (raw, alternate)[winners[0]]
        check_output(racing, winner_payload, dummy_bundle(winner_payload))
        checks["two_producers_one_exclusive_winner_exact_bytes"] = True

        # No modifications to any input or source; no generated bytes retained.
        assert all(path.read_bytes() == data for path, data in inputs.items())
        assert source_bytes(source) == source_bytes(copied) == originals
        checks["all_input_and_source_bytes_unchanged"] = True

        return {"schema": "pgextwin.cli-envelope-output-fixture/v1",
                "fixtureOnly": True, "sourcePinsMatched": len(PINS),
                "componentObservations": checks,
                "syntheticSubprocessCalls": 5, "noOverwriteObserved": True,
                "signatureVerified": False, "keyCreated": False,
                "realFeedReadOrGenerated": False, "realAssetFetched": False,
                "publicationAuthorized": False, "realPgApply": False,
                "formalBindingCount": 0, "cliCompletion": "0/1"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True,
                        help="Exact candidate tools/registry-v1 directory (three reviewed files)")
    args = parser.parse_args()
    sys.dont_write_bytecode = True
    print(json.dumps(run(args.source.resolve()), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
