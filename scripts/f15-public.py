#!/usr/bin/env python3
"""Public F15 standard hosted unsigned rehearsals; one target only; never publication authorization."""
import stat,argparse,base64,datetime as dt,hashlib,json,os,re,struct,subprocess,sys,zipfile
from decimal import Decimal as D
from pathlib import Path
REPO='pgextwin/pgextwin-build-staging'; REPO_ID=1504524330
REF='refs/heads/rehearsal/f15-public-dependency-cohort-v1'; WF='.github/workflows/fleet-rehearsal.yml'; MAN='metadata/f15-public.json'
SCOPE='PUBLIC_STAGING_UNSIGNED_NOT_FOR_RELEASE'
TARGETS=('pglogical', 'powa', 'pldebugger')
MAJORS={'pglogical': (15, 16, 17, 18, 19), 'powa': (15, 16, 17, 18, 19), 'pldebugger': (15, 16, 17, 18, 19)}
PLAN_SHA='461490378a95542f06e5f10acef69df3ec5a681bc91305164803df081018f7d5'
LIMITS={'artifactCapBytes': 8388608, 'linuxTimeoutMin': 10, 'maxEvidenceAgeSeconds': 900, 'retentionDays': 7, 'windowsMaxTimeoutMin': 30, 'windowsParallel': 20}
PREV={'preservedRun': 50776136761, 'preservedHead': 'd83e8ea01ceb06d89532d9759e496cfc3e18158c', 'recoveryRun': 50778654190, 'recoveryHead': '4598a40f2a9cdf376b0f617fb5992079f204f5c7', 'attemptEach': 1, 'slots': [{'extension': 'h3', 'major': 15, 'artifactId': 17427705414, 'artifactName': 'f14-public-h3-pg15-a1', 'sourceRun': 50776136761, 'sourceHead': 'd83e8ea01ceb06d89532d9759e496cfc3e18158c', 'sourceAttempt': 1, 'rawTransportSHA256': '4616703259f22557ccecd22975255d0f79365121a6d4dd1d031f62df73357ad3', 'rawTransportBytes': 122692, 'zipSHA256': '42195da1d37110976d1fbfa49dd96055d2d094d70fb9d00b1c075a7495eb46cd', 'spdxSHA256': '2d3881fd24f410640d0b252a1fb1b565105d451baf28ae0d376e9ca27fc94e3e', 'noticeHashes': {'LICENSE': 'a6cba85bc92e0cff7a450b1d873c0eaa2e9fc96bf472df0247a26bec77bf3ff9', 'LICENSES/H3-CORE-APACHE-2.0': 'c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4', 'NOTICE-h3-core': 'aa869183968dc0173cd1c218e19ec0249e6a18f3bf3e4b52538365715796f04c'}, 'nativeModulesSHA256': {'lib/h3.dll': 'c4eaba0cd38ca4b38b8779f181c88177a52ae966adb0491cad1857c0daf605db'}}, {'extension': 'h3', 'major': 16, 'artifactId': 17427845512, 'artifactName': 'f14-public-h3-pg16-a1', 'sourceRun': 50776136761, 'sourceHead': 'd83e8ea01ceb06d89532d9759e496cfc3e18158c', 'sourceAttempt': 1, 'rawTransportSHA256': '3c41835b77a4caefae87537977069de35341a0dcb3d9120bbacc2942627d1236', 'rawTransportBytes': 123164, 'zipSHA256': '744e83924a623bfe54fb8b9622b70602c627feb1caca6ae1267f809462bb668d', 'spdxSHA256': 'd2c59270ef1b4146e48860e915b325ae8737e448047b045f490b6558202f77cc', 'noticeHashes': {'LICENSE': 'a6cba85bc92e0cff7a450b1d873c0eaa2e9fc96bf472df0247a26bec77bf3ff9', 'LICENSES/H3-CORE-APACHE-2.0': 'c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4', 'NOTICE-h3-core': 'aa869183968dc0173cd1c218e19ec0249e6a18f3bf3e4b52538365715796f04c'}, 'nativeModulesSHA256': {'lib/h3.dll': '8f8828d7251f231899bca8a539c599aa0b06dca0fa8ae37a056358183b43fe8e'}}, {'extension': 'h3', 'major': 17, 'artifactId': 17426704950, 'artifactName': 'f14-public-h3-pg17-a1', 'sourceRun': 50776136761, 'sourceHead': 'd83e8ea01ceb06d89532d9759e496cfc3e18158c', 'sourceAttempt': 1, 'rawTransportSHA256': 'e67b75528ded92811bca90058a8dd92eb50294e32e8af93e73a4d5efb8fef252', 'rawTransportBytes': 123157, 'zipSHA256': 'fd2d907ef113987ca328c18b05d2db9aeae77cae5be7646b0d8162b1198b6826', 'spdxSHA256': '477e8822512ec98e620eb1e0dfb2592967d14e2918b5f03a29dc7154a0af2754', 'noticeHashes': {'LICENSE': 'a6cba85bc92e0cff7a450b1d873c0eaa2e9fc96bf472df0247a26bec77bf3ff9', 'LICENSES/H3-CORE-APACHE-2.0': 'c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4', 'NOTICE-h3-core': 'aa869183968dc0173cd1c218e19ec0249e6a18f3bf3e4b52538365715796f04c'}, 'nativeModulesSHA256': {'lib/h3.dll': '35ed7aab6e4f03a10a6a9d8d4f8cd6e0ff13b7cfa49fa35c602ff26dfe8d2539'}}, {'extension': 'h3', 'major': 18, 'artifactId': 17426552812, 'artifactName': 'f14-public-h3-pg18-a1', 'sourceRun': 50776136761, 'sourceHead': 'd83e8ea01ceb06d89532d9759e496cfc3e18158c', 'sourceAttempt': 1, 'rawTransportSHA256': 'd475de29e3ad035087a616d67bc1e7151bce8941a2484b114bc3fd48d80f002c', 'rawTransportBytes': 123146, 'zipSHA256': 'cf89d44d59a9005bb75650ab91f79562d5e47077dfc55092a6a8e01fdc8f3b3f', 'spdxSHA256': '9fcb93b1f6836571aa0f849c9fd70b5e4ec5232e4187043a85b2c8e23261724a', 'noticeHashes': {'LICENSE': 'a6cba85bc92e0cff7a450b1d873c0eaa2e9fc96bf472df0247a26bec77bf3ff9', 'LICENSES/H3-CORE-APACHE-2.0': 'c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4', 'NOTICE-h3-core': 'aa869183968dc0173cd1c218e19ec0249e6a18f3bf3e4b52538365715796f04c'}, 'nativeModulesSHA256': {'lib/h3.dll': 'dda9084ef3b5846029f4928ea3dc2a08d974195ae8b2d6b55f390eae91ecb312'}}, {'extension': 'h3', 'major': 19, 'artifactId': 17426896970, 'artifactName': 'f14-public-h3-pg19-a1', 'sourceRun': 50776136761, 'sourceHead': 'd83e8ea01ceb06d89532d9759e496cfc3e18158c', 'sourceAttempt': 1, 'rawTransportSHA256': 'a2952899cebfb2e5d3be2dbd530c200c207ef263737de03432d38bcb8e62734c', 'rawTransportBytes': 123155, 'zipSHA256': 'f2a8192c56328c5bcc8cfa85f71ef0a78e1fa9ef3236ae6fe63d135d915ecd81', 'spdxSHA256': '4b8acc51a520d30b8eebb01ba6f7e090dd2da8141f6d54e9db811d157779c0c1', 'noticeHashes': {'LICENSE': 'a6cba85bc92e0cff7a450b1d873c0eaa2e9fc96bf472df0247a26bec77bf3ff9', 'LICENSES/H3-CORE-APACHE-2.0': 'c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4', 'NOTICE-h3-core': 'aa869183968dc0173cd1c218e19ec0249e6a18f3bf3e4b52538365715796f04c'}, 'nativeModulesSHA256': {'lib/h3.dll': 'c80f03e9adf93a81eb8f7808b20f485537e10aeea70cd56956ef18144bb27bd4'}}, {'extension': 'http', 'major': 15, 'artifactId': 17427790606, 'artifactName': 'f14-public-http-pg15-a1', 'sourceRun': 50776136761, 'sourceHead': 'd83e8ea01ceb06d89532d9759e496cfc3e18158c', 'sourceAttempt': 1, 'rawTransportSHA256': '826267ee4e7e7d750c7ff3608357bc8991f3abd4b90e35ee7b4c7f97cdb078a6', 'rawTransportBytes': 307565, 'zipSHA256': 'ab90c8292f65126ec451bbe408ff647140b5c83538563be5a5b37141aa735ebf', 'spdxSHA256': '5e966e0b3aacadbfe0d4905fee121c1edb0f0619feb5207d02909235949bcace', 'noticeHashes': {'LICENSE': '7ba0ea7e6eb66a2d14ee8689bdce819989bd2e4140b812e041587b8083fc55c7', 'LICENSE-curl': '82f2f4427d6545ee5aaac4f0b80428da6cc8ba41c2cf5da3a03680ec327b9681', 'LICENSES/CURL-8.24.0-ISC-INET-NTOP': '6086a3002ae69532c387f26d696af01479b8e9d9757344cc12d5e2ea2c6469bf', 'LICENSES/CURL-8.24.0-ISC-INET-PTON': 'ad2808dc8b823cb15a4656061fd47d079ee6985464a23b2ae70ab2482d0ecc57'}, 'nativeModulesSHA256': {'lib/http.dll': '3dc5346e6a9daa8dd9fdb5ee92dc9f4f0ddcde29c750b8f7db5ae1343389945b'}}, {'extension': 'http', 'major': 16, 'artifactId': 17428890648, 'artifactName': 'f14-http-pg16-recovery-http-pg16-a1', 'sourceRun': 50778654190, 'sourceHead': '4598a40f2a9cdf376b0f617fb5992079f204f5c7', 'sourceAttempt': 1, 'rawTransportSHA256': '6e266d3acbf0ef29ee835ce2d64ee6be1f2aba23538499eb3a822740bbd79240', 'rawTransportBytes': 307278, 'zipSHA256': 'f2a039d8abe92cd2b1974741c06bbe09c3fc8d085e8d19199251765efaf8e4e0', 'spdxSHA256': 'c0eb6fc57f10746a44e464f8797230db620df1edba0bc1958cd2e655bc18e60d', 'noticeHashes': {'LICENSE': '7ba0ea7e6eb66a2d14ee8689bdce819989bd2e4140b812e041587b8083fc55c7', 'LICENSE-curl': '82f2f4427d6545ee5aaac4f0b80428da6cc8ba41c2cf5da3a03680ec327b9681', 'LICENSES/CURL-8.24.0-ISC-INET-NTOP': '6086a3002ae69532c387f26d696af01479b8e9d9757344cc12d5e2ea2c6469bf', 'LICENSES/CURL-8.24.0-ISC-INET-PTON': 'ad2808dc8b823cb15a4656061fd47d079ee6985464a23b2ae70ab2482d0ecc57'}, 'nativeModulesSHA256': {'lib/http.dll': '45406e1eb3bb716dfcdad57cffba64f510ae72998cb22b3c0790faa52b4ca2b2'}}, {'extension': 'http', 'major': 17, 'artifactId': 17426884134, 'artifactName': 'f14-public-http-pg17-a1', 'sourceRun': 50776136761, 'sourceHead': 'd83e8ea01ceb06d89532d9759e496cfc3e18158c', 'sourceAttempt': 1, 'rawTransportSHA256': '341888d95a00aa073aed98083c24b6275aea7772e57fff1ff117889e5c45ad40', 'rawTransportBytes': 307347, 'zipSHA256': '26165684508feb2155a592eb35498e259e32f75debee7e14616a4dafa912dee5', 'spdxSHA256': '33b7c306409afc45ea8a30329ec62451f88cbef9c06de73b9ba7f2bf4220b228', 'noticeHashes': {'LICENSE': '7ba0ea7e6eb66a2d14ee8689bdce819989bd2e4140b812e041587b8083fc55c7', 'LICENSE-curl': '82f2f4427d6545ee5aaac4f0b80428da6cc8ba41c2cf5da3a03680ec327b9681', 'LICENSES/CURL-8.24.0-ISC-INET-NTOP': '6086a3002ae69532c387f26d696af01479b8e9d9757344cc12d5e2ea2c6469bf', 'LICENSES/CURL-8.24.0-ISC-INET-PTON': 'ad2808dc8b823cb15a4656061fd47d079ee6985464a23b2ae70ab2482d0ecc57'}, 'nativeModulesSHA256': {'lib/http.dll': '2777b9d24146fc52c534a0d3d5062833d02032e481f937f0cc22c067a0cdbeab'}}, {'extension': 'http', 'major': 18, 'artifactId': 17426972378, 'artifactName': 'f14-public-http-pg18-a1', 'sourceRun': 50776136761, 'sourceHead': 'd83e8ea01ceb06d89532d9759e496cfc3e18158c', 'sourceAttempt': 1, 'rawTransportSHA256': 'e4ca7d2052695c67f5067c04fdde230ae342cf92bcd70df88082dcb5469234ef', 'rawTransportBytes': 307352, 'zipSHA256': '7e25346bbd5d1dc623cf8d5be933d81f063412ce48af1e7f98eda95e278480d0', 'spdxSHA256': 'a8d01dea9820951f037e72ad5dd10081f484af006564fca16743e35e7ea4ba64', 'noticeHashes': {'LICENSE': '7ba0ea7e6eb66a2d14ee8689bdce819989bd2e4140b812e041587b8083fc55c7', 'LICENSE-curl': '82f2f4427d6545ee5aaac4f0b80428da6cc8ba41c2cf5da3a03680ec327b9681', 'LICENSES/CURL-8.24.0-ISC-INET-NTOP': '6086a3002ae69532c387f26d696af01479b8e9d9757344cc12d5e2ea2c6469bf', 'LICENSES/CURL-8.24.0-ISC-INET-PTON': 'ad2808dc8b823cb15a4656061fd47d079ee6985464a23b2ae70ab2482d0ecc57'}, 'nativeModulesSHA256': {'lib/http.dll': 'a590dff30ced94405667699ef4311999a318ef2cd56565cb143741223a3d693c'}}, {'extension': 'http', 'major': 19, 'artifactId': 17427845655, 'artifactName': 'f14-public-http-pg19-a1', 'sourceRun': 50776136761, 'sourceHead': 'd83e8ea01ceb06d89532d9759e496cfc3e18158c', 'sourceAttempt': 1, 'rawTransportSHA256': '51244375c58b9cfb7639ce5b4aca2aab30e31f539a431bcd9940681b0fdc7601', 'rawTransportBytes': 307428, 'zipSHA256': '63c132eee247529d9d0b13ac53196ba0f4e5e13c4dc2c00228d3542b7fa22cd4', 'spdxSHA256': '364a61fddf62053a657c455b0fb3175ace0b72e500b0bfa0c497e105e53e8cf0', 'noticeHashes': {'LICENSE': '7ba0ea7e6eb66a2d14ee8689bdce819989bd2e4140b812e041587b8083fc55c7', 'LICENSE-curl': '82f2f4427d6545ee5aaac4f0b80428da6cc8ba41c2cf5da3a03680ec327b9681', 'LICENSES/CURL-8.24.0-ISC-INET-NTOP': '6086a3002ae69532c387f26d696af01479b8e9d9757344cc12d5e2ea2c6469bf', 'LICENSES/CURL-8.24.0-ISC-INET-PTON': 'ad2808dc8b823cb15a4656061fd47d079ee6985464a23b2ae70ab2482d0ecc57'}, 'nativeModulesSHA256': {'lib/http.dll': '02eba36996ea88fe1296b5594328b88a6fac34d91940e9f1754f8e8b00e2944f'}}, {'extension': 'odbc_fdw', 'major': 15, 'artifactId': 17427980363, 'artifactName': 'f14-public-odbc_fdw-pg15-a1', 'sourceRun': 50776136761, 'sourceHead': 'd83e8ea01ceb06d89532d9759e496cfc3e18158c', 'sourceAttempt': 1, 'rawTransportSHA256': '688295806160cfd7293fe7d40ae0f14ab1698c14052c2638e63bec41694dc52d', 'rawTransportBytes': 26019, 'zipSHA256': '0faee5ef17a1fe63bb273045d9b77cb8c08c1e4c578302845f519ca5a65115ef', 'spdxSHA256': '49f6de31991d9cd1b43d19281aff41f22e59e768fae591ac87300aaf3e909c02', 'noticeHashes': {'LICENSE': 'faf8bd06943733f181eb43eed094b3717470c8a6b2fb8c378628e26a7ef2a2c4', 'LICENSES/ODBC-FDW-SOURCE-ATTRIBUTION': '4be210f361e7a0e8e57dafa559290e67b07190bf4ab06ecfeae2db926fef9cb6', 'LICENSES/TDS-FDW-LICENSE': '51efd72af7bfc72af133fb44243fd6477220d7cf7b3e28d023e2597d0034a3a3'}, 'nativeModulesSHA256': {'lib/odbc_fdw.dll': 'be316135c4d420fc56701936206db7257601487b2756139114006613d71915b3'}}, {'extension': 'odbc_fdw', 'major': 16, 'artifactId': 17427066694, 'artifactName': 'f14-public-odbc_fdw-pg16-a1', 'sourceRun': 50776136761, 'sourceHead': 'd83e8ea01ceb06d89532d9759e496cfc3e18158c', 'sourceAttempt': 1, 'rawTransportSHA256': '82d4feb3ac075648ec045a735b69b86d3331f1943e0729003bf74e5122d2ea79', 'rawTransportBytes': 26025, 'zipSHA256': '1adf09551eacc4f682e4f7d06c1b07f9fe9bcbdc891600508d654e79c17d0ed1', 'spdxSHA256': 'fa65ae9ee2501de56e801fc28105223a9843df887317b6a91867b03bb4ca70b7', 'noticeHashes': {'LICENSE': 'faf8bd06943733f181eb43eed094b3717470c8a6b2fb8c378628e26a7ef2a2c4', 'LICENSES/ODBC-FDW-SOURCE-ATTRIBUTION': '4be210f361e7a0e8e57dafa559290e67b07190bf4ab06ecfeae2db926fef9cb6', 'LICENSES/TDS-FDW-LICENSE': '51efd72af7bfc72af133fb44243fd6477220d7cf7b3e28d023e2597d0034a3a3'}, 'nativeModulesSHA256': {'lib/odbc_fdw.dll': 'a774efe5b79cf21fc56427b98b33d861915c69b4ad4555a4d00db3f41fb3c13e'}}, {'extension': 'odbc_fdw', 'major': 17, 'artifactId': 17427700554, 'artifactName': 'f14-public-odbc_fdw-pg17-a1', 'sourceRun': 50776136761, 'sourceHead': 'd83e8ea01ceb06d89532d9759e496cfc3e18158c', 'sourceAttempt': 1, 'rawTransportSHA256': 'a344d4b201b8c6f7cd98df5cd6145d6868ee3bfefcd4571a32962d4cbbd8cfc0', 'rawTransportBytes': 25990, 'zipSHA256': '490773180871577240cf3aa1b5bb4539a21886ffb5a284f924d7a360224b6e53', 'spdxSHA256': '70bfafde4878b234e8b597c5389adec93fc9d640de47d77ec491aeddb6c7493b', 'noticeHashes': {'LICENSE': 'faf8bd06943733f181eb43eed094b3717470c8a6b2fb8c378628e26a7ef2a2c4', 'LICENSES/ODBC-FDW-SOURCE-ATTRIBUTION': '4be210f361e7a0e8e57dafa559290e67b07190bf4ab06ecfeae2db926fef9cb6', 'LICENSES/TDS-FDW-LICENSE': '51efd72af7bfc72af133fb44243fd6477220d7cf7b3e28d023e2597d0034a3a3'}, 'nativeModulesSHA256': {'lib/odbc_fdw.dll': '72588a8540d9fab64db5e1e576e4b4b4b7194ceaa73969763ef3cda54ddf83d6'}}, {'extension': 'odbc_fdw', 'major': 18, 'artifactId': 17426649733, 'artifactName': 'f14-public-odbc_fdw-pg18-a1', 'sourceRun': 50776136761, 'sourceHead': 'd83e8ea01ceb06d89532d9759e496cfc3e18158c', 'sourceAttempt': 1, 'rawTransportSHA256': 'f169470225ddcc40cde6dacd037cd73aee71df62f0f35094c287be63f9966497', 'rawTransportBytes': 26014, 'zipSHA256': 'cf94226ad800b7a514c0bf6e23a2826aa991bfcdd5e5541c35b29272de61e792', 'spdxSHA256': '16bcc7e73f69738ac78f89ab6e6d6be4f14b03f4f46a4d029c6b47bc7f498f4b', 'noticeHashes': {'LICENSE': 'faf8bd06943733f181eb43eed094b3717470c8a6b2fb8c378628e26a7ef2a2c4', 'LICENSES/ODBC-FDW-SOURCE-ATTRIBUTION': '4be210f361e7a0e8e57dafa559290e67b07190bf4ab06ecfeae2db926fef9cb6', 'LICENSES/TDS-FDW-LICENSE': '51efd72af7bfc72af133fb44243fd6477220d7cf7b3e28d023e2597d0034a3a3'}, 'nativeModulesSHA256': {'lib/odbc_fdw.dll': 'c8bd8cd5e12fcacc38992e7e201f0019a356e76c6df6a0323d8ea93cb2f8545c'}}, {'extension': 'odbc_fdw', 'major': 19, 'artifactId': 17425759764, 'artifactName': 'f14-public-odbc_fdw-pg19-a1', 'sourceRun': 50776136761, 'sourceHead': 'd83e8ea01ceb06d89532d9759e496cfc3e18158c', 'sourceAttempt': 1, 'rawTransportSHA256': '13f0d917dce9a8a3cbfc0bcd0dff06dce55ddefa87278d0bb3d6297c4f17f1c2', 'rawTransportBytes': 26025, 'zipSHA256': 'a021d5fdb1a860772e051e690a6899e542c71a80e427bf1ed57648a19da3b054', 'spdxSHA256': 'e94c9766832c7b5cb885a9b63c6b68c016d3f43ff1efee98911ac9055597d203', 'noticeHashes': {'LICENSE': 'faf8bd06943733f181eb43eed094b3717470c8a6b2fb8c378628e26a7ef2a2c4', 'LICENSES/ODBC-FDW-SOURCE-ATTRIBUTION': '4be210f361e7a0e8e57dafa559290e67b07190bf4ab06ecfeae2db926fef9cb6', 'LICENSES/TDS-FDW-LICENSE': '51efd72af7bfc72af133fb44243fd6477220d7cf7b3e28d023e2597d0034a3a3'}, 'nativeModulesSHA256': {'lib/odbc_fdw.dll': '5226cff993a6bb71ac2c959af6162ed6ed59d1a4bfc946f47954776d61e178c7'}}, {'extension': 'roaringbitmap', 'major': 15, 'artifactId': 17426323580, 'artifactName': 'f14-public-roaringbitmap-pg15-a1', 'sourceRun': 50776136761, 'sourceHead': 'd83e8ea01ceb06d89532d9759e496cfc3e18158c', 'sourceAttempt': 1, 'rawTransportSHA256': '6e74bd7fb4ae0197828e280653f11361b9e40cce802f16c143aecaf81e8921f8', 'rawTransportBytes': 152455, 'zipSHA256': '1e69585b32fe94365ab0046b8bd31402a879991accb27895e6dbab2c372b39aa', 'spdxSHA256': '04088489aff17190c6043367b174ce76e456615a0dfbc5eed3a3adec241d33d1', 'noticeHashes': {'LICENSE': 'b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1', 'LICENSES/CROARING-5.2.2-LICENSE': 'f8e1f16a3f22e001b44ae9b12625420b9a0c4dbb7ec0e9f83b6a3d38a9525411', 'LICENSES/CROARING-ISADETECTION-BSD-NOTICE': '204bbed08ddeeecb362b4da36d3479a0167b7356a9d6024a24f9833affbe228a'}, 'nativeModulesSHA256': {'lib/roaringbitmap.dll': '3045613016dea0938459ed2c7c956ecfa58de0c1b95b126b149ac38a012cdb91'}}, {'extension': 'roaringbitmap', 'major': 16, 'artifactId': 17426273332, 'artifactName': 'f14-public-roaringbitmap-pg16-a1', 'sourceRun': 50776136761, 'sourceHead': 'd83e8ea01ceb06d89532d9759e496cfc3e18158c', 'sourceAttempt': 1, 'rawTransportSHA256': 'c228f3f1e31cda4f182602d3db13060591cd7cfca27b6c0440c11f598800b1b0', 'rawTransportBytes': 152422, 'zipSHA256': '61324587f036df515644a9ebe1efaf667d70d41c01a8ec136081ba636afb6e9b', 'spdxSHA256': '77779c4f56b18cff5ddf19289cb8b7ba8410670d24e9faa729b13de72c9bcf0d', 'noticeHashes': {'LICENSE': 'b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1', 'LICENSES/CROARING-5.2.2-LICENSE': 'f8e1f16a3f22e001b44ae9b12625420b9a0c4dbb7ec0e9f83b6a3d38a9525411', 'LICENSES/CROARING-ISADETECTION-BSD-NOTICE': '204bbed08ddeeecb362b4da36d3479a0167b7356a9d6024a24f9833affbe228a'}, 'nativeModulesSHA256': {'lib/roaringbitmap.dll': '09de97ae24cdf1f9befb8be1d815fcdc8b3320cec83f43e638c869c23fae7ae6'}}, {'extension': 'roaringbitmap', 'major': 17, 'artifactId': 17425794493, 'artifactName': 'f14-public-roaringbitmap-pg17-a1', 'sourceRun': 50776136761, 'sourceHead': 'd83e8ea01ceb06d89532d9759e496cfc3e18158c', 'sourceAttempt': 1, 'rawTransportSHA256': '28323250f540d9517efaffd875031f5b5fc30b81160e0ff92a562e79ef5fd8f9', 'rawTransportBytes': 152447, 'zipSHA256': '3f46fe7f2e566ff491f7032854944674bad846dab4addab6b3fbde9b7223aa62', 'spdxSHA256': '26dcb504912402ae6d4df463ff8a5410f609ef34d4bea01a8ea59954b1e48ce1', 'noticeHashes': {'LICENSE': 'b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1', 'LICENSES/CROARING-5.2.2-LICENSE': 'f8e1f16a3f22e001b44ae9b12625420b9a0c4dbb7ec0e9f83b6a3d38a9525411', 'LICENSES/CROARING-ISADETECTION-BSD-NOTICE': '204bbed08ddeeecb362b4da36d3479a0167b7356a9d6024a24f9833affbe228a'}, 'nativeModulesSHA256': {'lib/roaringbitmap.dll': 'b57cf7fbab47da7e312467518238b25045b1c6a5f3503b7336edaac26cad22a4'}}, {'extension': 'roaringbitmap', 'major': 18, 'artifactId': 17427181657, 'artifactName': 'f14-public-roaringbitmap-pg18-a1', 'sourceRun': 50776136761, 'sourceHead': 'd83e8ea01ceb06d89532d9759e496cfc3e18158c', 'sourceAttempt': 1, 'rawTransportSHA256': '2bf7d25efd18c59e15a565e7dfa3d8ebb59ae494d40e532f1e71dd1983f4986d', 'rawTransportBytes': 152470, 'zipSHA256': '38ea9f4afc1b069ae536d72a9dfb796dd35dea23aa3ff842603b0963f0833ac5', 'spdxSHA256': '622f5274ef2ec85d3a3d80033887221baa8bf509b5877bf69be98d74526b82b6', 'noticeHashes': {'LICENSE': 'b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1', 'LICENSES/CROARING-5.2.2-LICENSE': 'f8e1f16a3f22e001b44ae9b12625420b9a0c4dbb7ec0e9f83b6a3d38a9525411', 'LICENSES/CROARING-ISADETECTION-BSD-NOTICE': '204bbed08ddeeecb362b4da36d3479a0167b7356a9d6024a24f9833affbe228a'}, 'nativeModulesSHA256': {'lib/roaringbitmap.dll': '0d2b95b01b8bfd5d87859f9f469cf0f58164ee6ef5cbab63ba695d09acb665fd'}}, {'extension': 'roaringbitmap', 'major': 19, 'artifactId': 17426074287, 'artifactName': 'f14-public-roaringbitmap-pg19-a1', 'sourceRun': 50776136761, 'sourceHead': 'd83e8ea01ceb06d89532d9759e496cfc3e18158c', 'sourceAttempt': 1, 'rawTransportSHA256': '665f2eb89b1ad833ae927f756d624bfa2f79877eb28d7d54bc2aa31d59962128', 'rawTransportBytes': 152199, 'zipSHA256': 'd06339eaf4bd3776419fc7e55362779f79dad3562a99e70abc118283cf1cd46d', 'spdxSHA256': 'f9df4b74d00098ff05e3a96941b193cfe4ecaa62d74c4d74e4afa1a7242be58d', 'noticeHashes': {'LICENSE': 'b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1', 'LICENSES/CROARING-5.2.2-LICENSE': 'f8e1f16a3f22e001b44ae9b12625420b9a0c4dbb7ec0e9f83b6a3d38a9525411', 'LICENSES/CROARING-ISADETECTION-BSD-NOTICE': '204bbed08ddeeecb362b4da36d3479a0167b7356a9d6024a24f9833affbe228a'}, 'nativeModulesSHA256': {'lib/roaringbitmap.dll': '5b2d650b42caa70014f3af8b47c7715858e0db24387fbc11e3dd3a1f6e7b57fc'}}]}
ACTOR='ShutenOishi'
KEYS=set('schema checkedAt evidenceSHA256 repo repoId private visibility purpose commit tree workflowSHA256 manifestSHA256 cohort activeOrQueuedRuns matchingRunCount actionPolicyVerified standardGitHubHostedOnly noCustomSecretVariablesEnvironments noPaidFeatures budgetNoExtraChargeConfirmed f14VerifiedReportSHA256'.split())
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
 if sha is not None:need(H(b)==sha,'wrong exact F15 manifest hash')
 m=json.loads(b,object_pairs_hook=strict)
 need(m['schema']=='pgextwin.f15-public/v1' and m['scope']==SCOPE and m['repo']==REPO and m['repoId']==REPO_ID and m['ref']==REF
      and m['previousF14']==PREV and m['planSHA256']==PLAN_SHA and tuple(x['extension'] for x in m['targets'])==TARGETS and
      m['limits']==LIMITS,'wrong F15 cohort or bounds')
 need(target in TARGETS,'only exact F15 targets are allowed')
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
 need(isinstance(d,dict) and set(d)==KEYS and d['schema']=='pgextwin.f15-public-readback/v1' and
      (d['repo'],d['repoId'],d['visibility'],d['purpose'],d['cohort'])==(REPO,REPO_ID,'public',SCOPE,'f15-cohort')
      and d['private'] is False,'wrong Public preflight identity')
 need((d['commit'],d['tree'],d['workflowSHA256'],d['manifestSHA256'])==(head,tree,H((root/WF).read_bytes()),H((root/MAN).read_bytes())),
      'receipt is not tied to exact Public commit/tree/workflow')
 t=dt.datetime.fromisoformat(d['checkedAt'].replace('Z','+00:00'))
 need(t.tzinfo is not None and 0<=(now-t).total_seconds()<=LIMITS['maxEvidenceAgeSeconds'] and
      hashish(d['evidenceSHA256']) and hashish(d['f14VerifiedReportSHA256']),'missing original evidence hash or stale receipt')
 need(integer(d['activeOrQueuedRuns'],0,0) and integer(d['matchingRunCount'],0,0) and
      all(d[k] is True for k in ('actionPolicyVerified','standardGitHubHostedOnly','noCustomSecretVariablesEnvironments',
          'noPaidFeatures','budgetNoExtraChargeConfirmed')),'duplicate/active Run or standard free/no-secrets policy not verified')
 return m,p
