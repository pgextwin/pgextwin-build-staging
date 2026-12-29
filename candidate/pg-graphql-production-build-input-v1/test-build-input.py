#!/usr/bin/env python3
"""Static tests use genuine preimages; fixture bytes never become supplied NOTICE."""
import argparse
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import zipfile

HERE=Path(__file__).resolve().parent

def module(name,p):
    spec=importlib.util.spec_from_file_location(name,p)
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

app=module('apply_build',HERE/'apply-build-input.py')
notice=module('supply',app.CENTRAL/'notice-supply.py')
compare=module('closure',HERE/'compare-notice-closure.py')

def sha(raw): return hashlib.sha256(raw).hexdigest()

def zfile(files):
    b=io.BytesIO()
    with zipfile.ZipFile(b,'w') as z:
        for k,v in files.items(): z.writestr(k,v)
    return b.getvalue()

def tests(build,upstream,receipt):
    class Static(unittest.TestCase):
        def test_real_preimages_and_13_refs(self):
            pins=json.loads((app.CENTRAL/'static-license-input.json').read_bytes())
            refs,rows=app.supply.derive_rows(pins,notice.CONFIG,upstream,app.CENTRAL/'static-license-references')
            self.assertEqual(len(rows),13)
            self.assertEqual(len(refs),13)
            self.assertEqual(sum(r.get('origin')=='build' for r in rows),12)
            self.assertEqual(app.INPUT['scopePgMajors'],[15,16,17,18])
            self.assertEqual(app.INPUT['buildBase'],app.git(build,'rev-parse','HEAD'))
            for f,blob in app.INPUT['buildInterfaceBlobs'].items():
                self.assertEqual(app.git(build,'rev-parse','HEAD:'+f),blob)
        def test_absent_original_cannot_apply(self):
            target=build/app.INPUT['targetPath']
            self.assertFalse(target.exists())
            with tempfile.TemporaryDirectory() as empty, self.assertRaises(FileNotFoundError):
                app.apply(build,upstream,app.INPUT['buildBase'],Path(empty))
            self.assertFalse(target.exists())
        def test_existing_real_receipt_rejects_false_text(self):
            with self.assertRaisesRegex(ValueError,'exact historical aggregate'):
                notice.binding(receipt,b'not authentic',notice.PRIOR_HEAD,notice.PRIOR_RUN)
        def test_archive_members_and_digest(self):
            z=zfile({'notice-binding.json':b'{}','THIRD_PARTY_NOTICES.txt':b'fixture'})
            self.assertEqual(notice.archive(z,['notice-binding.json','THIRD_PARTY_NOTICES.txt'],sha(z))['THIRD_PARTY_NOTICES.txt'],b'fixture')
            with self.assertRaisesRegex(ValueError,'digest'):
                notice.archive(z,['notice-binding.json','THIRD_PARTY_NOTICES.txt'],'0'*64)
            with self.assertRaisesRegex(ValueError,'roster'):
                notice.archive(z,['notice-binding.json'],sha(z))
        def test_receipt_binding_and_recovered_original_fixture(self):
            # This in-memory fixture validates the mechanics only. The real input pin remains unchanged.
            body=b'unit fixture only'
            prior=dict(notice.PIN['aggregate'],sha256=sha(body))
            r=json.loads(json.dumps(receipt))
            r['notices']['noticeSha256']=r['staticLicenseSupply']['aggregateSha256']=sha(body)
            with patch.dict(notice.PIN,{'aggregate':prior}):
                binding=notice.binding(r,body,notice.PRIOR_HEAD,notice.PRIOR_RUN)
                r['noticeSupply']={'generatedBodyExported':True,'binding':binding}
                a=zfile({notice.BODY:body,notice.BINDING:notice.encoded(binding)})
                b=zfile({notice.RECEIPT:notice.encoded(r)})
                with tempfile.TemporaryDirectory() as tmp:
                    out=Path(tmp)
                    result=notice.recover(a,b,notice.PRIOR_HEAD,notice.PRIOR_RUN,sha(a),sha(b),out)
                    self.assertTrue(result['persistentAggregateSupplied'])
                    self.assertEqual((out/notice.BODY).read_bytes(),body)
                    self.assertEqual(notice.recover(a,b,notice.PRIOR_HEAD,notice.PRIOR_RUN,sha(a),sha(b),out),result)
                    (out/notice.BODY).write_bytes(b'different')
                    with self.assertRaisesRegex(ValueError,'refusing'):
                        notice.recover(a,b,notice.PRIOR_HEAD,notice.PRIOR_RUN,sha(a),sha(b),out)
        def test_production_adapter_and_existing_test_contract(self):
            raw=(app.CENTRAL/'adapter.ps1').read_bytes()
            actual=app.production_adapter(raw).decode()
            self.assertIn("cargo @('about','generate','--locked','--offline'",actual)
            self.assertIn("cargo @('deny'",actual)
            self.assertIn('compare-notice-closure.py',actual)
            self.assertIn('if ($LASTEXITCODE -ne 0)',actual)
            self.assertIn("PostgreSqlMajor -notin $c.majors",actual)
            subprocess.run(['python','-B',str(build/'scripts/validate-test-contract.py'),'--schema',str(build/'schema/test-contract.schema.json'),'--contract',str(app.CENTRAL/'tests/test-contract.json'),'--extension-config',str(app.CENTRAL/'extension.template.json'),'--repository-root',str(app.CENTRAL)],check=True)
        def test_closure_keeps_licenses_and_identity(self):
            def raw(path,body,name='x'):
                return ('MIT '+json.dumps([{'crate':{'name':name,'version':'1','source':'registry:test','manifest_path':path}}],separators=(',',':'))+'\r\n'+body+'\r\n').encode()
            self.assertEqual(compare.closure(raw('/a','text')),compare.closure(raw('/b','text')))
            self.assertNotEqual(compare.closure(raw('/a','text')),compare.closure(raw('/a','other')))
            self.assertNotEqual(compare.closure(raw('/a','text')),compare.closure(raw('/a','text','y')))
        def test_workflow_only_exact_license_export(self):
            workflow=(app.CENTRAL.parent.parent/'.github/workflows/pg_graphql-win32-probe.yml').read_text()
            probe=(app.CENTRAL.parent/'pg_graphql-win32/probe.ps1').read_text()
            self.assertIn('success() && inputs.supply_notice',workflow)
            self.assertIn('pg-graphql-notice-supply/THIRD_PARTY_NOTICES.txt',workflow)
            self.assertIn('pg-graphql-notice-supply/notice-binding.json',workflow)
            self.assertNotIn('pg-graphql-notice-supply/*',workflow)
            self.assertLess(probe.index("$r.stage='complete';$r.success=$true"),probe.index("'notice-supply.py'"))
            self.assertIn("if (-not $r.cleanup) { $r.success=$false }",probe)
    return unittest.defaultTestLoader.loadTestsFromTestCase(Static)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--build',type=Path,required=True)
    p.add_argument('--upstream',type=Path,required=True)
    p.add_argument('--receipt',type=Path,required=True)
    a=p.parse_args()
    result=unittest.TextTestRunner(verbosity=2).run(tests(a.build,a.upstream,json.loads(a.receipt.read_bytes())))
    raise SystemExit(not result.wasSuccessful())
