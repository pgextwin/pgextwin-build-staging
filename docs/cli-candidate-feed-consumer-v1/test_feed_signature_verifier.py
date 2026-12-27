"""Unit tests for the verify-only DSSE + Ed25519 feed signature verifier proof.

Scope and security boundaries:
- Verify-only: no key generation, no private key material, and no signing code
  exist in this test suite.
- Test vector only: pins the public key from RFC 8032 Section 7.1 TEST 1 and
  uses a precomputed DSSE PAE signature constant over a small candidate feed
  fixture (isCandidateOnly=true, signed=false, official fields null).
- Proof boundary: full Sigstore verification (Fulcio certificates, Rekor
  transparency log, and identity policy) belongs on the V1Feed.cs side. These
  tests cover only the core DSSE PAE + Ed25519 signature verification layer.
"""

from __future__ import annotations

import base64
import copy
import hashlib
import json
import sys
import unittest
from pathlib import Path
from typing import Any

_MODULE_DIR = str(Path(__file__).resolve().parent)
if _MODULE_DIR not in sys.path:
    sys.path.insert(0, _MODULE_DIR)

import feed_signature_verifier as verifier  # noqa: E402

# RFC 8032 Section 7.1 TEST 1 public key (public test vector only; no private seed).
RFC8032_TEST1_PUBLIC_KEY_HEX = (
    "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
)
RFC8032_TEST1_PUBLIC_KEY_B64 = "11qYAYKxCrfVS/7TyWQHOg7hcvPapiMlrwIaaPcHURo="
RFC8032_TEST1_PUBLIC_KEY_SHA256 = (
    "21fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9"
)

# RFC 8032 Section 7.1 TEST 2 public key (used for key-mismatch negative tests).
RFC8032_TEST2_PUBLIC_KEY_HEX = (
    "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c"
)
RFC8032_TEST2_PUBLIC_KEY_B64 = base64.b64encode(
    bytes.fromhex(RFC8032_TEST2_PUBLIC_KEY_HEX)
).decode("ascii")
RFC8032_TEST2_PUBLIC_KEY_SHA256 = (
    "39f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f"
)

# Candidate feed fixture bytes (candidate-only, unsigned metadata, official fields null).
FIXTURE_FEED_BYTES = (
    b'{"schemaVersion":"pgextwin.catalog.feed/v1",'
    b'"isCandidateOnly":true,'
    b'"signed":false,'
    b'"publishedAt":null,'
    b'"channel":null,'
    b'"releaseTag":null,'
    b'"extensions":[{"id":"vector","version":"0.8.0","artifactSha256":null}]}'
)
FIXTURE_FEED_B64 = (
    "eyJzY2hlbWFWZXJzaW9uIjoicGdleHR3aW4uY2F0YWxvZy5mZWVkL3YxIiwiaXNDYW5kaWRhdGV"
    "Pbmx5Ijp0cnVlLCJzaWduZWQiOmZhbHNlLCJwdWJsaXNoZWRBdCI6bnVsbCwiY2hhbm5lbCI6bn"
    "VsbCwicmVsZWFzZVRhZyI6bnVsbCwiZXh0ZW5zaW9ucyI6W3siaWQiOiJ2ZWN0b3IiLCJ2ZXJza"
    "W9uIjoiMC44LjAiLCJhcnRpZmFjdFNoYTI1NiI6bnVsbH1dfQ=="
)

# Precomputed Ed25519 signature over DSSEv1 PAE(EXPECTED_PAYLOAD_TYPE, FIXTURE_FEED_BYTES)
# using the RFC 8032 TEST 1 public test vector key.
FIXTURE_PAE_SIGNATURE_B64 = (
    "8/bWDZxq7sC/j96sW4SxOcLdwGVOelhJyTzHxFm5L1gA+aFMTjGTPj5wRbttf0Z6D/u6xtQ+T3t"
    "lQ3ULChxAAw=="
)


def _make_valid_envelope() -> dict[str, Any]:
    return {
        "schemaVersion": verifier.EXPECTED_SCHEMA_VERSION,
        "feedBytesBase64": FIXTURE_FEED_B64,
        "bundle": {
            "mediaType": verifier.EXPECTED_BUNDLE_MEDIA_TYPE,
            "dsseEnvelope": {
                "payloadType": verifier.EXPECTED_PAYLOAD_TYPE,
                "payload": FIXTURE_FEED_B64,
                "signatures": [
                    {
                        "keyid": RFC8032_TEST1_PUBLIC_KEY_SHA256,
                        "sig": FIXTURE_PAE_SIGNATURE_B64,
                    }
                ],
            },
            "verificationMaterial": {
                "publicKey": {
                    "rawBytes": RFC8032_TEST1_PUBLIC_KEY_B64,
                }
            },
        },
    }


