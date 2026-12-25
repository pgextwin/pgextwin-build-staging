#!/usr/bin/env python3
"""Public F16 standard hosted unsigned rehearsals; one target only; never publication authorization."""
import stat,argparse,base64,datetime as dt,hashlib,json,os,re,struct,subprocess,sys,zipfile
from decimal import Decimal as D
from pathlib import Path
REPO='pgextwin/pgextwin-build-staging'; REPO_ID=1504524330
REF='refs/heads/rehearsal/f16-public-policy-audit-v1'; WF='.github/workflows/fleet-rehearsal.yml'; MAN='metadata/f16-public.json'
SCOPE='PUBLIC_STAGING_UNSIGNED_NOT_FOR_RELEASE'
TARGETS=('credcheck', 'pg_tle', 'pgaudit', 'set_user')
MAJORS={'credcheck': (15, 16, 17, 18, 19), 'pg_tle': (15, 16, 17, 18, 19), 'pgaudit': (15, 16, 17, 18, 19), 'set_user': (15, 16, 17, 18, 19)}
PLAN_SHA='461490378a95542f06e5f10acef69df3ec5a681bc91305164803df081018f7d5'
LIMITS={'artifactCapBytes': 8388608, 'linuxTimeoutMin': 10, 'maxEvidenceAgeSeconds': 900, 'retentionDays': 7, 'windowsMaxTimeoutMin': 30, 'windowsParallel': 20}
PREV={'run': 50781184665, 'head': 'b35f99e45b8dc0c6ff5d4a3a2e456a49d202ae47', 'attempt': 1, 'slots': [{'extension': 'pglogical', 'major': 15, 'artifactId': 17427934929, 'artifactName': 'f15-public-pglogical-pg15-a1', 'rawTransportBytes': 155728, 'rawTransportSHA256': 'f138c6e34b380353fdba68ede11f770833faf1676a8d7fcc25da7a8a7447bffb', 'zipSHA256': '2feee456d37e98fc077b5759ee496c65a0ad400bea0e36a036c7df3280844ba6', 'spdxSHA256': '25e6db06509fbb11e69102c9acd92b1aad334400e25469ec2e3e89f12963a182', 'noticeHashes': {'COPYRIGHT': '24cfc70cf16b3a23242c49ffce39510683bdd48cbedb8a46fe03976ee5f5c21e', 'POSTGRESQL-COPYRIGHT': '3d6af92ff8a4c2cdf69afb1cf44edea727922f5cd0cf8b5f72b11cdecac8fdfd', 'POSTGRESQL-GETOPT-LONG-NOTICE': '20af6cad0b40c0bc8b333de17adb0dcaef729526eb6dab8bcd3161e93b4d8d2f'}, 'nativeModulesSHA256': {'bin/pglogical_create_subscriber.exe': 'e726a61d26088d6e24bc3532a26a834bcd93b44fac2be0ae1876ca6aa7dcc7f4', 'lib/pglogical.dll': 'f26dd0d9f726f0e7729ff2bcf0d44dd1f3ee50719b6dd91a765e1d8b8a14f9a0', 'lib/pglogical_output.dll': '98ed9e4f3c409b4d908c8a2387ab1f1e3d164d959a32f9e7a813a000735962ae'}}, {'extension': 'pglogical', 'major': 16, 'artifactId': 17428263709, 'artifactName': 'f15-public-pglogical-pg16-a1', 'rawTransportBytes': 155400, 'rawTransportSHA256': 'd5b68c758b2d61eeb2cb2b9e9cb34a34f804af91baaca7d2b424efb6052ee042', 'zipSHA256': 'f55ef047c2d0d4f8f81c7a55c7c64f39b716625960fc9aa32c422bcbc0e9b746', 'spdxSHA256': '45a44ba4d138a2aab650ab44a4a9a7451eb0e029827a8b4d3756a739a9ac0aa0', 'noticeHashes': {'COPYRIGHT': '24cfc70cf16b3a23242c49ffce39510683bdd48cbedb8a46fe03976ee5f5c21e', 'POSTGRESQL-COPYRIGHT': '3d6af92ff8a4c2cdf69afb1cf44edea727922f5cd0cf8b5f72b11cdecac8fdfd', 'POSTGRESQL-GETOPT-LONG-NOTICE': '20af6cad0b40c0bc8b333de17adb0dcaef729526eb6dab8bcd3161e93b4d8d2f'}, 'nativeModulesSHA256': {'bin/pglogical_create_subscriber.exe': '4f49ecba08a358bf0dd63542c35a142661b20c4c146200c1ecfad15a79858cc3', 'lib/pglogical.dll': 'a990c2c027d8745f2f315b15c201319c3fea7fdbb4ef3876cba0ef8ab4e59947', 'lib/pglogical_output.dll': '555a885d4f873b6d74baf2375e248319c0d7da3cbb4476d20ca9fac20521a30a'}}, {'extension': 'pglogical', 'major': 17, 'artifactId': 17428034351, 'artifactName': 'f15-public-pglogical-pg17-a1', 'rawTransportBytes': 155245, 'rawTransportSHA256': 'eed55c571584091b6167a76f6f20a3ea61b4b846a7814ae84e7a7a339b987172', 'zipSHA256': '8337300e22ec3dbd11c557ddcc8337229f1f27becb675395a940ddeb8855c2d9', 'spdxSHA256': 'e4dc625546f2b83057e631351b2f059b548f2b1437ebd32feca9ad53eadb3f02', 'noticeHashes': {'COPYRIGHT': '24cfc70cf16b3a23242c49ffce39510683bdd48cbedb8a46fe03976ee5f5c21e', 'POSTGRESQL-COPYRIGHT': '3d6af92ff8a4c2cdf69afb1cf44edea727922f5cd0cf8b5f72b11cdecac8fdfd', 'POSTGRESQL-GETOPT-LONG-NOTICE': '20af6cad0b40c0bc8b333de17adb0dcaef729526eb6dab8bcd3161e93b4d8d2f'}, 'nativeModulesSHA256': {'bin/pglogical_create_subscriber.exe': 'f454fbec4500615cae9c6bc73f8eefa94ab5acbfecd14dc71686d6874b057d10', 'lib/pglogical.dll': '478fb1f34138d68a64b19772b2712eb67fc93c2db95eab26f9fa24ec73cab2c3', 'lib/pglogical_output.dll': 'b7d10f216f238c25f0b17e55d76428dfd5d3bf060048525bb0802d31ea213c3e'}}, {'extension': 'pglogical', 'major': 18, 'artifactId': 17428139838, 'artifactName': 'f15-public-pglogical-pg18-a1', 'rawTransportBytes': 155630, 'rawTransportSHA256': '644d8ab071285203f85d9bc98027b9af25a9d2aaeb58429ce62bf7130497beef', 'zipSHA256': 'a5aa52056574ff45ee876bb0a1cc7128cf3283446649cf0e7f4b5c648de8f137', 'spdxSHA256': 'ccba14a98b911357a95e4a89044b4e43bbf034c4fa74741f07310d3fd4c34e5c', 'noticeHashes': {'COPYRIGHT': '24cfc70cf16b3a23242c49ffce39510683bdd48cbedb8a46fe03976ee5f5c21e', 'POSTGRESQL-COPYRIGHT': '3d6af92ff8a4c2cdf69afb1cf44edea727922f5cd0cf8b5f72b11cdecac8fdfd', 'POSTGRESQL-GETOPT-LONG-NOTICE': '20af6cad0b40c0bc8b333de17adb0dcaef729526eb6dab8bcd3161e93b4d8d2f'}, 'nativeModulesSHA256': {'bin/pglogical_create_subscriber.exe': '345eb5e652b6c4fe5503975fd2534c8fd40c9009706da746113d23e5b920de64', 'lib/pglogical.dll': 'c1fa213f99e4e8d4268ed4ebdf26c0639ccd6916bf7c30a482ba194c84f4d222', 'lib/pglogical_output.dll': 'b8935463cdcfca8bbffe9c13068d47c723fcd789628b585b9dfdc493da2f17b5'}}, {'extension': 'pglogical', 'major': 19, 'artifactId': 17430045449, 'artifactName': 'f15-public-pglogical-pg19-a1', 'rawTransportBytes': 156710, 'rawTransportSHA256': 'a2472f9c99a27ac125617657a85e9785f98fbed3d06b2bd396e1d3ebfd30c29f', 'zipSHA256': '90fa4fb06098c94f42d9f2ff4e271f1340c242c13f8987bf23b24ea749842a9f', 'spdxSHA256': 'c6a658fa03104d620116efc63fec7098aba1a00cd3753abe2945256b919e705f', 'noticeHashes': {'COPYRIGHT': '24cfc70cf16b3a23242c49ffce39510683bdd48cbedb8a46fe03976ee5f5c21e', 'POSTGRESQL-COPYRIGHT': '3d6af92ff8a4c2cdf69afb1cf44edea727922f5cd0cf8b5f72b11cdecac8fdfd', 'POSTGRESQL-GETOPT-LONG-NOTICE': '20af6cad0b40c0bc8b333de17adb0dcaef729526eb6dab8bcd3161e93b4d8d2f'}, 'nativeModulesSHA256': {'bin/pglogical_create_subscriber.exe': 'a38e0b623e1b75e70f1211ff38989ca48912904c2706c3221c1fa25a55061e7c', 'lib/pglogical.dll': 'c6833c8c9ab0fe22229811df3dae46c1ee1f11627be2669c64dd683c87fb9a33', 'lib/pglogical_output.dll': '8a4a14864212f39f16f2f8f116906948f3d9164f08b09a64db013d587431ffe9'}}, {'extension': 'pldebugger', 'major': 15, 'artifactId': 17429467849, 'artifactName': 'f15-public-pldebugger-pg15-a1', 'rawTransportBytes': 42897, 'rawTransportSHA256': '730cc9e6ec338f6d6522da62e16159a994b32d200270cbabf4ea5dbfe97b377e', 'zipSHA256': 'e9480806391920f8f94b6951a5e785d5d3db2850cc2e2d4451b7b063d19c6219', 'spdxSHA256': '7a6980ab0153834fc32d343cd5dadf339b87f61d41c1f145ba5ce478a540669d', 'noticeHashes': {'LICENSE': 'bae466ac8d7100c304fe76632ccc627203a3897d3f7166f3cce00fb9df8c2074', 'UPSTREAM-LICENSE-NOTICE': '8fff3d8493544a42eb65beeecfc29557f7e41fa4f163f77c8dd300d28757423a'}, 'nativeModulesSHA256': {'lib/plugin_debugger.dll': 'b1bd16f1b8c5d3c153615ac3f366813c22e527901ae9e2f0301ba6c59ac64a45'}}, {'extension': 'pldebugger', 'major': 16, 'artifactId': 17429127233, 'artifactName': 'f15-public-pldebugger-pg16-a1', 'rawTransportBytes': 42908, 'rawTransportSHA256': 'ef8c0321535d48124200f91dabb607de346837f85a027341c4b6d32be3398bd9', 'zipSHA256': '58a251e685f6a09316e6a8c789a3cb5e7593c3c1b59b6e2728012507c10357b6', 'spdxSHA256': 'f902a5cf9db6fedaa6b00fa273603b9e417699fc03b88ab580843588e612b103', 'noticeHashes': {'LICENSE': 'bae466ac8d7100c304fe76632ccc627203a3897d3f7166f3cce00fb9df8c2074', 'UPSTREAM-LICENSE-NOTICE': '8fff3d8493544a42eb65beeecfc29557f7e41fa4f163f77c8dd300d28757423a'}, 'nativeModulesSHA256': {'lib/plugin_debugger.dll': '083b1a63f471facabc28fc72596b0f8089a6ba11055a038b1574aa2b0e4327b1'}}, {'extension': 'pldebugger', 'major': 17, 'artifactId': 17428188740, 'artifactName': 'f15-public-pldebugger-pg17-a1', 'rawTransportBytes': 42905, 'rawTransportSHA256': '23f61b7b2c48fd2694624115fc26b815d27307c8597885576753463c5f7da2c0', 'zipSHA256': 'f73e77880633f663e6dacd2b75b482d6e835d8a35488b9f5289fccdcee9a0461', 'spdxSHA256': '0d773492ee06cfae72ef198c8aa3935c7bf4f00f675d6dc9f10ed8307ea72fb8', 'noticeHashes': {'LICENSE': 'bae466ac8d7100c304fe76632ccc627203a3897d3f7166f3cce00fb9df8c2074', 'UPSTREAM-LICENSE-NOTICE': '8fff3d8493544a42eb65beeecfc29557f7e41fa4f163f77c8dd300d28757423a'}, 'nativeModulesSHA256': {'lib/plugin_debugger.dll': 'd73d4ad90eabe7ac0a14069a45fb7711f718b6963d931c0662684acb5a3575cf'}}, {'extension': 'pldebugger', 'major': 18, 'artifactId': 17429960431, 'artifactName': 'f15-public-pldebugger-pg18-a1', 'rawTransportBytes': 43015, 'rawTransportSHA256': 'b1a6a2a1b86096b59d45b8cd1246b08a7bc4956d134de7779f5094e63c94a30f', 'zipSHA256': 'bc0f635690031b991ea3df92326a0b005940eb697d6360a26aebbbe234e5f4e7', 'spdxSHA256': 'f88418b80acf3500995214c5e43b5c4b701367d9822789b87711fd585ebed018', 'noticeHashes': {'LICENSE': 'bae466ac8d7100c304fe76632ccc627203a3897d3f7166f3cce00fb9df8c2074', 'UPSTREAM-LICENSE-NOTICE': '8fff3d8493544a42eb65beeecfc29557f7e41fa4f163f77c8dd300d28757423a'}, 'nativeModulesSHA256': {'lib/plugin_debugger.dll': '32f988655b82af9b7420a49391dd69bdeff67da3a9d3dc10e74754ef55901384'}}, {'extension': 'pldebugger', 'major': 19, 'artifactId': 17429236702, 'artifactName': 'f15-public-pldebugger-pg19-a1', 'rawTransportBytes': 42986, 'rawTransportSHA256': 'fdbac86369ec5c4261e06aa2974bee3ce1f8c627b0ff05c38ce607b3197be40a', 'zipSHA256': '3e7a3765d6480b5a947c1a7881f193f8f9ea2374b82004e84ccb61f8e1a238a5', 'spdxSHA256': 'b8fd4ecc3706cecc73d5187058a7895ed0e221ecfd92b841087422b62569d3e6', 'noticeHashes': {'LICENSE': 'bae466ac8d7100c304fe76632ccc627203a3897d3f7166f3cce00fb9df8c2074', 'UPSTREAM-LICENSE-NOTICE': '8fff3d8493544a42eb65beeecfc29557f7e41fa4f163f77c8dd300d28757423a'}, 'nativeModulesSHA256': {'lib/plugin_debugger.dll': '30b375cb16147bd8b935d88f5b1dfd4c43f0287deae3e7d844973f8ac1789ec7'}}, {'extension': 'powa', 'major': 15, 'artifactId': 17428408222, 'artifactName': 'f15-public-powa-pg15-a1', 'rawTransportBytes': 411526, 'rawTransportSHA256': '26f4aa1fe4cbcb1bf61e4a8510196767bc02f9f68a1eadb2bc455366f7aab986', 'zipSHA256': '946a66d942ed70840b1c269e7096747199f1b3577f278a9418d0a2291b191eff', 'spdxSHA256': 'e24e5a64b74b0664ff6c4c8826392042f55085930ab6a8edf72c07fc68de2d95', 'noticeHashes': {'LICENSE': '506cf153873e7272f208155f82be72a857dd87a51860331116174fdfa2049907'}, 'nativeModulesSHA256': {'lib/powa.dll': '7fc3cff1306b2d1f5d0973bd1dae6b084789db7e5b446ff366dc2a3cfe03b01c'}}, {'extension': 'powa', 'major': 16, 'artifactId': 17429635741, 'artifactName': 'f15-public-powa-pg16-a1', 'rawTransportBytes': 411517, 'rawTransportSHA256': 'fb86baad14da2a32c410c9e0b8e736db9942389000546fd0bf10e04ef6190a5c', 'zipSHA256': '454c52839186e9b1390c9ff4cddfea2e08175cd0ebd4e5d537a595807f7bdb29', 'spdxSHA256': 'a07409ebfbd29ed4ca16ffbef729dbf7e106b5f2261d006c6f41d5a1f40d22f7', 'noticeHashes': {'LICENSE': '506cf153873e7272f208155f82be72a857dd87a51860331116174fdfa2049907'}, 'nativeModulesSHA256': {'lib/powa.dll': '9fc27d1dcc229375258ad5d6ea94cd6b14a032dad6f8295c5faf757d05a08c2a'}}, {'extension': 'powa', 'major': 17, 'artifactId': 17428109624, 'artifactName': 'f15-public-powa-pg17-a1', 'rawTransportBytes': 411521, 'rawTransportSHA256': '4f4e4be603c08136f579477fc785283298a8e20ab071c67485da59373e6ba7df', 'zipSHA256': 'f858c467ca2339dc53da03b99eb583b398e3d5184efd8135b631c3e8b9ddcd87', 'spdxSHA256': 'c21633ce187567acafee730615fdc9b2c164b8f87934ad563406a41c7bbf88b8', 'noticeHashes': {'LICENSE': '506cf153873e7272f208155f82be72a857dd87a51860331116174fdfa2049907'}, 'nativeModulesSHA256': {'lib/powa.dll': 'a24028e363186f198abab5894ca70ac62724ad00b4d2d1b15c9c89e28af77f15'}}, {'extension': 'powa', 'major': 18, 'artifactId': 17429022121, 'artifactName': 'f15-public-powa-pg18-a1', 'rawTransportBytes': 411508, 'rawTransportSHA256': '955cf71e0faf59f65b214988f483745b75a576b3115867d38f07a05d2b0818da', 'zipSHA256': '02bbaec675a7ad26789d1cdac266ec4a7bdf589b8dca03a3e4f86cb683d5380d', 'spdxSHA256': '0c89abe06dc91eaeb056db125855bfcb5ba0f104180b2c760de09297a6e817d7', 'noticeHashes': {'LICENSE': '506cf153873e7272f208155f82be72a857dd87a51860331116174fdfa2049907'}, 'nativeModulesSHA256': {'lib/powa.dll': '78c40bbed590b2157c2c2b8bc0227770cce7a432a15ce94dbd3b48e5df1d3396'}}, {'extension': 'powa', 'major': 19, 'artifactId': 17429102566, 'artifactName': 'f15-public-powa-pg19-a1', 'rawTransportBytes': 411619, 'rawTransportSHA256': '991223b30c4d0f2a946cc7fdf8d756bcf7a84c28d4fdb05d7dd1941fb9bb4078', 'zipSHA256': '1459852dc40f4783eeb2778643a869f3acbb51d69a51c52c5f4519844c4e3f48', 'spdxSHA256': '287a89ba68d75762fbb577ca31da2f56eb1702c517df273c48c4848909c6c761', 'noticeHashes': {'LICENSE': '506cf153873e7272f208155f82be72a857dd87a51860331116174fdfa2049907'}, 'nativeModulesSHA256': {'lib/powa.dll': 'd9849bcef19b078a722939a0f7527286fcd700553c55b3b55a5f2f2de2c0be6a'}}]}
ACTOR='ShutenOishi'
KEYS=set('schema checkedAt evidenceSHA256 repo repoId private visibility purpose commit tree workflowSHA256 manifestSHA256 cohort activeOrQueuedRuns matchingRunCount actionPolicyVerified standardGitHubHostedOnly noCustomSecretVariablesEnvironments noPaidFeatures budgetNoExtraChargeConfirmed f15VerifiedReportSHA256'.split())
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
 if sha is not None:need(H(b)==sha,'wrong exact F16 manifest hash')
 m=json.loads(b,object_pairs_hook=strict)
 need(m['schema']=='pgextwin.f16-public/v1' and m['scope']==SCOPE and m['repo']==REPO and m['repoId']==REPO_ID and m['ref']==REF
      and m['previousF15']==PREV and m['planSHA256']==PLAN_SHA and tuple(x['extension'] for x in m['targets'])==TARGETS and
      m['limits']==LIMITS,'wrong F16 cohort or bounds')
 need(target in TARGETS,'only exact F16 targets are allowed')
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
 need(isinstance(d,dict) and set(d)==KEYS and d['schema']=='pgextwin.f16-public-readback/v1' and
      (d['repo'],d['repoId'],d['visibility'],d['purpose'],d['cohort'])==(REPO,REPO_ID,'public',SCOPE,'f16-policy-audit')
      and d['private'] is False,'wrong Public preflight identity')
 need((d['commit'],d['tree'],d['workflowSHA256'],d['manifestSHA256'])==(head,tree,H((root/WF).read_bytes()),H((root/MAN).read_bytes())),
      'receipt is not tied to exact Public commit/tree/workflow')
 t=dt.datetime.fromisoformat(d['checkedAt'].replace('Z','+00:00'))
 need(t.tzinfo is not None and 0<=(now-t).total_seconds()<=LIMITS['maxEvidenceAgeSeconds'] and
      hashish(d['evidenceSHA256']) and hashish(d['f15VerifiedReportSHA256']),'missing original evidence hash or stale receipt')
 need(integer(d['activeOrQueuedRuns'],0,0) and integer(d['matchingRunCount'],0,0) and
      all(d[k] is True for k in ('actionPolicyVerified','standardGitHubHostedOnly','noCustomSecretVariablesEnvironments',
          'noPaidFeatures','budgetNoExtraChargeConfirmed')),'duplicate/active Run or standard free/no-secrets policy not verified')
 return m,p
