# Phase B display input replay

29/29 switch inputs ready against public #1198. Real display remains 8/29 with 21 pending. Phase B requires explicit switch approval. This rehearsal grants none.

Run `python3 test_switch.py PATH` from this directory. PATH can be the public docs/display29/manifest.json at the commit in manifest.json or a local catalog checkout. Keep the checkout local. The ordered IDs and SHA-256 values derive solely from #1198 seed objects serialized with Python json.dumps(sort_keys=True).

Both modes validate bilingual names and reasons, dates, HTTPS URLs and watch separation, then generate and parse two in-memory review pages. Checkout mode also checks each localized line once in both READMEs and both static previews. The review renderer exercises dated, clickable markup. Production template integration and browser behavior remain unverified.

For the Windows rehearsal use `py -3 test_switch.py C:\path\to\checkout` and inspect Japanese text, links and dates in the intended browser and rendered READMEs. Verify the separate watch section and compare all four surfaces again after an approved switch. No binary compatibility conclusion follows from these display checks.
