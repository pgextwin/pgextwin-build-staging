import copy, importlib.util, io, json, sys, unittest, zipfile
from pathlib import Path

# Run from a clean checkout after applying candidate.patch:
# python <this-file> <clean-root>
root=Path(sys.argv.pop(1)).resolve()
sys.path.insert(0,str(root/"scripts/notice-receipt"))
from receipt import check,emit,schema
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
cap=load("capture",root/"scripts/capture-notice-producer.py")
verify=load("verify",Path(__file__).with_name("verify-clean-notice.py"))

class RouteA(unittest.TestCase):
    def setUp(self):
        self.mr=b'{"name":"h3","adapter":{"path":"adapter.ps1"}}'
        self.ar=b"adapter bytes"
        self.matrix={"major":15,"upstreamCommit":"a"*40}
        self.args=[self.mr,self.ar,self.matrix,"b"*40,"a"*40,"c"*40]
        self.ctx=dict(slot="h3|15",runId=12,attempt=1,job="build",head="a"*40)
    def test_recipe_independent(self):
        result=cap.effective_recipe(*self.args)
        self.assertEqual(result,verify.calc_recipe(*self.args))
        for i,alter in enumerate([self.mr+b" ",self.ar+b"x",dict(self.matrix,major=16),"d"*40,"e"*40,"f"*40]):
            args=self.args.copy();args[i]=alter
            self.assertNotEqual(result[1],verify.calc_recipe(*args)[1])
        args=self.args.copy();args[1]=None
        self.assertIsNone(cap.effective_recipe(*args)[0]["adapterSha256"])
    def test_83_scope_and_receipt_tamper(self):
        slots=schema["properties"]["slot"]["enum"]
        self.assertEqual(len(slots),83);self.assertEqual(len({s.split("|")[0] for s in slots}),17)
        data=io.BytesIO()
        with zipfile.ZipFile(data,"w") as z:z.writestr("LICENSE",b"fixture")
        inner=data.getvalue();digest=verify.sha(inner)
        for slot in slots:
            ext,pg=slot.split("|");ctx=dict(self.ctx,slot=slot)
            run=dict(ctx,version="notice-receipt-v1",repository="pgextwin/build-clean-candidate",
                     workflow=".github/workflows/build-extension.yml",workflowSha="b"*40,mode="normal",purpose="final")
            expected=dict(run=run,recipe=dict(context=ctx,recipeSha256="c"*64),
                          verification=dict(context=ctx,upstreamResult="pass",zipSha256=digest,licenseSetSha256="d"*64),
                          package=dict(context=ctx,zipSha256=digest,artifactId=1,artifactSha256="e"*64,artifactName=f"{ext}-pg{pg}-windows-x64"))
            receipt=emit(**expected);check(receipt,expected,inner)
            for key in ("recipeSha256","zipSha256","artifactSha256","licenseSetSha256"):
                with self.assertRaises(ValueError):check(dict(receipt,**{key:"f"*64}),expected,inner)
            with self.assertRaises(ValueError):check(receipt,expected,inner+b"x")
            bad=copy.deepcopy(expected);bad["recipe"]["context"]=dict(ctx,attempt=2)
            with self.assertRaises(ValueError):emit(**bad)
    def test_artifact_tamper(self):
        raw=b"fixture";run={"id":1,"head_sha":"a"*40}
        meta={"name":"test","size_in_bytes":len(raw),"digest":"sha256:"+verify.sha(raw),"workflow_run":{"id":1,"head_sha":"a"*40}}
        verify.verify_artifact(raw,meta,run,"test")
        for b in (raw+b"x",b"x"):
            with self.assertRaises(ValueError):verify.verify_artifact(b,meta,run,"test")
if __name__=="__main__":unittest.main()
