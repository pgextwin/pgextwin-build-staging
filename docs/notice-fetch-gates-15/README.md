# NOTICE external fetch review for PG15–19

Muse · 2026-12-26 · Staging draft only · Do not merge

All 15 runs passed the [#817](https://github.com/pgextwin/pgextwin-build-staging/pull/817) technical gates and supplied intact pairs. The wave record dates owner approval to 10:57 JST (01:57 UTC). Five preflights and run creations precede that time. The other ten follow it.

| Wave | Extension | Pin, success and pair | Prior approval supported by recorded timing |
|---|---|---:|---:|
| 2 | orafce | 5/5 | 0/5 confirmed |
| 2 | pg_stat_monitor | 5/5 | 5/5 |
| 3 | h3 | 5/5 | 5/5 |

**Technical fetch blockers remaining 0/83. Prior authorization unresolved for 5/83.** The [#817 manifest](https://github.com/pgextwin/pgextwin-build-staging/blob/f1d828e42527bd2573c08cb72dfe4f89cbc3c4e9/metadata/final-private-prep/notice-61-slot-manifest.json) has 46 rows without either gate and exactly these 15 gated rows. Its 61 slots and the disjoint [earlier 22](https://github.com/pgextwin/pgextwin-build-staging/blob/6d60d56d0a1049c262ad175a58ea599df2e3166e/docs/notice-61-staging-zip-delta-and-22-sidecars-v1/diagnostic-22.json) exhaust the 83-slot ledger.

**Owner and Muse** need to reconcile the timestamp with an original grant covering orafce before the first preflight at 10:50:28 JST, or document the actual scope and time of any earlier grants. The last orafce run finished after 10:57, but its preflight and creation were earlier. Matching approval digests establish internal consistency only. No independent owner message was rehashed. No additional download is needed to investigate the timing.

## Pin evidence

The manifest at producer `1c802371c2e90be2692bbc610397e9fb5ec83824` matched #817 byte for byte (SHA-256 `b8649b0c7b8731e112dde135559c77dde567eafb3e34bd78885849054c760a07`). All three adapter digests matched that manifest. The [approval checks](https://github.com/pgextwin/pgextwin-build-staging/blob/f1d828e42527bd2573c08cb72dfe4f89cbc3c4e9/scripts/final-private-prep/notice-61-inputs.py#L134-L165) require the corresponding grant and exact pin set.

| Input | Expected SHA-256 |
|---|---|
| Meson 1.8.3, 1,014,616 bytes | `ef02b806ce0c5b6becd5bb5dc9fa67662320b29b337e7ace73e4354500590233` |
| Ninja 1.11.1.4 win_amd64, 296,461 bytes | `4617b3c12ff64b611a7d93fd9e378275512bb36eff8babff7c83f5116b4f8d66` |
| Uber H3 core v4.2.0 | `438db46fc2b388785d2a0d8e26aa5509739240a7b50b2510c416778d871a4e11` |

- Wave 2 required `allow_pinned_meson_ninja_get`. Both adapters installed exact versions via pip and checked installed versions. The readbacks establish the approved wheel pins. They contain no measured wheel digests. The local acquisition route in #827 was absent from this producer.
- Wave 3 required `allow_pinned_h3_core_fetch_get`. The verified h3-pg checkout [declares the version and digest](https://github.com/zachasme/h3-pg/blob/04227cb62a7338eb2a655fff875b125de2f043f4/CMakeLists.txt) and [uses URL_HASH in FetchContent](https://github.com/zachasme/h3-pg/blob/04227cb62a7338eb2a655fff875b125de2f043f4/cmake/h3/CMakeLists.txt).

## Run evidence

For each slot Muse reconstructed the [planned reference](https://github.com/pgextwin/pgextwin-build-staging/blob/f1d828e42527bd2573c08cb72dfe4f89cbc3c4e9/scripts/final-private-prep/notice-61-inputs.py#L168-L235) from the manifest including the required pins. SHA-256 of compact, sorted JSON plus LF matched both the source receipt digest and `plannedSourceReferenceSha256`. Each verified checkout matched its pinned commit. Each preflight approval digest matched its corresponding event receipt.

All 15 GitHub runs succeeded on attempt 1. Live artifact IDs and SHA-256s matched the original archives. Each archive held exactly the readback and unsigned inner ZIP. Both digests matched the [#873 ledger](https://github.com/pgextwin/pgextwin-build-staging/blob/a12c97b2de88926af41bb0fceec27c9ea8f46a51/docs/true-blockers-live-rejudgment-v3/notice-verification.csv) by run, and each package matched its readback. Times below are UTC on 2026-12-26.

| Extension | PG | Run | Preflight issued | Run created | Pin-bearing source reference SHA-256 |
|---|---:|---:|---|---|---|
| orafce | 15 | 51879952850 | 01:50:28 | 01:50:31 | `9266f343fd7b3a0194096c997867651bca156ae3be445ae3e12f32c389b68a64` |
| orafce | 16 | 51880127296 | 01:52:07 | 01:52:10 | `6aee998e7a35d423261d23dfd142c0a77bcb5248af91ef6afd6b1a4f2d006154` |
| orafce | 17 | 51880294787 | 01:53:45 | 01:53:48 | `bda10edefa036b5e757caf6647c3bd41762b83efccbb0f13ca16ad459463e9d5` |
| orafce | 18 | 51880436407 | 01:55:07 | 01:55:10 | `9049c1c18cf7abf8752ce2c9ebcecf054f48982441c8dd14df5604992ecb6223` |
| orafce | 19 | 51880604631 | 01:56:46 | 01:56:49 | `5837552dfe2b420d1e8c11c013dd9a9b62d385e56887298554ceb0eef6509229` |
| pg_stat_monitor | 15 | 51880742589 | 01:58:09 | 01:58:12 | `ab2752a31045fa2a4b55ffdfd11252415dd312ebaa54ddfd207b1ef4c99747f9` |
| pg_stat_monitor | 16 | 51880877555 | 01:59:31 | 01:59:34 | `07ee8494c1df99de89690f7e3994c96c68f8e2fd9015682b356e3765cec3dee3` |
| pg_stat_monitor | 17 | 51881046545 | 02:00:57 | 02:01:00 | `25a800cac2d9646aac7739c71560b8b155f0c8ab44cd3ae9640b19e37544e9e4` |
| pg_stat_monitor | 18 | 51881207557 | 02:02:23 | 02:02:26 | `8b62758ec38595d00f528dc3a6f3c7ce2e390cfe28cef7971da4668e438ece3a` |
| pg_stat_monitor | 19 | 51881384740 | 02:04:02 | 02:04:05 | `311a106b9cbed4d52caa6b349368f0d20ddf66dcf36cac2b59cc1d53eb3fbc4c` |
| h3 | 15 | 51881507963 | 02:05:08 | 02:05:11 | `46cefc9708cfadba60da58bb3ec257a063b251bb6f854cb62dbf770415ac392c` |
| h3 | 16 | 51881659664 | 02:06:31 | 02:06:34 | `05c8a4cbcf485986a50be5af3abf7c065127345bc132a3586c0d5c7e4f96d2a5` |
| h3 | 17 | 51881836791 | 02:08:10 | 02:08:13 | `dba8e4bcf60ae280e6295f60c69df8fb32c37f6f70d3b9d4bb8a491fb8f2c402` |
| h3 | 18 | 51881978469 | 02:09:31 | 02:09:34 | `7ff872fb16e88e117f70c0f3a3c493f6fc0dec2db714d77e31833b906e539382` |
| h3 | 19 | 51882162485 | 02:11:10 | 02:11:13 | `8b7c329f5bb7d9db9a4507e8b39c00f64056db08918fa8307dcb2db27dc61db7` |

## Component handoff

[#871](https://github.com/pgextwin/pgextwin-build-staging/pull/871) and [#873](https://github.com/pgextwin/pgextwin-build-staging/pull/873) stand. All 83 pairs passed sidecar checks and all 163 deltas matched. Only pldebugger PG15–19 passed full component comparison (5/83).

**dot** must produce genuine packages for the other 78 slots preserving the [#815 retained bytes](https://github.com/pgextwin/pgextwin-build-staging/blob/6d60d56d0a1049c262ad175a58ea599df2e3166e/docs/notice-61-staging-zip-delta-and-22-sidecars-v1/non-delta-differences.csv) for 73 upstream documents with line-ending changes and 40 PGEXTWIN READMEs with other changes. **Muse** must verify the resulting original pairs, regenerate checksum and SPDX sidecars from those exact ZIPs and repeat unchanged #664 checks against the pinned inputs. Formal NOTICE stays 0/83 and formal binding 0/296. No dispatch or release action.