class TestEd25519Rfc8032Vectors(unittest.TestCase):
    """Cross-check the pure-Python Ed25519 verifier against RFC 8032 public vectors."""

    def test_rfc8032_test1_empty_message(self) -> None:
        pub = bytes.fromhex(RFC8032_TEST1_PUBLIC_KEY_HEX)
        sig = bytes.fromhex(
            "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"
            "5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b"
        )
        self.assertTrue(verifier.verify_ed25519_signature(pub, b"", sig))
        self.assertFalse(verifier.verify_ed25519_signature(pub, b"\x00", sig))

    def test_rfc8032_test2_one_byte_message(self) -> None:
        pub = bytes.fromhex(RFC8032_TEST2_PUBLIC_KEY_HEX)
        sig = bytes.fromhex(
            "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da"
            "085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00"
        )
        self.assertTrue(verifier.verify_ed25519_signature(pub, b"\x72", sig))

    def test_rfc8032_test3_two_byte_message(self) -> None:
        pub = bytes.fromhex(
            "fc51cd8e6218a1a38da47ed00230f0580816ed13ba3303ac5deb911548908025"
        )
        sig = bytes.fromhex(
            "6291d657deec24024827e69c3abe01a30ce548a284743a445e3680d7db5ac3ac"
            "18ff9b538d16f290ae67f760984dc6594a7c15e9716ed28dc027beceea1ec40a"
        )
        self.assertTrue(verifier.verify_ed25519_signature(pub, b"\xaf\x82", sig))

    def test_rejects_non_canonical_signature_scalar_s_ge_l(self) -> None:
        pub = bytes.fromhex(RFC8032_TEST1_PUBLIC_KEY_HEX)
        sig = bytearray.fromhex(
            "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"
            "5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b"
        )
        s = int.from_bytes(sig[32:], "little")
        malleated_s = s + verifier._L
        sig[32:] = malleated_s.to_bytes(32, "little")
        self.assertFalse(verifier.verify_ed25519_signature(pub, b"", bytes(sig)))

    def test_rejects_non_canonical_public_key_y_ge_p(self) -> None:
        non_canonical_pub = verifier._P.to_bytes(32, "little")
        sig = bytes(64)
        self.assertFalse(verifier.verify_ed25519_signature(non_canonical_pub, b"", sig))