def actual_history(f,want):
 need(H(f.read_bytes())==want,'F15 originals report SHA differs')
 r=read(f)
 need(r.get('schema')=='pgextwin.f15-cohort/v1' and r['rawEvidenceAndOriginalsPassed'] is True and r['releaseAuthorized'] is False and
      (r['run'],r['attempt'],r['sourceHead'])==(PREV['run'],1,PREV['head']),'wrong preceding F15 original Run evidence')
 q=r['slots']; fields=tuple(PREV['slots'][0])
 need(len(q)==15 and len({v['artifactId'] for v in q})==15 and
      sorted(({k:x[k] for k in fields} for x in q),key=lambda x:(x['extension'],x['major']))==PREV['slots'],
      'wrong originals, subjects, or digest in F15')
 need(all(x['nativeArchitecture']=='AMD64' and x['publishable'] is False for x in q),'wrong predecessor rehearsal authorization')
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
   s.add_argument('--receipt',type=Path,required=True);s.add_argument('--evidence',type=Path,required=True);s.add_argument('--f15-verified-report',type=Path,required=True)
  if op=='package':s.add_argument('--major',type=int,required=True);s.add_argument('--dist',type=Path,required=True)
 q=a.parse_args();cfg=q.root.resolve();env=os.environ;now=dt.datetime.now(dt.timezone.utc)
 if q.op=='inputs':
  _,d=declaration(cfg,q.extension,q.manifest_sha)
  if q.upstream:
   need(q.major in MAJORS[q.extension],'upstream verification requires that exact PG major');verify_upstream(d,q.upstream,q.major)
  print('F16_PUBLIC_INPUTS_OK')
 elif q.op=='capsule':
  r=read(q.receipt);m,d=preflight(cfg,q.extension,r,now)
  need(H(q.evidence.read_bytes())==r['evidenceSHA256'],'latest readback evidence hash mismatch');actual_history(q.f15_verified_report,r['f15VerifiedReportSHA256'])
  print(base64.urlsafe_b64encode(normal(r)).decode().rstrip('='))
 elif q.op=='plan':
  declaration(cfg,q.extension,q.manifest_sha)
  r=parse_capsule(env['PREFLIGHT_CAPSULE']);m,d=preflight(cfg,q.extension,r,now,env['GITHUB_SHA'])
  all_rows=[]
  for n in TARGETS:
   _,target=declaration(cfg,n,q.manifest_sha)
   all_rows.extend(matrix(target,(q.resolved_dir/(n+'.env')).read_text(encoding='utf-8-sig')))
  need(len(all_rows)==len(set((x['extension'],x['major']) for x in all_rows))==20,'not exactly the fixed 20 policy and audit slots')
  with q.output.open('a',encoding='utf-8',newline='\n') as o:
   o.write('matrix='+json.dumps({'include':all_rows},separators=(',',':'))+'\n')
  print(json.dumps(dict(cohort='f16-policy-audit',windowsSlots=len(all_rows),publicStandardRunnersOnly=True,receiptSHA256=H(normal(r)),publishable=False)))
 else:print(json.dumps(package(cfg,q.extension,q.major,q.dist,env),sort_keys=True))
if __name__=='__main__':
 try:main()
 except (KeyError,ValueError,TypeError,ArithmeticError,OSError,subprocess.SubprocessError,zipfile.BadZipFile) as e:sys.exit('DENIED: '+str(e))
