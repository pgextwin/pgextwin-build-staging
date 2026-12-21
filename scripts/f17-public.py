#!/usr/bin/env python3
"""Public F17 standard hosted unsigned rehearsals; one target only; never publication authorization."""
import stat,argparse,base64,datetime as dt,hashlib,json,os,re,struct,subprocess,sys,zipfile
from decimal import Decimal as D
from pathlib import Path
REPO='pgextwin/pgextwin-build-staging'; REPO_ID=1504524330
REF='refs/heads/rehearsal/f17-public-t2-originals-v1'; WF='.github/workflows/fleet-rehearsal.yml'; MAN='metadata/f17-public.json'
SCOPE='PUBLIC_STAGING_UNSIGNED_NOT_FOR_RELEASE'
TARGETS=('pg_ivm', 'pg_store_plans', 'pg_variables')
MAJORS={'pg_ivm': (15, 16, 17, 18, 19), 'pg_store_plans': (15, 16, 17, 18), 'pg_variables': (15, 16, 17, 18)}
PLAN_SHA='461490378a95542f06e5f10acef69df3ec5a681bc91305164803df081018f7d5'
LIMITS={'artifactCapBytes': 8388608, 'linuxTimeoutMin': 10, 'maxEvidenceAgeSeconds': 900, 'retentionDays': 7, 'windowsMaxTimeoutMin': 30, 'windowsParallel': 13}
PREV={'run': 50783718052, 'head': 'c78909c664452d7e1fd18c0ad088162e5a33a280', 'attempt': 1, 'reportSHA256': '1549def414a8573b31cd1d10994c32e53e5bbe71faa2df33a4a8457e74940932', 'slots': [{'extension': 'credcheck', 'major': 15, 'artifactId': 17430476534, 'artifactName': 'f16-public-credcheck-pg15-a1', 'rawTransportBytes': 49744, 'rawTransportSHA256': '93d77d601572bfd8adb9a6449f828ab20be5ce9552d191843464d2a7d691422e', 'zipSHA256': 'c3a9abd7862ccf81918eeeb42981b0957eea620dceac79f4f70020e3d3cfb7fa', 'spdxSHA256': '52f873b872d41440207b1373f1b1ed712446387b9e46f16c75210063ea3f18d5', 'noticeHashes': {'LICENSE': 'a9913edeb0f5ba1f52b1ddaaaceea3a734c2e77db687fad304eb48526df396ba'}, 'nativeModulesSHA256': {'lib/credcheck.dll': '8a17b50ddbde1ff6264f9bb24ee78efd0aea6b12a1e970971fb5656b334cf1c0'}}, {'extension': 'credcheck', 'major': 16, 'artifactId': 17430891502, 'artifactName': 'f16-public-credcheck-pg16-a1', 'rawTransportBytes': 49875, 'rawTransportSHA256': '3e861a6ab3104c310ac7a30e6859bea8d5e89c736297e3f7a69b48e708332fa8', 'zipSHA256': 'a5d638bf0480724f6b5d2789e12a5d241798fa523a93834265f0a133b43f6eba', 'spdxSHA256': '25f6424157852a9f1bd704bd6940d2692090b3dfdcc703baa163013a65f1d8aa', 'noticeHashes': {'LICENSE': 'a9913edeb0f5ba1f52b1ddaaaceea3a734c2e77db687fad304eb48526df396ba'}, 'nativeModulesSHA256': {'lib/credcheck.dll': 'f47c92e17ec51f88522c4858fc695966e23bb4cd6d7952e404e9e66e4dd38389'}}, {'extension': 'credcheck', 'major': 17, 'artifactId': 17431080088, 'artifactName': 'f16-public-credcheck-pg17-a1', 'rawTransportBytes': 49773, 'rawTransportSHA256': 'ee996e8fc7fed15f9d81a35c85a1011dcda5bf9b57a6dfe016a9c7159ddec224', 'zipSHA256': '15a5dd94155bbc5713707dd9ab6ada82783e047abb4978a27ae6e09b900fbb2a', 'spdxSHA256': 'bdb187f8dafc84e7a4b30d8743e0ed2fa417981bcb3df098c3f014518d8fb8ca', 'noticeHashes': {'LICENSE': 'a9913edeb0f5ba1f52b1ddaaaceea3a734c2e77db687fad304eb48526df396ba'}, 'nativeModulesSHA256': {'lib/credcheck.dll': '084f29a3677a4879321675d32331223b52e17c900545f469febaf4c0c366ecdb'}}, {'extension': 'credcheck', 'major': 18, 'artifactId': 17430780832, 'artifactName': 'f16-public-credcheck-pg18-a1', 'rawTransportBytes': 49756, 'rawTransportSHA256': '4d0df9747149164702f3622b3b852cb1dcb58aa3cceadb50216500cb5c07c646', 'zipSHA256': '12da685b2a756de1bd81e6094218a6c2566e4102762981aa6db490ba83e91f4d', 'spdxSHA256': '1cd6aca9122bc4fcc85193b037e4c74dd7c41bdc9a8dbcdbd0404dda88b2fbc0', 'noticeHashes': {'LICENSE': 'a9913edeb0f5ba1f52b1ddaaaceea3a734c2e77db687fad304eb48526df396ba'}, 'nativeModulesSHA256': {'lib/credcheck.dll': '13ddf43dd66033e98fec89a5646ae4d71f9576f4583da457df5858f0f212a8f1'}}, {'extension': 'credcheck', 'major': 19, 'artifactId': 17430158655, 'artifactName': 'f16-public-credcheck-pg19-a1', 'rawTransportBytes': 49762, 'rawTransportSHA256': 'c84856d5da8245cb5e5744be28986a273467c2f69309a8cf0039bc42663479d9', 'zipSHA256': '331178674c4951a3e7697329e61f88e8b9eafcd3d8efe219369afe2ecdf853ea', 'spdxSHA256': 'b9134c22a3419dccf776c8eaa8b35f268c0d8a654097b8bb28d362e187417038', 'noticeHashes': {'LICENSE': 'a9913edeb0f5ba1f52b1ddaaaceea3a734c2e77db687fad304eb48526df396ba'}, 'nativeModulesSHA256': {'lib/credcheck.dll': '58619ada632186c600d67c9d63896569ec267498b2b1cdd8e0499d3a063537bf'}}, {'extension': 'pg_tle', 'major': 15, 'artifactId': 17429698432, 'artifactName': 'f16-public-pg_tle-pg15-a1', 'rawTransportBytes': 81643, 'rawTransportSHA256': 'e2bad51fdce1c4098f87b0dd6dc09e6accf20aee2cd11794a2012bf76f9f325c', 'zipSHA256': '783fd1377e56361bc63c80d1940c1ae697550d3cefd05517b3c0271eedb3403b', 'spdxSHA256': '6a9c026b81b51295a5df46d10e56531b5ffefde5cb359a97c28e3cbbab3220a5', 'noticeHashes': {'LICENSE': '09e8a9bcec8067104652c168685ab0931e7868f9c8284b66f5ae6edae5f1130b', 'LICENSES/FLEX-COPYING': '97fd685958d93be7f8dab939bb8161dbd6afb0718c63bfc337c24321aea44273', 'LICENSES/PG-TLE-POSTGRESQL-DERIVED-EXTENSION': '0be91daf2b7dda602d2822fc313fdbd9a494550b1e891189f89a20da517771d7', 'LICENSES/PG-TLE-POSTGRESQL-DERIVED-SCANNER': '6242596aed6524db9d7769306913317b37bc40e1a50cc680212d3a7e87fa797d', 'LICENSES/POSTGRESQL-REL_15_0-COPYRIGHT': 'f6d6616acdb598742e2a7c64fa0551c1c72c309d279fd2d90370e5fdd41c8945', 'NOTICE': '998b4d010da84e61ef19c7d14a70dce411f07999d596302bc4fe90ace9804d89'}, 'nativeModulesSHA256': {'lib/pg_tle.dll': '4a55a7e1c626bbffc96d258ef1701937b726dff77c5f1ea4ef313340216a3325'}}, {'extension': 'pg_tle', 'major': 16, 'artifactId': 17430835929, 'artifactName': 'f16-public-pg_tle-pg16-a1', 'rawTransportBytes': 81770, 'rawTransportSHA256': 'daf7a5182833500889f02d158c98d4edbd7903421666614860d4bcd6bb315c4a', 'zipSHA256': '7a50b21783dc1cb6df1c1c02a2f02a527e72f651e7f7dd3e37ae1056f7662275', 'spdxSHA256': '78bbc828ca1102f82337e583d21134e8639fb8f6f936ee956e0aaf213954f86a', 'noticeHashes': {'LICENSE': '09e8a9bcec8067104652c168685ab0931e7868f9c8284b66f5ae6edae5f1130b', 'LICENSES/FLEX-COPYING': '97fd685958d93be7f8dab939bb8161dbd6afb0718c63bfc337c24321aea44273', 'LICENSES/PG-TLE-POSTGRESQL-DERIVED-EXTENSION': '0be91daf2b7dda602d2822fc313fdbd9a494550b1e891189f89a20da517771d7', 'LICENSES/PG-TLE-POSTGRESQL-DERIVED-SCANNER': '6242596aed6524db9d7769306913317b37bc40e1a50cc680212d3a7e87fa797d', 'LICENSES/POSTGRESQL-REL_15_0-COPYRIGHT': 'f6d6616acdb598742e2a7c64fa0551c1c72c309d279fd2d90370e5fdd41c8945', 'NOTICE': '998b4d010da84e61ef19c7d14a70dce411f07999d596302bc4fe90ace9804d89'}, 'nativeModulesSHA256': {'lib/pg_tle.dll': '534ece734ec68ce147d07186c4c7faf0911899bd471a6a0ae2d38ac40fe027e0'}}, {'extension': 'pg_tle', 'major': 17, 'artifactId': 17430802257, 'artifactName': 'f16-public-pg_tle-pg17-a1', 'rawTransportBytes': 81770, 'rawTransportSHA256': '819d4d918c8362a0688ae74317804bf0f15922d965499412863f1b305bef9553', 'zipSHA256': '9b27929afaa5d2b04cce56f5defd998c9e7fe3dfd774b2fe0062d76baa484bd7', 'spdxSHA256': 'fb10e7509a2e8fc28d3c0f9e8dc8dfce7bea15362275a857eae02e21dbb902fc', 'noticeHashes': {'LICENSE': '09e8a9bcec8067104652c168685ab0931e7868f9c8284b66f5ae6edae5f1130b', 'LICENSES/FLEX-COPYING': '97fd685958d93be7f8dab939bb8161dbd6afb0718c63bfc337c24321aea44273', 'LICENSES/PG-TLE-POSTGRESQL-DERIVED-EXTENSION': '0be91daf2b7dda602d2822fc313fdbd9a494550b1e891189f89a20da517771d7', 'LICENSES/PG-TLE-POSTGRESQL-DERIVED-SCANNER': '6242596aed6524db9d7769306913317b37bc40e1a50cc680212d3a7e87fa797d', 'LICENSES/POSTGRESQL-REL_15_0-COPYRIGHT': 'f6d6616acdb598742e2a7c64fa0551c1c72c309d279fd2d90370e5fdd41c8945', 'NOTICE': '998b4d010da84e61ef19c7d14a70dce411f07999d596302bc4fe90ace9804d89'}, 'nativeModulesSHA256': {'lib/pg_tle.dll': '331536d49cbd230ce98d02db34bee9d3ea48c6c829e87ef4550fd40c954caaf6'}}, {'extension': 'pg_tle', 'major': 18, 'artifactId': 17430192276, 'artifactName': 'f16-public-pg_tle-pg18-a1', 'rawTransportBytes': 81793, 'rawTransportSHA256': '7bb2336e27f8d93b7476e511c58d0e9f4213c117311e4a04bd4b5ce46adac53b', 'zipSHA256': 'eadc76592395622639ba16c12f68516efc17a0006b56f20c6359406bcef98426', 'spdxSHA256': 'dbd7bf3364fed58e94b2e4a08ed2ac393e8e4684683bc75997004d058a16dbba', 'noticeHashes': {'LICENSE': '09e8a9bcec8067104652c168685ab0931e7868f9c8284b66f5ae6edae5f1130b', 'LICENSES/FLEX-COPYING': '97fd685958d93be7f8dab939bb8161dbd6afb0718c63bfc337c24321aea44273', 'LICENSES/PG-TLE-POSTGRESQL-DERIVED-EXTENSION': '0be91daf2b7dda602d2822fc313fdbd9a494550b1e891189f89a20da517771d7', 'LICENSES/PG-TLE-POSTGRESQL-DERIVED-SCANNER': '6242596aed6524db9d7769306913317b37bc40e1a50cc680212d3a7e87fa797d', 'LICENSES/POSTGRESQL-REL_15_0-COPYRIGHT': 'f6d6616acdb598742e2a7c64fa0551c1c72c309d279fd2d90370e5fdd41c8945', 'NOTICE': '998b4d010da84e61ef19c7d14a70dce411f07999d596302bc4fe90ace9804d89'}, 'nativeModulesSHA256': {'lib/pg_tle.dll': 'e6f8df777d9404013e2ad9f8dc6c221b73dcebe75f89532fec1ca75a87057386'}}, {'extension': 'pg_tle', 'major': 19, 'artifactId': 17430796866, 'artifactName': 'f16-public-pg_tle-pg19-a1', 'rawTransportBytes': 81790, 'rawTransportSHA256': '9f8e7098f5b52e59ce2b8631c4917ccf60eb44543bbbf1a53c17ef8a7f2ce65b', 'zipSHA256': '51bd1b7d1f97712ebe0f848808533996f20087aa75ec20ae7ce6927271e903f7', 'spdxSHA256': 'd3aba166ea24371f4687662d5898aad555e9db16fee984f6fe8de9f85365f15f', 'noticeHashes': {'LICENSE': '09e8a9bcec8067104652c168685ab0931e7868f9c8284b66f5ae6edae5f1130b', 'LICENSES/FLEX-COPYING': '97fd685958d93be7f8dab939bb8161dbd6afb0718c63bfc337c24321aea44273', 'LICENSES/PG-TLE-POSTGRESQL-DERIVED-EXTENSION': '0be91daf2b7dda602d2822fc313fdbd9a494550b1e891189f89a20da517771d7', 'LICENSES/PG-TLE-POSTGRESQL-DERIVED-SCANNER': '6242596aed6524db9d7769306913317b37bc40e1a50cc680212d3a7e87fa797d', 'LICENSES/POSTGRESQL-REL_15_0-COPYRIGHT': 'f6d6616acdb598742e2a7c64fa0551c1c72c309d279fd2d90370e5fdd41c8945', 'NOTICE': '998b4d010da84e61ef19c7d14a70dce411f07999d596302bc4fe90ace9804d89'}, 'nativeModulesSHA256': {'lib/pg_tle.dll': 'ed796ed9a5337488edef05c19c3b087dbfcf1d20f2cd5e286d0f438728b6d200'}}, {'extension': 'pgaudit', 'major': 15, 'artifactId': 17428964643, 'artifactName': 'f16-public-pgaudit-pg15-a1', 'rawTransportBytes': 24222, 'rawTransportSHA256': '196c5f62ad3646620ef407be6ddf225c6899c827ec5a6ef37d2d7aedfd5a99e1', 'zipSHA256': '781a3ea8d16692dd1aa6a20cac23d0da80933dbd971c483eaec777731008d9aa', 'spdxSHA256': 'f9cd9a9661d374ac6b8fcb8130342f6de8e7642f1a97e4db9c9f97d1feb1f31b', 'noticeHashes': {'LICENSE': 'c745a77476e6196a048f4d1e0c7bd75d3d59fcf2264427315a8aeb2f41fdf9e8'}, 'nativeModulesSHA256': {'lib/pgaudit.dll': '03ed2e6756736db3821ff4b408f2fead8e8390c0d8ca72a559ad18beb39d531c'}}, {'extension': 'pgaudit', 'major': 16, 'artifactId': 17430208743, 'artifactName': 'f16-public-pgaudit-pg16-a1', 'rawTransportBytes': 24714, 'rawTransportSHA256': 'b0f20ded71eb2e8744b361dc5e2150714bfbdb74ba0576a7fd9abd47e21554d6', 'zipSHA256': 'bcb05255b1666d831c1f24be9bba18b0cf614c23356d00da46bfbb79b7a3d23f', 'spdxSHA256': 'dfd08be33a0bd6d3044e6b9a22588a2b79b6305e24f13bae88b164d2d1c42bd8', 'noticeHashes': {'LICENSE': 'c745a77476e6196a048f4d1e0c7bd75d3d59fcf2264427315a8aeb2f41fdf9e8'}, 'nativeModulesSHA256': {'lib/pgaudit.dll': 'b614fda92c227dd75635482aa690ae6037bf82d6cb7baeb2451827a42d98624f'}}, {'extension': 'pgaudit', 'major': 17, 'artifactId': 17430446575, 'artifactName': 'f16-public-pgaudit-pg17-a1', 'rawTransportBytes': 24925, 'rawTransportSHA256': 'c12ba9330fede22f14bd85d8f9fcb5e4e1428f41b78d085774d679049d32fb2c', 'zipSHA256': '30270c4a987e36db34b70917d14cfa75c3a8b51ac7d790e063a81194d7350fb5', 'spdxSHA256': '701c773ae5e4317194320e7a96564825b5c6f2722eeb9661277940e15a8c9762', 'noticeHashes': {'LICENSE': 'c745a77476e6196a048f4d1e0c7bd75d3d59fcf2264427315a8aeb2f41fdf9e8'}, 'nativeModulesSHA256': {'lib/pgaudit.dll': '3a6b3e2b0450a04ceb6dade1d4c07dc936a2af1d0296132174d873f0fd703b61'}}, {'extension': 'pgaudit', 'major': 18, 'artifactId': 17430386768, 'artifactName': 'f16-public-pgaudit-pg18-a1', 'rawTransportBytes': 25011, 'rawTransportSHA256': '8403db34b1a5870eed9247944b875d83715c0850f0a5747b7c520204898e1bf5', 'zipSHA256': '553689e9e0c30a0db46c46c80fdef2b2fd674ce02cd23c7edc6ceba6f8dd8960', 'spdxSHA256': '3552e91d2dade37c73aa018d93c330cc09815cd711835808d6a225da8173ced0', 'noticeHashes': {'LICENSE': 'c745a77476e6196a048f4d1e0c7bd75d3d59fcf2264427315a8aeb2f41fdf9e8'}, 'nativeModulesSHA256': {'lib/pgaudit.dll': 'b2acbb4b4bea99d2685b1fa01c8928e976a05300b239563010bf0c6ff8ae8849'}}, {'extension': 'pgaudit', 'major': 19, 'artifactId': 17430651419, 'artifactName': 'f16-public-pgaudit-pg19-a1', 'rawTransportBytes': 24753, 'rawTransportSHA256': '989d6290040902725ce5f25215c02048f1df01ea5f8b28706b084dc5a8ea58c2', 'zipSHA256': 'f282f49a371b5952ba57cbcd5fba1585acd8e9047caa5b9edf7c331deff17756', 'spdxSHA256': '3af8bd690154926a2b6c87f4ee1116e91f85509775416e67664a3edd575f96fc', 'noticeHashes': {'LICENSE': 'c745a77476e6196a048f4d1e0c7bd75d3d59fcf2264427315a8aeb2f41fdf9e8'}, 'nativeModulesSHA256': {'lib/pgaudit.dll': 'de403d1c533d11ec955337e412a42e389336992350b12372e6aa2595f1b4c8c2'}}, {'extension': 'set_user', 'major': 15, 'artifactId': 17431100585, 'artifactName': 'f16-public-set_user-pg15-a1', 'rawTransportBytes': 29594, 'rawTransportSHA256': '9cd3814efd73c19de79651e6e73f02e41facf5bd33ba6e4abed71142f9564f6b', 'zipSHA256': '99794364c1c19c6094605426bc16520454bbc04eeeab621d75189cfccd292448', 'spdxSHA256': '7d7db22e87bfc29c6c1f95656d39677a7c3c8b7374587492ea6b1d63abad0610', 'noticeHashes': {'LICENSE': '08ddc74a528af734d1447f927bbea32a97da033df06ecfbc8823735a12f7f329', 'LICENSES/POSTGRESQL-REL_15_0-COPYRIGHT': 'f6d6616acdb598742e2a7c64fa0551c1c72c309d279fd2d90370e5fdd41c8945', 'LICENSES/SET-USER-OPENBSD-ISC-NOTICE': '10658cb0687b1379b94d50b62d759523b2e53c5b22ee3840c5de9622235bda8e', 'LICENSES/SET-USER-POSTGRESQL-COMPATIBILITY': '400e592065b6d4082a4e6b40b44278fea52850d0f3c63273155e978df4477155'}, 'nativeModulesSHA256': {'lib/set_user.dll': '079baf15affe70133911c5378f5c0a806d40b1a3d549fd0e573e0c113651df99'}}, {'extension': 'set_user', 'major': 16, 'artifactId': 17430601570, 'artifactName': 'f16-public-set_user-pg16-a1', 'rawTransportBytes': 29817, 'rawTransportSHA256': '3b4b50d72937cf1ccaec3b4deb79a397434f5b024e087237b9f9c15341fed70f', 'zipSHA256': 'cf48b01bface187ba8c190eecf5d505e419741e2d2e6b2ea382b29836c6b4060', 'spdxSHA256': '518a962916d477a9cc0a0e5f1dcbd2d2e44242c0ef5bd1b4e30b81a282675ba3', 'noticeHashes': {'LICENSE': '08ddc74a528af734d1447f927bbea32a97da033df06ecfbc8823735a12f7f329', 'LICENSES/POSTGRESQL-REL_15_0-COPYRIGHT': 'f6d6616acdb598742e2a7c64fa0551c1c72c309d279fd2d90370e5fdd41c8945', 'LICENSES/SET-USER-OPENBSD-ISC-NOTICE': '10658cb0687b1379b94d50b62d759523b2e53c5b22ee3840c5de9622235bda8e', 'LICENSES/SET-USER-POSTGRESQL-COMPATIBILITY': '400e592065b6d4082a4e6b40b44278fea52850d0f3c63273155e978df4477155'}, 'nativeModulesSHA256': {'lib/set_user.dll': '6cf108c838193ade33934a2a211b0e20f01eb4c3f87da2b921bdf7c97b25389d'}}, {'extension': 'set_user', 'major': 17, 'artifactId': 17429508539, 'artifactName': 'f16-public-set_user-pg17-a1', 'rawTransportBytes': 29823, 'rawTransportSHA256': '5f27f2dd368e1d48631b82d6908fd18910859718466e3901222ad8cebff492a9', 'zipSHA256': '9bfb316a12f35a9398fd58c5bfeded43cabf6da7a81c1e7225f291d39e9428cb', 'spdxSHA256': 'e117b56c11851aa37adefac6a92b6c35c05db8de17e168c773315ff2cd01e144', 'noticeHashes': {'LICENSE': '08ddc74a528af734d1447f927bbea32a97da033df06ecfbc8823735a12f7f329', 'LICENSES/POSTGRESQL-REL_15_0-COPYRIGHT': 'f6d6616acdb598742e2a7c64fa0551c1c72c309d279fd2d90370e5fdd41c8945', 'LICENSES/SET-USER-OPENBSD-ISC-NOTICE': '10658cb0687b1379b94d50b62d759523b2e53c5b22ee3840c5de9622235bda8e', 'LICENSES/SET-USER-POSTGRESQL-COMPATIBILITY': '400e592065b6d4082a4e6b40b44278fea52850d0f3c63273155e978df4477155'}, 'nativeModulesSHA256': {'lib/set_user.dll': 'db55d370ae2f698d00078b1df262664040cd204dd15a413d399f14f91a5438d7'}}, {'extension': 'set_user', 'major': 18, 'artifactId': 17430631209, 'artifactName': 'f16-public-set_user-pg18-a1', 'rawTransportBytes': 29822, 'rawTransportSHA256': '589bc36ab474094611385857a19f244293e1690f4aaee5975d4baf9cdc07acce', 'zipSHA256': 'b9646e5b47c71013435f3dde391140f9d8928a14b94e60477f7c7f657eacac10', 'spdxSHA256': '1b7876df5f10493a87bc551f88056d3e40ebfb85215b6dc7f334ecc30af6a30a', 'noticeHashes': {'LICENSE': '08ddc74a528af734d1447f927bbea32a97da033df06ecfbc8823735a12f7f329', 'LICENSES/POSTGRESQL-REL_15_0-COPYRIGHT': 'f6d6616acdb598742e2a7c64fa0551c1c72c309d279fd2d90370e5fdd41c8945', 'LICENSES/SET-USER-OPENBSD-ISC-NOTICE': '10658cb0687b1379b94d50b62d759523b2e53c5b22ee3840c5de9622235bda8e', 'LICENSES/SET-USER-POSTGRESQL-COMPATIBILITY': '400e592065b6d4082a4e6b40b44278fea52850d0f3c63273155e978df4477155'}, 'nativeModulesSHA256': {'lib/set_user.dll': '27bef6098b52da6c089a9561e94f5907f75de4335a4ad8988658cb0847a8cf6a'}}, {'extension': 'set_user', 'major': 19, 'artifactId': 17430281665, 'artifactName': 'f16-public-set_user-pg19-a1', 'rawTransportBytes': 29808, 'rawTransportSHA256': '897d183d394ac7cef2788270db3296937da3ba99875e673518e9e75188fa62c2', 'zipSHA256': 'b300ecd7b5ee94e62040ecbbf9e19c8ac41f07c1ef8c6b624e15ba354c344c0a', 'spdxSHA256': 'a40d7513234eb494552d6d84ff19eb1aa492655bda4e82f46e96a872580e2d55', 'noticeHashes': {'LICENSE': '08ddc74a528af734d1447f927bbea32a97da033df06ecfbc8823735a12f7f329', 'LICENSES/POSTGRESQL-REL_15_0-COPYRIGHT': 'f6d6616acdb598742e2a7c64fa0551c1c72c309d279fd2d90370e5fdd41c8945', 'LICENSES/SET-USER-OPENBSD-ISC-NOTICE': '10658cb0687b1379b94d50b62d759523b2e53c5b22ee3840c5de9622235bda8e', 'LICENSES/SET-USER-POSTGRESQL-COMPATIBILITY': '400e592065b6d4082a4e6b40b44278fea52850d0f3c63273155e978df4477155'}, 'nativeModulesSHA256': {'lib/set_user.dll': 'e6b3af6e0ee3ac8b08e35f1ea8587f248d3736aa6739570c782a05459ee6f18d'}}]}
ACTOR='ShutenOishi'
KEYS=set('schema checkedAt evidenceSHA256 repo repoId private visibility purpose commit tree workflowSHA256 manifestSHA256 cohort activeOrQueuedRuns matchingRunCount actionPolicyVerified standardGitHubHostedOnly noCustomSecretVariablesEnvironments noPaidFeatures budgetNoExtraChargeConfirmed f16VerifiedReportSHA256'.split())
def H(x):return hashlib.sha256(x).hexdigest()
def need(ok,reason):
 if not ok:raise ValueError(reason)