def actual_history(f,want):
 need(H(f.read_bytes())==want,'F14 two-run originals report SHA differs')
 r=read(f)
 need(r.get('schema')=='pgextwin.f14-rehearsal-cohort/v1' and r['windows20of20'] is True and r['releaseAuthorized'] is False and
      (r['preservedRun'],r['preservedRunConclusion'],r['recoveryRun'],r['recoveryRunConclusion'],r['recoveryAttempt'])==
      (PREV['preservedRun'],'failure',PREV['recoveryRun'],'success',1),'wrong preserved failure and successful recovery identity')
 q=r['slots']; fields=tuple(PREV['slots'][0])
 need(len(q)==20 and len({v['artifactId'] for v in q})==20 and
      sorted(({k:x[k] for k in fields} for x in q),key=lambda x:(x['extension'],x['major']))==PREV['slots'],
      'wrong originals, subjects, digest or source runs in F14 19+1')
 need(all(x['nativeArchitecture']=='AMD64' and x['publishable'] is False for x in q),'wrong predecessor rehearsal authorization')
def matrix(d,data):
 v={}
 for l in data.splitlines():
  k,eq,x=l.partition('=');need(bool(eq) and re.fullmatch('[a-z_]+',k) and k not in v,'ambiguous resolver output');v[k]=x
 n=d['extension'];repo=next(iter(d['lanes'].values()))['upstream']['repository']; mode=d['sourceMode']
 need(v['extension_name']==n and v['upstream_host']=='github.com' and v['upstream_repository']==repo and
      v['verify_upstream_license']=='true' and v['upstream_mode']==('perPostgresql' if mode=='per-postgresql' else 'uniform') and
      v['license_mode']==('perPostgresql' if mode=='per-postgresql' else 'uniform'),'wrong resolver repository or per-PG mode')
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
 links=d['upstreamLinks']
 g=lambda *args:subprocess.check_output(['git','-C',str(up),*args],timeout=15)
 # A fixed README link from a reviewed Git tree is not a generic symlink or a package input.
 allowed={'pglogical':('README.md','docs/README.md','docs/README.md'),
          'pldebugger':('.github/README.md','../README-pldebugger.md','README-pldebugger.md')}
 need(len(links)==(1 if n in allowed else 0),'unexpected Git documentation-link count')
 for name,item in links.items():
  dest=item['path'];raw=item['linkValue']
  need((name,raw,dest)==allowed[n] and item['targetSHA256']==d['upstreamFilesSHA256'][dest],'unreviewed documentation link')
  for key,mode,blob in [(name,'120000',item['gitBlob']),(dest,'100644',item['targetBlob'])]:
   need(g('ls-tree','-z','HEAD','--',key)==f'{mode} blob {blob}\t{key}\0'.encode('ascii') and
        g('ls-files','-z','--stage','--',key)==f'{mode} {blob} 0\t{key}\0'.encode('ascii'),'unexpected documentation Git mode, blob or index')
  need(g('cat-file','blob',item['gitBlob'])==raw.encode('ascii') and
       H(g('cat-file','blob',item['targetBlob']))==item['targetSHA256'],'unexpected documentation link blob contents')
  p=up/name; safe=worktree_plain(up,dest)
  # Source parent must not be a symlink or reparse point, even for an allowed leaf.
  for a in p.relative_to(up).parents:
   i=(up/a).lstat()
   need(stat.S_ISDIR(i.st_mode) and not (getattr(i,'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',1024)),
        'unexpected documentation-link parent')
  if p.is_symlink():need(os.readlink(p)==raw and p.resolve(strict=True)==safe,'unexpected documentation symlink target')
  else:need(worktree_plain(up,name).read_bytes()==raw.encode('ascii'),'unexpected Windows documentation-link placeholder')
 expected={'pglogical_dump':'f66606d71788d58f0c50136adbd8064ec86afadf'} if n=='pglogical' else {}
 need(d['unpopulatedGitlinks']==expected,'unreviewed source gitlink')
 for p,b in expected.items():
  need(g('ls-tree','-z','HEAD','--',p)==f'160000 commit {b}\t{p}\0'.encode() and
       g('ls-files','-z','--stage','--',p)==f'160000 {b} 0\t{p}\0'.encode(),'changed excluded submodule pin')
  q=up/p
  if q.exists() or q.is_symlink():
   i=q.lstat()
   need(stat.S_ISDIR(i.st_mode) and not (getattr(i,'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',1024))
        and not any(q.iterdir()),'unused pglogical_dump must not be populated')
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
   b=f.read(n);need((len(b),H(b)) in {(z0['lfBytes'],z0['lfSHA256']),(z0['windowsBytes'],z0['windowsSHA256'])},'generated pglogical control differs: '+n)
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
   s.add_argument('--receipt',type=Path,required=True);s.add_argument('--evidence',type=Path,required=True);s.add_argument('--f14-verified-report',type=Path,required=True)
  if op=='package':s.add_argument('--major',type=int,required=True);s.add_argument('--dist',type=Path,required=True)
 q=a.parse_args();cfg=q.root.resolve();env=os.environ;now=dt.datetime.now(dt.timezone.utc)
 if q.op=='inputs':
  _,d=declaration(cfg,q.extension,q.manifest_sha)
  if q.upstream:
   need(q.major in MAJORS[q.extension],'upstream verification requires that exact PG major');verify_upstream(d,q.upstream,q.major)
  print('F15_PUBLIC_INPUTS_OK')
 elif q.op=='capsule':
  r=read(q.receipt);m,d=preflight(cfg,q.extension,r,now)
  need(H(q.evidence.read_bytes())==r['evidenceSHA256'],'latest readback evidence hash mismatch');actual_history(q.f14_verified_report,r['f14VerifiedReportSHA256'])
  print(base64.urlsafe_b64encode(normal(r)).decode().rstrip('='))
 elif q.op=='plan':
  declaration(cfg,q.extension,q.manifest_sha)
  r=parse_capsule(env['PREFLIGHT_CAPSULE']);m,d=preflight(cfg,q.extension,r,now,env['GITHUB_SHA'])
  all_rows=[]
  for n in TARGETS:
   _,target=declaration(cfg,n,q.manifest_sha)
   all_rows.extend(matrix(target,(q.resolved_dir/(n+'.env')).read_text(encoding='utf-8-sig')))
  need(len(all_rows)==len(set((x['extension'],x['major']) for x in all_rows))==15,'not exactly the fixed 15 source-reviewed Windows slots')
  with q.output.open('a',encoding='utf-8',newline='\n') as o:
   o.write('matrix='+json.dumps({'include':all_rows},separators=(',',':'))+'\n')
  print(json.dumps(dict(cohort='f15-cohort',windowsSlots=len(all_rows),publicStandardRunnersOnly=True,receiptSHA256=H(normal(r)),publishable=False)))
 else:print(json.dumps(package(cfg,q.extension,q.major,q.dist,env),sort_keys=True))
if __name__=='__main__':
 try:main()
 except (KeyError,ValueError,TypeError,ArithmeticError,OSError,subprocess.SubprocessError,zipfile.BadZipFile) as e:sys.exit('DENIED: '+str(e))
