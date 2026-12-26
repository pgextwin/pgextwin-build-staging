# NOTICE 83 + plpgsql_check 5 Unified Direct Dispatch Input Bundle (88/88 READY)

- **Target Live Candidate**: `pgextwin/private-prep` `candidate/final-296-v1` HEAD `3525b403ee04f0a4150b42670fbd0a0f23b75715`
- **Workflow**: `.github/workflows/single-slot-final.yml` (git blob `b21d1e412b2610c6b955525b10fd0386bb34e233`, raw SHA-256 `15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a`)
- **Counts**: **NOTICE `83/83` READY** + **`plpgsql_check` `5/5` READY** = **88/88 READY**（重複 0 枠・不足 0 枠）
- **Numerator**: `dispatch可能枠 NOTICE 0/83 → 83/83 (+83)`, `plpgsql_check 0/5 → 5/5 (+5)`（正式 NOTICE `0/83`・正式 `plpgsql_check` `0/5`・正式結合 `0/296` 維持）
- **Sources**: NOTICE ready PRs `#840`, `#843`, `#846`, `#848`, `#849`, `#851`, `#852`, `#854`, `#855`, `#857`, `#858`, `#859`, `#861`, `#862`, `#863`, `#865`, `#866`, `#870`, `#871` + `#873` (`a12c97b2de`, 83/83 native pair sidecar verification) + `#880` (`ea34571c3f`, `plpgsql_check` 5/5 ready v3).
- **Zero Fabrication**: `sdk_preflight` / `private_input_envelope` / genuine per-slot approvals remain operator-supplied at dispatch time (`null` in bundle).

## Cohort Breakdown

| Cohort | Ready / Total | Source PRs | Live `expected_commit` | Mode |
| --- | ---: | --- | --- | --- |
| `NOTICE_83` | `83 / 83` | `#840`..`#871` + `#873` | `3525b403ee04f0a4150b42670fbd0a0f23b75715` | `build_compare` |
| `PLPGSQL_CHECK_5` | `5 / 5` | `#880` | `3525b403ee04f0a4150b42670fbd0a0f23b75715` | `build_compare` |
| **Total** | **`88 / 88`** | 21 source PRs | `3525b403ee04f0a4150b42670fbd0a0f23b75715` | `build_compare` |

## Dispatch Command Template

```bash
gh workflow run single-slot-final.yml -R pgextwin/private-prep --ref candidate/final-296-v1 --raw-field expected_commit=3525b403ee04f0a4150b42670fbd0a0f23b75715 --raw-field slot=<SLOT> --raw-field mode=build_compare --raw-field allow_pinned_get=true --raw-field sdk_preflight=<CAPSULE> --raw-field private_input_envelope=<ENVELOPE>
```

## Unified 88-Slot Index