def strict(pairs):
 o={}
 for k,v in pairs:
  need(k not in o,'duplicate JSON key '+k);o[k]=v
 return o
def normal(d):return json.dumps(d,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=strict)
def git(r,*args):return subprocess.check_output(['git','-C',str(r),*args],text=True,timeout=15).strip()
def raw(root,name,want):
 p=Path(name); need(not p.is_absolute() and '..' not in p.parts,'unsafe path')
 got=H((root/p).read_bytes()); need(got==want,f'source SHA {name} expected={want} actual={got}')
def num(s):
 need(isinstance(s,str) and re.fullmatch(r'(0|[1-9][0-9]{0,7})(\.[0-9]{1,3})?',s) is not None,'invalid USD amount')
 return D(s)
def integer(x,l,h):return type(x) is int and l<=x<=h
def hashish(x):return isinstance(x,str) and re.fullmatch('[a-f0-9]{64}',x) is not None and x!='0'*64
def declaration(root,target,sha=None):
 b=(root/MAN).read_bytes()
 if sha is not None:need(H(b)==sha,'wrong exact F17 manifest hash')
 m=json.loads(b,object_pairs_hook=strict)
 need(m['schema']=='pgextwin.f17-public/v1' and m['scope']==SCOPE and m['repo']==REPO and m['repoId']==REPO_ID and m['ref']==REF
      and m['previousF16']==PREV and m['planSHA256']==PLAN_SHA and tuple(x['extension'] for x in m['targets'])==TARGETS and
      m['limits']==LIMITS,'wrong F17 cohort or bounds')
 need(target in TARGETS,'only exact F17 targets are allowed')
 d=next(x for x in m['targets'] if x['extension']==target)
 wanted=MAJORS[target]
 need(tuple(map(int,d['lanes']))==wanted and tuple(l['row']['major'] for l in d['lanes'].values())==wanted,'wrong PG set')
 for p,h in {**m['sharedPackagingFilesSHA256'],**d['packagingFilesSHA256']}.items():raw(root,p,h)
 c=read(root/f'extensions/{target}/extension.json')
 need(c['build']=={'distribution':d['distribution']} and d['distribution'] in ('dll-only','dll-sql') and c['upstream']['repository']==next(iter(d['lanes'].values()))['upstream']['repository'] and
      tuple(c['postgresql']['majors'])==tuple(int(x) for x in d['resolverLanes']) and set(wanted)<=set(c['postgresql']['majors']) and c['license']['verifyAgainstUpstream'] is True,'wrong exact native recipe or notice inputs')
 for k,x in d['resolverLanes'].items():
  src=c['upstream'].get('perPostgresql',{}).get(k,c['upstream'])
  licenses=c['license'].get('perPostgresql',{}).get(k,c['license'].get('files'))
  need(x['upstream']==dict(src,repository=c['upstream']['repository']) and x['licenseFiles']==licenses and
       d['sources'][x['sourceKey']]['upstream']==x['upstream'] and (k not in d['lanes'] or all(d['lanes'][k][y]==x[y] for y in ('row','upstream','sourceKey','licenseFiles'))),'per-PG source or notice disagrees with fixed recipe')
 return m,d