class TestFeedSignatureVerifier(unittest.TestCase):
    """End-to-end envelope verification tests."""

    def test_fixture_constants_consistency(self) -> None:
        pub_bytes = bytes.fromhex(RFC8032_TEST1_PUBLIC_KEY_HEX)
        self.assertEqual(
            hashlib.sha256(pub_bytes).hexdigest(),
            RFC8032_TEST1_PUBLIC_KEY_SHA256,
        )
        self.assertEqual(
            base64.b64encode(FIXTURE_FEED_BYTES).decode("ascii"),
            FIXTURE_FEED_B64,
        )
        pae = verifier.build_dsse_pae(verifier.EXPECTED_PAYLOAD_TYPE, FIXTURE_FEED_BYTES)
        self.assertTrue(
            pae.startswith(
                b"DSSEv1 45 application/vnd.pgextwin.catalog.feed.v1+json 205 "
            )
        )
        self.assertTrue(pae.endswith(FIXTURE_FEED_BYTES))

    def test_accepts_valid_envelope_and_returns_feed_bytes(self) -> None:
        envelope = _make_valid_envelope()
        result = verifier.verify_signed_feed_envelope(
            envelope,
            expected_public_key_sha256=RFC8032_TEST1_PUBLIC_KEY_SHA256,
        )
        self.assertEqual(result, FIXTURE_FEED_BYTES)

        parsed_feed = json.loads(result.decode("utf-8"))
        self.assertTrue(parsed_feed["isCandidateOnly"])
        self.assertFalse(parsed_feed["signed"])
        self.assertIsNone(parsed_feed["publishedAt"])

    def test_accepts_valid_envelope_json_string_and_bytes(self) -> None:
        envelope_text = json.dumps(_make_valid_envelope())
        self.assertEqual(
            verifier.verify_signed_feed_envelope_json(
                envelope_text,
                expected_public_key_sha256=RFC8032_TEST1_PUBLIC_KEY_SHA256,
            ),
            FIXTURE_FEED_BYTES,
        )
        self.assertEqual(
            verifier.verify_signed_feed_envelope_json(
                envelope_text.encode("utf-8"),
                expected_public_key_sha256=RFC8032_TEST1_PUBLIC_KEY_SHA256,
            ),
            FIXTURE_FEED_BYTES,
        )

    def test_rejects_tampered_feed(self) -> None:
        envelope = _make_valid_envelope()
        tampered_feed = FIXTURE_FEED_BYTES.replace(b'"signed":false', b'"signed":true ')
        tampered_b64 = base64.b64encode(tampered_feed).decode("ascii")
        envelope["feedBytesBase64"] = tampered_b64
        envelope["bundle"]["dsseEnvelope"]["payload"] = tampered_b64

        with self.assertRaises(verifier.InvalidSignatureError):
            verifier.verify_signed_feed_envelope(
                envelope,
                expected_public_key_sha256=RFC8032_TEST1_PUBLIC_KEY_SHA256,
            )

    def test_rejects_tampered_signature(self) -> None:
        envelope = _make_valid_envelope()
        sig_bytes = bytearray(base64.b64decode(FIXTURE_PAE_SIGNATURE_B64))
        sig_bytes[0] ^= 0x01
        envelope["bundle"]["dsseEnvelope"]["signatures"][0]["sig"] = base64.b64encode(
            bytes(sig_bytes)
        ).decode("ascii")

        with self.assertRaises(verifier.InvalidSignatureError):
            verifier.verify_signed_feed_envelope(
                envelope,
                expected_public_key_sha256=RFC8032_TEST1_PUBLIC_KEY_SHA256,
            )

    def test_rejects_pinned_public_key_mismatch(self) -> None:
        envelope = _make_valid_envelope()
        with self.assertRaises(verifier.PublicKeyPinMismatchError):
            verifier.verify_signed_feed_envelope(
                envelope,
                expected_public_key_sha256=RFC8032_TEST2_PUBLIC_KEY_SHA256,
            )

    def test_rejects_substituted_envelope_public_key(self) -> None:
        envelope = _make_valid_envelope()
        envelope["bundle"]["verificationMaterial"]["publicKey"]["rawBytes"] = (
            RFC8032_TEST2_PUBLIC_KEY_B64
        )
        envelope["bundle"]["dsseEnvelope"]["signatures"][0]["keyid"] = (
            RFC8032_TEST2_PUBLIC_KEY_SHA256
        )

        with self.assertRaises(verifier.PublicKeyPinMismatchError):
            verifier.verify_signed_feed_envelope(
                envelope,
                expected_public_key_sha256=RFC8032_TEST1_PUBLIC_KEY_SHA256,
            )

    def test_rejects_keyid_mismatch(self) -> None:
        envelope = _make_valid_envelope()
        envelope["bundle"]["dsseEnvelope"]["signatures"][0]["keyid"] = (
            RFC8032_TEST2_PUBLIC_KEY_SHA256
        )

        with self.assertRaises(verifier.KeyIdMismatchError):
            verifier.verify_signed_feed_envelope(
                envelope,
                expected_public_key_sha256=RFC8032_TEST1_PUBLIC_KEY_SHA256,
            )

    def test_rejects_missing_or_empty_signatures(self) -> None:
        envelope_empty = _make_valid_envelope()
        envelope_empty["bundle"]["dsseEnvelope"]["signatures"] = []
        with self.assertRaises(verifier.SignatureMissingError):
            verifier.verify_signed_feed_envelope(
                envelope_empty,
                expected_public_key_sha256=RFC8032_TEST1_PUBLIC_KEY_SHA256,
            )

        envelope_missing = _make_valid_envelope()
        del envelope_missing["bundle"]["dsseEnvelope"]["signatures"]
        with self.assertRaises(verifier.SignatureMissingError):
            verifier.verify_signed_feed_envelope(
                envelope_missing,
                expected_public_key_sha256=RFC8032_TEST1_PUBLIC_KEY_SHA256,
            )

    def test_rejects_multiple_signatures(self) -> None:
        envelope = _make_valid_envelope()
        sig_entry = copy.deepcopy(envelope["bundle"]["dsseEnvelope"]["signatures"][0])
        envelope["bundle"]["dsseEnvelope"]["signatures"].append(sig_entry)

        with self.assertRaises(verifier.SignatureMissingError):
            verifier.verify_signed_feed_envelope(
                envelope,
                expected_public_key_sha256=RFC8032_TEST1_PUBLIC_KEY_SHA256,
            )

    def test_rejects_payload_type_mismatch(self) -> None:
        envelope = _make_valid_envelope()
        envelope["bundle"]["dsseEnvelope"]["payloadType"] = (
            "application/vnd.pgextwin.catalog.feed.v2+json"
        )

        with self.assertRaises(verifier.PayloadTypeMismatchError):
            verifier.verify_signed_feed_envelope(
                envelope,
                expected_public_key_sha256=RFC8032_TEST1_PUBLIC_KEY_SHA256,
            )

    def test_rejects_feed_bytes_and_payload_mismatch(self) -> None:
        envelope = _make_valid_envelope()
        other_feed = FIXTURE_FEED_BYTES + b"\n"
        envelope["feedBytesBase64"] = base64.b64encode(other_feed).decode("ascii")

        with self.assertRaises(verifier.PayloadMismatchError):
            verifier.verify_signed_feed_envelope(
                envelope,
                expected_public_key_sha256=RFC8032_TEST1_PUBLIC_KEY_SHA256,
            )

    def test_rejects_non_canonical_base64_missing_padding(self) -> None:
        envelope = _make_valid_envelope()
        envelope["feedBytesBase64"] = FIXTURE_FEED_B64.rstrip("=")

        with self.assertRaises(verifier.EnvelopeFormatError):
            verifier.verify_signed_feed_envelope(
                envelope,
                expected_public_key_sha256=RFC8032_TEST1_PUBLIC_KEY_SHA256,
            )

    def test_rejects_non_canonical_base64_whitespace(self) -> None:
        envelope = _make_valid_envelope()
        envelope["bundle"]["dsseEnvelope"]["payload"] = FIXTURE_FEED_B64 + "\n"

        with self.assertRaises(verifier.EnvelopeFormatError):
            verifier.verify_signed_feed_envelope(
                envelope,
                expected_public_key_sha256=RFC8032_TEST1_PUBLIC_KEY_SHA256,
            )

    def test_rejects_non_canonical_base64_nonzero_trailing_bits(self) -> None:
        envelope = _make_valid_envelope()
        # FIXTURE_FEED_B64 ends with 'Q=='. Base64 'Q' is 16 (010000); changing
        # to 'R' (17 = 010001) sets an unused padding bit while decoding to the
        # same bytes in non-strict decoders.
        self.assertTrue(FIXTURE_FEED_B64.endswith("Q=="))
        non_canonical = FIXTURE_FEED_B64[:-3] + "R=="
        self.assertEqual(base64.b64decode(non_canonical), FIXTURE_FEED_BYTES)
        envelope["feedBytesBase64"] = non_canonical

        with self.assertRaises(verifier.EnvelopeFormatError):
            verifier.verify_signed_feed_envelope(
                envelope,
                expected_public_key_sha256=RFC8032_TEST1_PUBLIC_KEY_SHA256,
            )

    def test_rejects_non_canonical_urlsafe_base64_in_signature(self) -> None:
        envelope = _make_valid_envelope()
        # FIXTURE_PAE_SIGNATURE_B64 contains '/' and '+'; convert to URL-safe alphabet.
        urlsafe_sig = FIXTURE_PAE_SIGNATURE_B64.replace("+", "-").replace("/", "_")
        self.assertNotEqual(urlsafe_sig, FIXTURE_PAE_SIGNATURE_B64)
        envelope["bundle"]["dsseEnvelope"]["signatures"][0]["sig"] = urlsafe_sig

        with self.assertRaises(verifier.EnvelopeFormatError):
            verifier.verify_signed_feed_envelope(
                envelope,
                expected_public_key_sha256=RFC8032_TEST1_PUBLIC_KEY_SHA256,
            )

    def test_rejects_schema_version_and_media_type_mismatch(self) -> None:
        envelope_bad_schema = _make_valid_envelope()
        envelope_bad_schema["schemaVersion"] = "pgextwin.catalog.envelope/v2"
        with self.assertRaises(verifier.EnvelopeFormatError):
            verifier.verify_signed_feed_envelope(
                envelope_bad_schema,
                expected_public_key_sha256=RFC8032_TEST1_PUBLIC_KEY_SHA256,
            )

        envelope_bad_media = _make_valid_envelope()
        envelope_bad_media["bundle"]["mediaType"] = "application/json"
        with self.assertRaises(verifier.EnvelopeFormatError):
            verifier.verify_signed_feed_envelope(
                envelope_bad_media,
                expected_public_key_sha256=RFC8032_TEST1_PUBLIC_KEY_SHA256,
            )

    def test_rejects_invalid_json_and_duplicate_keys(self) -> None:
        with self.assertRaises(verifier.EnvelopeFormatError):
            verifier.verify_signed_feed_envelope_json(
                "{not-json",
                expected_public_key_sha256=RFC8032_TEST1_PUBLIC_KEY_SHA256,
            )

        duplicate_key_json = '{"schemaVersion":"pgextwin.catalog.envelope/v1","schemaVersion":"dup"}'
        with self.assertRaises(verifier.EnvelopeFormatError):
            verifier.verify_signed_feed_envelope_json(
                duplicate_key_json,
                expected_public_key_sha256=RFC8032_TEST1_PUBLIC_KEY_SHA256,
            )


if __name__ == "__main__":
    unittest.main()