| # | Cohort | Slot | PG | Source PR | Live `effective_recipe_sha256` | Verified Run (NOTICE / Prior) |
| ---: | --- | --- | --- | ---: | --- | ---: |
| 1 | `NOTICE_83` | `h3|15` | `15.20` | `#840` | `1bb15304c2c7869d1ae53c28a79903bbc410a72d3a1604ec6ff9ebb60c5e579d` | `51881507963` |
| 2 | `NOTICE_83` | `h3|16` | `16.16` | `#840` | `c4e05e5d6ccf50787db398e38cd751c1686f5e8d2eec39f090ddd223dc333a75` | `51881659664` |
| 3 | `NOTICE_83` | `h3|17` | `17.12` | `#840` | `1edf8cef7f2c7c057ccb311a2f5f242e4893f8491d1db9c33b3eab63d712afb5` | `51881836791` |
| 4 | `NOTICE_83` | `h3|18` | `18.7` | `#840` | `652cdcaa47674c987c1e7672ef0c868942501f114c809eeebe14496d1ae82f56` | `51881978469` |
| 5 | `NOTICE_83` | `h3|19` | `19.0` | `#840` | `b9d7cf4886869847f8ebf9acf9158dc0a2c2d15271026ebd1c68d842d7311cf6` | `51882162485` |
| 6 | `NOTICE_83` | `http|15` | `15.20` | `#871` | `e169600a2c2113321d2a0e58ffadd6715cfe1c250bca37a66d5a46c5cf888d8f` | `51901017657` |
| 7 | `NOTICE_83` | `http|16` | `16.16` | `#865` | `4efc5ad62216fb0759eabc56d71fd54d3584256650367ae1bf28a3b885858ad1` | `51899338646` |
| 8 | `NOTICE_83` | `http|17` | `17.12` | `#871` | `b76695663f69f09650aaa9c89bbb076145ee4c02527878cf751a26670b55a81c` | `51901509462` |
| 9 | `NOTICE_83` | `http|18` | `18.7` | `#871` | `dae3d33826a5681f8f0bc701f5730c8d398f3c25c002bdc1e932548cd67f24e7` | `51901696540` |
| 10 | `NOTICE_83` | `http|19` | `19.0` | `#871` | `518d7145d17d886e0d12b22e3677ec3231e7a32d933ccdf4af09fdfc7246497c` | `51901916578` |
| 11 | `NOTICE_83` | `hypopg|15` | `15.20` | `#846` | `355ba02f658693cd96c3c47cb8f80b2f50c74524c779befee6ced7fdccf6d520` | `51892485674` |
| 12 | `NOTICE_83` | `hypopg|16` | `16.16` | `#846` | `4f77a364d79240f5bea2d8373f0bd705b8dd42eafc391b64ef2c49081d6998b7` | `51892623558` |
| 13 | `NOTICE_83` | `hypopg|17` | `17.12` | `#846` | `276442ac66b8ac9aeb139fe08cba72a8126b40fd9ac9cc189eb3831defba936c` | `51892740753` |
| 14 | `NOTICE_83` | `hypopg|18` | `18.7` | `#846` | `265f1390c20dc4d3dd6bad50895a48e43a5728b4f8a7841b4c13cf53a56e0155` | `51892867462` |
| 15 | `NOTICE_83` | `hypopg|19` | `19.0` | `#846` | `4092bd31d464f600c58ea3df33d84385b9c3d4b70f91654c294fc4ada709d7fc` | `51892981499` |
| 16 | `NOTICE_83` | `odbc_fdw|15` | `15.20` | `#846` | `3158761ee5e3d18efb8029b1613c0cdd5b3b2063e1a8364db7c9e3d4e0f5d62b` | `51893094654` |
| 17 | `NOTICE_83` | `odbc_fdw|16` | `16.16` | `#846` | `c3c17e9fd7faa635b33fc8dbb64db7a5dcdd303cb40ecbb4f044641233db3236` | `51893203926` |
| 18 | `NOTICE_83` | `odbc_fdw|17` | `17.12` | `#848` | `8d00e6c350eda1dde7480e6d1f761db3f44b099b6edb5effe700dacf45e849d4` | `51893345648` |
| 19 | `NOTICE_83` | `odbc_fdw|18` | `18.7` | `#848` | `575f3199c7143b66677a9be3d78141398d7f46d3a31371f5b28fa3638a89d3d0` | `51893453994` |
| 20 | `NOTICE_83` | `odbc_fdw|19` | `19.0` | `#848` | `1ad86bf2ea18777833db29e006ad3281c5e97f4424032dfc2ba0ebe7a54e81dc` | `51893561441` |
| 21 | `NOTICE_83` | `orafce|15` | `15.20` | `#840` | `45f111c11bbad8be5007f3cd5789257bc5a0dd3e800e33b2e38922d7debdcca0` | `51879952850` |
| 22 | `NOTICE_83` | `orafce|16` | `16.16` | `#840` | `77adf9c779ea409308eafe9a093a7d41e82f31a46887b2358120a405bff6bf21` | `51880127296` |
| 23 | `NOTICE_83` | `orafce|17` | `17.12` | `#840` | `83dc22d8925d9a8851aaece087d84c5e0c02907f3de2b0f01a2109e743121f6b` | `51880294787` |
| 24 | `NOTICE_83` | `orafce|18` | `18.7` | `#840` | `41f324f19226310e4e97c06f802b04008554210c65d993f12945b8fae82f6cec` | `51880436407` |
| 25 | `NOTICE_83` | `orafce|19` | `19.0` | `#840` | `ebb027f5d9c6a8645ab53bff747ed67b3ba315b670d5d3b546f7c3656369d578` | `51880604631` |
| 26 | `NOTICE_83` | `pg_cron|15` | `15.20` | `#861` | `1695a3da20841249ff9a420613008d41c22fffc3c4ca89c1ef782f3c630e4c8d` | `51897906056` |
| 27 | `NOTICE_83` | `pg_cron|16` | `16.16` | `#861` | `357de46af27151f828c460492d51e78c5a890c4a60a29b39cde278ffde4a11a5` | `51898067206` |
| 28 | `NOTICE_83` | `pg_cron|17` | `17.12` | `#861` | `e22a96f909b69823129bee5b01834ee4a73eee8b189ac4701b38dcbb7b052306` | `51898232274` |
| 29 | `NOTICE_83` | `pg_cron|18` | `18.7` | `#861` | `c4d44d81591a4943136499fe54c4a4b24efd5822b9732cd775a8905ac074d822` | `51898387733` |
| 30 | `NOTICE_83` | `pg_cron|19` | `19.0` | `#861` | `56fad8dac5b51ecc7060d45b4189c56091e4972a1dc386a2e29c3d44a9e24502` | `51898512068` |
| 31 | `NOTICE_83` | `pg_hint_plan|17` | `17.12` | `#865` | `3a536e4b3ec0b745cc2ed2304f083c7518a729e6e37ca926c454c9adca7c6bf2` | `51899552094` |
| 32 | `NOTICE_83` | `pg_hint_plan|18` | `18.7` | `#865` | `4e9460f810f0093cde8553bf4c0169cb50720b4748d42dd9da15a0fa3198d3a4` | `51899705247` |
| 33 | `NOTICE_83` | `pg_hint_plan|19` | `19.0` | `#865` | `c612d9ae5a22bc9d2d8bd987c09b8b420480563eb38f6d9b5c9cc4c915d52894` | `51899852282` |
| 34 | `NOTICE_83` | `pg_show_plans|15` | `15.20` | `#848` | `df48eef2d58c6f27bac2952f1e4c2036506d3cce9954eca284dd73bb4c589c87` | `51893647163` |
| 35 | `NOTICE_83` | `pg_show_plans|16` | `16.16` | `#849` | `28ae79b8b3b84df802ebc241b2340ebf1ab9d648d8d8147fcae1de9ac9fcc148` | `51893758762` |
| 36 | `NOTICE_83` | `pg_show_plans|17` | `17.12` | `#849` | `007a49147e6a97f6975147e954c055afc4dcefd30899d9fb98097cc6a5fe6fd0` | `51893924190` |
| 37 | `NOTICE_83` | `pg_show_plans|18` | `18.7` | `#849` | `0c5478467af9642ee4fc9542f03ed551fe2acc00b5c8f813de7b63aa3813bf77` | `51894069932` |
| 38 | `NOTICE_83` | `pg_show_plans|19` | `19.0` | `#849` | `d14c01269e665450014ecd0183d5026cc5025fbf5b727e4769c2892ab0dfd44a` | `51894184728` |
| 39 | `NOTICE_83` | `pg_squeeze|15` | `15.20` | `#849` | `e94fbe7f606fef37e27d7d5d2d306115186734d17f602fd5305b37a1610409fd` | `51894302549` |
| 40 | `NOTICE_83` | `pg_squeeze|16` | `16.16` | `#851` | `c6d9b33803a95428dd583d8e094031d05ea410dd2c38ca12349d50df9e003429` | `51894449732` |
| 41 | `NOTICE_83` | `pg_squeeze|17` | `17.12` | `#851` | `fabd849b48ab6a87a229b89e1d50d4f070ae470f0e80d8376a8ba13f6f572d86` | `51894570077` |
| 42 | `NOTICE_83` | `pg_squeeze|18` | `18.7` | `#851` | `56ce2e12169e633d39e879e27ab4ca344686529b02c6da83ac2680677e86cf6b` | `51894690261` |
| 43 | `NOTICE_83` | `pg_squeeze|19` | `19.0` | `#851` | `307c1c2e5695e57b197fafa42e78a849c820891b816c07e134d7a97ade0719c2` | `51894832130` |
| 44 | `NOTICE_83` | `pg_stat_monitor|15` | `15.20` | `#840` | `88c108e5dada48bdd72aee1ef14a240f7f2d563aaa2fdaf66c90d5a4db898a33` | `51880742589` |
| 45 | `NOTICE_83` | `pg_stat_monitor|16` | `16.16` | `#840` | `fafa26ba5957774ca6d4b8c26011ab19c2d82900a4054071c32e62249d942c9a` | `51880877555` |
| 46 | `NOTICE_83` | `pg_stat_monitor|17` | `17.12` | `#840` | `9c43faabd8f7143f1ec40d13cb1cfd60f18fed3ecbb2682ce00714b664062f13` | `51881046545` |
| 47 | `NOTICE_83` | `pg_stat_monitor|18` | `18.7` | `#840` | `3ff7f939d193e3c034787975c1ac91279ddbf69c016318a098b8c17c62ebe0c8` | `51881207557` |
| 48 | `NOTICE_83` | `pg_stat_monitor|19` | `19.0` | `#840` | `4594ec75ccd8f8f87696b9df466cfe9b3063421ffb7ba08b1ef8190f5c6fdb86` | `51881384740` |
| 49 | `NOTICE_83` | `pg_tle|15` | `15.20` | `#866` | `519f1c125f0a5b2b8cd8aadc8dc7e59f4d09e49560b10119bae29247b2d4b9fd` | `51899949807` |
| 50 | `NOTICE_83` | `pg_tle|16` | `16.16` | `#866` | `81e394701763c7c5131a08ba94f6adb6a00795dcdb19088e438ff7631ff93068` | `51900122017` |
| 51 | `NOTICE_83` | `pg_tle|17` | `17.12` | `#866` | `60d46d93654cb0954f8bac97ee20a05ff1a98d84e7db3eb36e181d45a1ba88a2` | `51900290699` |
| 52 | `NOTICE_83` | `pg_tle|18` | `18.7` | `#866` | `90bffb8354cd12c29b6f9b062df6c7bdeebdd7da6b891c8d10b5a9c3cd86e2c8` | `51900452542` |
| 53 | `NOTICE_83` | `pg_tle|19` | `19.0` | `#870` | `013e5605bd58b04311ecf554e920ee20536c2c951c12c755206370c607ce2403` | `51900617835` |
| 54 | `NOTICE_83` | `pglogical|15` | `15.20` | `#858` | `dda2de870531774ab27e2d26976b4f8a2a96e2d313d6ca0bc7dc1a82ea6f5071` | `51896975315` |
| 55 | `NOTICE_83` | `pglogical|16` | `16.16` | `#858` | `98f3310add37c18b83421333f3e00575f99546e31edd1f087cc2c00323b98974` | `51897152804` |
| 56 | `NOTICE_83` | `pglogical|17` | `17.12` | `#858` | `e909da1b25d7016115fc50b814beff1b8ba934e162fded47e724f3017106c62f` | `51897334927` |
| 57 | `NOTICE_83` | `pglogical|18` | `18.7` | `#859` | `412a7c10a823f9a0a9b66c92e23539d1d354acb4c56a347a4e3305a005655f92` | `51897536299` |
| 58 | `NOTICE_83` | `pglogical|19` | `19.0` | `#859` | `93e47c85fbc9ae3779acb618f0603111803f64885eb1c067ff3999fa1474e794` | `51897723878` |
| 59 | `NOTICE_83` | `pgmq|15` | `15.20` | `#843` | `7916fa9cdbdf2e099c5a104b32d0f8cd5b964842fd42940ef08372a724dad2f9` | `51891904448` |
| 60 | `NOTICE_83` | `pgmq|16` | `16.16` | `#843` | `e0d234ea0967813007220320a60b23375234d2eb5f2dd6475e1b8c638052cf0a` | `51892018973` |
| 61 | `NOTICE_83` | `pgmq|17` | `17.12` | `#843` | `250b487812ff20a41e7d9b88a9d4fccffe67d81d3c183537a68850295e5191c2` | `51892130846` |
| 62 | `NOTICE_83` | `pgmq|18` | `18.7` | `#843` | `bb5d75a4e2988b7e621ed2d0334fdc8fdeb89fd6e1863721fd19f03a966a5933` | `51892253757` |
| 63 | `NOTICE_83` | `pgmq|19` | `19.0` | `#843` | `4bf79e713e375b5f5123b15c6cd9611d638af6601a2c2bccbe33fa8bacc4bd28` | `51892372786` |
| 64 | `NOTICE_83` | `pgq|15` | `15.20` | `#851` | `1224a92f9978b47e9189db5987f07c642cb3cae5c04c89047f973fc62fc2de63` | `51894955903` |
| 65 | `NOTICE_83` | `pgq|16` | `16.16` | `#852` | `3508aa635c72e68265cdd05955eb3f417d019f76d541c698e129583696e053d0` | `51895100627` |
| 66 | `NOTICE_83` | `pgq|17` | `17.12` | `#852` | `5e1210d66c51824e24bae03a61a48eebd656a9d425137da260ee601da11bfe78` | `51895240940` |
| 67 | `NOTICE_83` | `pgq|18` | `18.7` | `#852` | `f059a1cdcdc37bf932ce53ea9057b60625613813d17c62595e992ff84172176e` | `51895387313` |
| 68 | `NOTICE_83` | `pgq|19` | `19.0` | `#852` | `e85a5ff8176284b395b091acb7f1ccd65da5b4ad8b9768732bd3ce079b06ae29` | `51895545690` |
| 69 | `NOTICE_83` | `pldebugger|15` | `15.20` | `#854` | `70ac46ae31853a2e1f32f548b98d5dfd80c34c65f3a25f666b22644ffe954e45` | `51895677880` |
| 70 | `NOTICE_83` | `pldebugger|16` | `16.16` | `#854` | `026a6b87d70f1ef13e888d1942f52a9c032ba80ff632c226107cc50a50daa579` | `51895821549` |
| 71 | `NOTICE_83` | `pldebugger|17` | `17.12` | `#854` | `ba3fbedd67229829a2f6e540234491cdb2f640d12acb60cafbc1b07708e579f4` | `51895969373` |
| 72 | `NOTICE_83` | `pldebugger|18` | `18.7` | `#854` | `cd8a14c826be4d42672b51efd5bf7b10114f3e68a6ff7a43e563f77052f164d1` | `51896090028` |
| 73 | `NOTICE_83` | `pldebugger|19` | `19.0` | `#855` | `7aef5130f66ee0977f2e5010a92aa0e4b9147d848896d122e21c15aa1e66aedd` | `51896202414` |
| 74 | `NOTICE_83` | `roaringbitmap|15` | `15.20` | `#862` | `70bc75ad3ea1b7aee9ae8e1e7366161fcb2baa01a41365cb9f247d14562ef732` | `51898646014` |
| 75 | `NOTICE_83` | `roaringbitmap|16` | `16.16` | `#862` | `217cbe7bc0743d1474c0e2e8c761a3ff4d2da5a4cdb1b41871f80034b06b146c` | `51898797877` |
| 76 | `NOTICE_83` | `roaringbitmap|17` | `17.12` | `#863` | `5173dea411a8873482dd9e64a16cbcb54768e1c26a1d7e406864ba2f689c3f2e` | `51898951491` |
| 77 | `NOTICE_83` | `roaringbitmap|18` | `18.7` | `#863` | `5f905d07360c74fc02fb7f214fe0d762ababb2e2012bd5267c4a365e43d7c5a3` | `51899081711` |
| 78 | `NOTICE_83` | `roaringbitmap|19` | `19.0` | `#863` | `f4bee196da3482a8fc8af79f657a50351321a31ae5b36507e722e8d07a7721b5` | `51899240218` |
| 79 | `NOTICE_83` | `set_user|15` | `15.20` | `#855` | `9ec822c25e0228d3f1b465eeac38f4cf0ed049c0d651d99e4db40482b0d024c4` | `51896344279` |
| 80 | `NOTICE_83` | `set_user|16` | `16.16` | `#857` | `260347ff7d9cabbd0804218059fca82eab023bd6c40a8653793a0927e2800ef6` | `51896466465` |
| 81 | `NOTICE_83` | `set_user|17` | `17.12` | `#857` | `dfaef0b3aec6ba2710a44037b6d91216b96dc5eb87d982869f4457fae36d8cc2` | `51896607335` |
| 82 | `NOTICE_83` | `set_user|18` | `18.7` | `#857` | `1da880bb80a58d89ede0f949c65f950bd7a5f1fb6f634d8f03d9ecfaedbb6ef0` | `51896748333` |
| 83 | `NOTICE_83` | `set_user|19` | `19.0` | `#857` | `08235229348a2f0705af417cb4627ffc6f20ee1d6f1503049fc2f4f883a0afe9` | `51896857680` |
| 84 | `PLPGSQL_CHECK_5` | `plpgsql_check|15` | `15.20` | `#880` | `4b02f6935dfb093d09fce68c31aa0add04cfb7f153d350eed0f22733e738dff1` | `51870398348` |
| 85 | `PLPGSQL_CHECK_5` | `plpgsql_check|16` | `16.16` | `#880` | `1efe272a40dcc4a7ff516d1df99241638d544fa30de0fee525c0de68e7853b49` | `51871139497` |
| 86 | `PLPGSQL_CHECK_5` | `plpgsql_check|17` | `17.12` | `#880` | `42c1f082a1394868ce24fb88994867600977732e98a30ebc93b1b64d200d889d` | `51871400251` |
| 87 | `PLPGSQL_CHECK_5` | `plpgsql_check|18` | `18.7` | `#880` | `6de8af48d294575fe15e1d006b2f93884073a2b194b0420ad9b3e2f0b77dba82` | `51871626430` |
| 88 | `PLPGSQL_CHECK_5` | `plpgsql_check|19` | `19.0` | `#880` | `105b34491a86ca8dc14a542fa9e2d1043c227da8e39507cb566204b48872d0e7` | `51871845553` |

## Offline Check

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/notice83-plpgsql5-unified-88-dispatch-bundle-v1/test_unified_88_bundle.py
```