def tag_notice_hashes(d):
 return {k:v for k,v in d['zipPayloadSHA256'].items() if k in ('LICENSE','NOTICE','COPYRIGHT','COPYRIGHT.postgresql','POSTGRESQL-COPYRIGHT','POSTGRESQL-GETOPT-LONG-NOTICE','UPSTREAM-LICENSE-NOTICE') or k.startswith('LICENSES/')}
def parse_capsule(tok):
 need(isinstance(tok,str) and 0<len(tok)<=10000 and re.fullmatch(r'[a-zA-Z0-9_-]+',tok),'malformed capsule')
 b=base64.urlsafe_b64decode(tok+'='*(-len(tok)%4)); r=json.loads(b,object_pairs_hook=strict)
 need(isinstance(r,dict) and set(r)==KEYS and b==normal(r),'receipt schema/encoding mismatch')
 return r
def preflight(root,target,d,now,expected=None):
 m,p=declaration(root,target);head=git(root,'rev-parse','HEAD');tree=git(root,'rev-parse','HEAD^{tree}')
 need(expected is None or expected==head,'event head differs from checkout')
 need(isinstance(d,dict) and set(d)==KEYS and d['schema']=='pgextwin.f17-public-readback/v1' and
      (d['repo'],d['repoId'],d['visibility'],d['purpose'],d['cohort'])==(REPO,REPO_ID,'public',SCOPE,'f17-t2-rehearsal')
      and d['private'] is False,'wrong Public preflight identity')
 need((d['commit'],d['tree'],d['workflowSHA256'],d['manifestSHA256'])==(head,tree,H((root/WF).read_bytes()),H((root/MAN).read_bytes())),
      'receipt is not tied to exact Public commit/tree/workflow')
 t=dt.datetime.fromisoformat(d['checkedAt'].replace('Z','+00:00'))
 need(t.tzinfo is not None and 0<=(now-t).total_seconds()<=LIMITS['maxEvidenceAgeSeconds'] and
      hashish(d['evidenceSHA256']) and hashish(d['f16VerifiedReportSHA256']),'missing original evidence hash or stale receipt')
 need(integer(d['activeOrQueuedRuns'],0,0) and integer(d['matchingRunCount'],0,0) and
      all(d[k] is True for k in ('actionPolicyVerified','standardGitHubHostedOnly','noCustomSecretVariablesEnvironments',
          'noPaidFeatures','budgetNoExtraChargeConfirmed')),'duplicate/active Run or standard free/no-secrets policy not verified')
 return m,p
def actual_history(f,want):
 need(H(f.read_bytes())==want==PREV['reportSHA256'],'F16 original report SHA differs')
 r=read(f)
 need(r.get('schema')=='pgextwin.f16-cohort/v1' and r['rawEvidenceAndOriginalsPassed'] is True and r['releaseAuthorized'] is False and
      (r['run'],r['attempt'],r['sourceHead'])==(PREV['run'],1,PREV['head']),'wrong preceding F16 originals')
 rows=r['slots']; fields=tuple(PREV['slots'][0])
 need(len(rows)==20 and len({x['artifactId'] for x in rows})==20 and
      sorted(({k:x[k] for k in fields} for x in rows),key=lambda x:(x['extension'],x['major']))==PREV['slots'],'wrong F16 original roster or digest')
 need(all(x['nativeArchitecture']=='AMD64' and x['publishable'] is False for x in rows),'incorrect F16 publication status')
def matrix(d,data):
 v={}
 for l in data.splitlines():
  k,eq,x=l.partition('=');need(bool(eq) and re.fullmatch('[a-z_]+',k) and k not in v,'ambiguous resolver output');v[k]=x
 n=d['extension'];repo=next(iter(d['lanes'].values()))['upstream']['repository']; mode=d['sourceMode']
 need(v['extension_name']==n and v['upstream_host']=='github.com' and v['upstream_repository']==repo and
      v['verify_upstream_license']=='true' and v['upstream_mode']==('perPostgresql' if mode=='per-postgresql' else 'uniform') and
      v['license_mode']=='uniform','wrong resolver repository or per-PG mode')
 expected=[dict(x['row'],upstreamCommit=x['upstream']['commit'],upstreamRef=x['upstream']['ref'],upstreamVersion=x['upstream']['version'],
                licenseFiles=x['licenseFiles']) for x in d['resolverLanes'].values()]
 got=json.loads(v['matrix'],object_pairs_hook=strict)
 need(got=={'include':expected},'wrong actual PG installer, upstream version or per-PG notice matrix')
 selected=[dict(x,extension=n,upstreamRepository=repo) for x in got['include'] if str(x['major']) in d['lanes']]
 need(tuple(x['major'] for x in selected)==MAJORS[n],'rehearsal slots differ from admissible subset')
 return selected
def worktree_plain(root,key):
 # Do not follow any unexpected symlink/reparse point or leave the pinned root.
 p=Path(key);need(not p.is_absolute() and '..' not in p.parts and bool(p.parts),'invalid tracked upstream file path')
 q=root
 for i,part in enumerate(p.parts):
  q=q/part; info=q.lstat()
  regular=stat.S_ISREG(info.st_mode) if i==len(p.parts)-1 else stat.S_ISDIR(info.st_mode)
  need(regular and not (getattr(info,'st_file_attributes',0) & getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',1024)),
       'unapproved upstream link or reparse path: '+key)
 need(q.resolve(strict=True)==q,'upstream path resolves elsewhere: '+key)
 return q
def verify_upstream(d,up,major):
 lane=d['lanes'][str(major)]; n=d['extension'];d=d['sources'][lane['sourceKey']]
 need(git(up,'rev-parse','HEAD')==d['upstream']['commit'],'wrong checked-out public upstream commit')

 up=up.resolve(strict=True)
 need(Path(git(up,'rev-parse','--show-toplevel')).resolve(strict=True)==up,'unexpected upstream root')
 need(not d['upstreamLinks'] and not d['unpopulatedGitlinks'],'unexpected reviewed source links or submodules')
 # Never allow an extra staged or untracked file to influence the build.
 status=subprocess.check_output(['git','-C',str(up),'status','--porcelain=v1','-z','--untracked-files=all','--ignored=matching'],timeout=15)
 need(not status,'unexpected upstream worktree or index entries')
 for p,h in d['upstreamFilesSHA256'].items():need(H(worktree_plain(up,p).read_bytes())==h,'public source SHA differs '+p)
def check_amd64_dll(b,client=False):
 # Static PE file checks. These do not replace load and function smoke.
 need(len(b)>=512 and b[:2]==b'MZ','missing PE DOS signature')
 ofs=struct.unpack_from('<I',b,60)[0]
 need(64<=ofs<=len(b)-26 and b[ofs:ofs+4]==b'PE\0\0','missing PE signature')
 machine,count,_,_,_,opt,flags=struct.unpack_from('<HHIIIHH',b,ofs+4)
 need(machine==0x8664 and 1<=count<=96 and bool(flags&0x2000)==(not client) and flags&2,'not an AMD64 PE of the expected DLL or client executable kind')
 need(opt>=112 and ofs+24+opt+40*count<=len(b) and struct.unpack_from('<H',b,ofs+24)[0]==0x20b,'not a bounded PE32+ DLL')
def check_windows_imports(b,target,client=False):
 # Inspect actual Microsoft PE32+ normal import descriptors, not wrapper filenames or declared dependencies.
 ofs=struct.unpack_from('<I',b,60)[0]
 count=struct.unpack_from('<H',b,ofs+6)[0]; opt=struct.unpack_from('<H',b,ofs+20)[0]
 o=ofs+24
 need(opt>=232 and struct.unpack_from('<I',b,o+108)[0]>=14,'missing PE import directories')
 delay=struct.unpack_from('<II',b,o+112+13*8)
 need(delay==(0,0),'unexpected delay-load dependency table')
 rva,size=struct.unpack_from('<II',b,o+112+8)
 need(rva>0 and 20<=size<=32768,'invalid PE import table')
 sec=[]
 for j in range(count):
  q=o+opt+40*j
  v,va,raw,off=struct.unpack_from('<IIII',b,q+8)
  need(not raw or (off>0 and off+raw<=len(b)),'invalid PE section bounds')
  if raw:sec.append((va,raw,off))
 def at(v,n):
  loc=[(p+v-va,m-(v-va)) for va,m,p in sec if va<=v and v-va+n<=m]
  need(len(loc)==1,'PE import RVA escaped its unique raw section')
  return loc[0]
 p,_=at(rva,size);names=[];stop=False
 for j in range(min(size//20,129)):
  ent=struct.unpack_from('<IIIII',b,p+j*20)
  if ent==(0,0,0,0,0):stop=True;break
  k,rem=at(ent[3],1); end=b.find(b'\0',k,k+min(rem,121))
  need(end>k and re.fullmatch(rb'[A-Za-z0-9_.-]+\.(?:[Dd][Ll][Ll]|[Ee][Xx][Ee])',b[k:end]),'invalid PE import DLL name')
  names.append(b[k:end].decode('ascii').lower())
 need(stop and names and len(set(names))==len(names),'invalid PE import membership')
 standard={'postgres.exe','postgres.dll','kernel32.dll','kernelbase.dll','ucrtbase.dll','msvcrt.dll','msvcp140.dll',
  'vcruntime140.dll','vcruntime140_1.dll','vcruntime140_threads.dll','advapi32.dll','bcrypt.dll','bcryptprimitives.dll',
  'crypt32.dll','dnsapi.dll','iphlpapi.dll','normaliz.dll','ncrypt.dll','ntdll.dll','ole32.dll','oleaut32.dll','rpcrt4.dll',
  'secur32.dll','sspicli.dll','shell32.dll','shlwapi.dll','user32.dll','version.dll','ws2_32.dll','wldap32.dll'}
 if target in ('pglogical','pldebugger'):
  standard.update({'libpq.dll','libintl.dll','libintl-8.dll','libintl-9.dll','pglogical.dll'})
 need(all(n in standard or re.fullmatch(r'api-ms-win-(?:crt|core)-[a-z0-9-]+\.dll',n) or (target in ('pglogical','pldebugger') and re.fullmatch(r'icu(?:uc|dt|in|io)\d{1,3}\.dll',n)) for n in names),'unreviewed third-party PE import: '+','.join(n for n in names if n not in standard))
 need(not client or not set(names)&{'postgres.exe','postgres.dll'},'standalone subscriber unexpectedly imports PostgreSQL backend')
 return sorted(names)
def package(root,target,major,dist,env):
 m,d=declaration(root,target); dist_kind=d['distribution'];sha=git(root,'rev-parse','HEAD')
 need(major in MAJORS[target] and env['GITHUB_REPOSITORY']==REPO and env['GITHUB_REF']==REF and env['GITHUB_RUN_ATTEMPT']=='1' and env['GITHUB_EVENT_NAME']=='workflow_dispatch'
      and env['RUNNER_OS']=='Windows' and env['RUNNER_ARCH']=='X64' and env['GITHUB_SHA']==sha and re.fullmatch('[1-9][0-9]*',env['GITHUB_RUN_ID']),'wrong Public staging Windows package context')
 d=d['lanes'][str(major)]; u=d['upstream']; row=d['row']
 z=dist/f"{target}-{u['ref']}-pg{major}-windows-x64.zip";s=z.with_suffix('.spdx.json');cs=dist/'SHA256SUMS.txt'
 need(set(dist.iterdir())=={z,s,cs} and all(x.is_file() and not x.is_symlink() and x.stat().st_size>0 for x in [z,s,cs]),'wrong output file set')
 size=sum(x.stat().st_size for x in (z,s,cs));need(size<=LIMITS['artifactCapBytes'],'payload exceeds 8 MiB')
 exact={x.name:H(x.read_bytes()) for x in (z,s)}
 need(sorted(cs.read_text(encoding='ascii').splitlines())==sorted(f'{h}  {n}' for n,h in exact.items()),'checksum mismatch')
 need(read(s)['spdxVersion']=='SPDX-2.3','wrong SPDX')
 with zipfile.ZipFile(z) as f:
  a=f.infolist();names=[x.filename for x in a];want=set(d['zipPayloadSHA256'])|set(d['nativeEntries'])|set(d['generatedSQL'])|{'PACKAGE-INFO.json','PACKAGE-INFO.txt'}
  need(set(names)==want and len(names)==len(want)==len({n.casefold() for n in names}) and sum(x.file_size for x in a)<=32*1024*1024,'unsafe or different exact package roster')
  need(all((x.external_attr>>16)&0o170000!=0o120000 for x in a) and f.testzip() is None,'symlink or ZIP CRC failure')
  for n,h in d['zipPayloadSHA256'].items():need(H(f.read(n))==h,'ZIP original bytes: '+n)
  for n,z0 in d['generatedSQL'].items():
   b=f.read(n);need(z0.get('requireExactLF') is True and (len(b),H(b))==(z0['lfBytes'],z0['lfSHA256']),'generated SQL/control source differs: '+n)
  dlls={};imports={}
  for n in d['nativeEntries']:
   b=f.read(n);client=n.endswith('.exe');check_amd64_dll(b,client);dlls[n]=H(b);imports[n]=check_windows_imports(b,target,client)
  if dist_kind=='dll-only':
   need(d['sqlVersion'] is None and not any(n.endswith(('.sql','.control')) for n in names),'unexpected SQL for DLL-only package')
  else:
   ctrl=f.read('share/extension/'+d['mainControl']).decode('utf-8')
   need(re.findall(r"(?m)^\s*default_version\s*=\s*'([^']+)'",ctrl)==[d['sqlVersion']],'wrong SQL version in control')
  pi=json.loads(f.read('PACKAGE-INFO.json'),object_pairs_hook=strict)
  need(pi['schemaVersion']==1 and pi['buildMode']=='normal' and pi['package']=={'name':target,'platform':'windows','architecture':'x64'} and pi['upstream']==u and
       pi['source']=={'packagingRepository':REPO,'packagingCommit':sha} and pi['buildInfrastructure']=={'repository':REPO,'commit':sha,'workflow':WF},'wrong package provenance identity')
  need(pi['postgresql']=={'major':major,'testedVersion':row['minor'],'installation':{'packageManager':'chocolatey','package':row['chocolateyPackage'],
       'packageVersion':row['chocolateyVersion']}} and pi['toolchain']['compiler']=='MSVC' and isinstance(pi['toolchain']['compilerVersion'],str) and re.fullmatch(r'[0-9]+(?:\.[0-9]+){2,4}',pi['toolchain']['compilerVersion']),'wrong PG pin or native compiler metadata')
  run=pi['workflowRun'];need(run['id']==int(env['GITHUB_RUN_ID']) and run['attempt']==1 and run['event']=='workflow_dispatch' and run['ref']==REF and
       run['url']==f"https://github.com/{REPO}/actions/runs/{run['id']}",'wrong package Run identity URL')
 return dict(extension=target,major=major,zip=z.name,zipSHA256=exact[z.name],spdxSHA256=exact[s.name],payloadBytes=size,bytes=z.stat().st_size,noticeSHA256=d['zipPayloadSHA256'].get('LICENSE',d['zipPayloadSHA256'].get('COPYRIGHT')),noticeHashes=tag_notice_hashes(d),nativeSHA256=next(iter(dlls.values())),nativeModulesSHA256=dlls,nativeArchitecture='AMD64',dependencyProfileSHA256=d['dependencySHA256'],nativeImports=imports,members=len(names),diagnosticOnly=d['diagnosticOnly'],publishable=False)
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--root',type=Path,default=Path('.')); sub=a.add_subparsers(dest='op',required=True)
 for op in ['inputs','plan','capsule','package']:
  s=sub.add_parser(op);s.add_argument('--extension',choices=TARGETS,required=True)
  if op in ['inputs','plan']:s.add_argument('--manifest-sha',required=True)
  if op=='inputs':s.add_argument('--upstream',type=Path);s.add_argument('--major',type=int)
  if op=='plan':s.add_argument('--resolved-dir',type=Path,required=True);s.add_argument('--output',type=Path,required=True)
  if op=='capsule':
   s.add_argument('--receipt',type=Path,required=True);s.add_argument('--evidence',type=Path,required=True);s.add_argument('--f16-verified-report',type=Path,required=True)
  if op=='package':s.add_argument('--major',type=int,required=True);s.add_argument('--dist',type=Path,required=True)
 q=a.parse_args();cfg=q.root.resolve();env=os.environ;now=dt.datetime.now(dt.timezone.utc)
 if q.op=='inputs':
  _,d=declaration(cfg,q.extension,q.manifest_sha)
  if q.upstream:
   need(q.major in MAJORS[q.extension],'upstream verification requires that exact PG major');verify_upstream(d,q.upstream,q.major)
  print('F17_PUBLIC_INPUTS_OK')
 elif q.op=='capsule':
  r=read(q.receipt);m,d=preflight(cfg,q.extension,r,now)
  need(H(q.evidence.read_bytes())==r['evidenceSHA256'],'latest readback evidence hash mismatch');actual_history(q.f16_verified_report,r['f16VerifiedReportSHA256'])
  print(base64.urlsafe_b64encode(normal(r)).decode().rstrip('='))
 elif q.op=='plan':
  declaration(cfg,q.extension,q.manifest_sha)
  r=parse_capsule(env['PREFLIGHT_CAPSULE']);m,d=preflight(cfg,q.extension,r,now,env['GITHUB_SHA'])
  all_rows=[]
  for n in TARGETS:
   _,target=declaration(cfg,n,q.manifest_sha)
   all_rows.extend(matrix(target,(q.resolved_dir/(n+'.env')).read_text(encoding='utf-8-sig')))
  need(len(all_rows)==len(set((x['extension'],x['major']) for x in all_rows))==13,'not exactly the fixed 13 T2 rehearsal slots')
  with q.output.open('a',encoding='utf-8',newline='\n') as o:
   o.write('matrix='+json.dumps({'include':all_rows},separators=(',',':'))+'\n')
  print(json.dumps(dict(cohort='f17-t2-rehearsal',windowsSlots=len(all_rows),publicStandardRunnersOnly=True,receiptSHA256=H(normal(r)),publishable=False)))
 else:print(json.dumps(package(cfg,q.extension,q.major,q.dist,env),sort_keys=True))
if __name__=='__main__':
 try:main()
 except (KeyError,ValueError,TypeError,ArithmeticError,OSError,subprocess.SubprocessError,zipfile.BadZipFile) as e:sys.exit('DENIED: '+str(e))
