function evaluate(m, readSource, readTarget, hash) {
 const checks=[];const add=(name,ok)=>checks.push({name,ok:Boolean(ok)});
 const rows=m.rows, ids=[...new Set(rows.map(r=>r.doc))], keys=rows.map(r=>r.repo+":"+r.path);
 add("20 logical docs",ids.length===20);
 add("26 unique placements",rows.length===26&&new Set(keys).size===26);
 add("source cohorts 14+6",new Set(rows.filter(r=>r.source.pr===1415).map(r=>r.doc)).size===14&&new Set(rows.filter(r=>r.source.pr===1439).map(r=>r.doc)).size===6);
 add("10 bilateral EN/JA document pairs",new Set(rows.map(r=>r.theme)).size===10&&rows.every(r=>ids.includes(r.theme+"-"+(r.lang==="en"?"ja":"en"))));
 add("placement 10 build +16 catalog",rows.filter(r=>r.repo.endsWith("/build-clean-candidate")).length===10&&rows.filter(r=>r.repo.endsWith("/catalog-clean-candidate")).length===16);
 add("overwrite2 create24",rows.filter(r=>r.action==="overwrite").length===2&&rows.filter(r=>r.action==="create").length===24);
 add("48 excluded, 21 null literals",m.excluded.logicalDocs===48&&Object.keys(m.excluded.unresolvedLiteralValues).length===21&&Object.values(m.excluded.unresolvedLiteralValues).every(v=>v===null));
 add("actual unchanged",m.actual.ready==="14/68"&&m.actual.blocked==="54/68"&&m.actual.applied==="0/68"&&m.actual.projectedReady==="20/68");
 for(const r of rows){
  const source=readSource(r); const target=readTarget(r); 
  add(r.doc+" "+r.repo+" source SHA/bytes/placeholder",source!==null&&hash(source).sha256===r.source.sha256&&hash(source).bytes===r.source.bytes&&!/\{\{[^{}]+\}\}/.test(typeof source==="string"?source:source.toString("utf8")));
  add(r.doc+" "+r.repo+" preimage",r.action==="create"?target===null:target!==null&&hash(target).sha256===r.preimage.sha256&&hash(target).bytes===r.preimage.bytes);
 }
 add("6 old revision preimage digests",new Set(rows.filter(r=>r.source.pr===1439&&r.oldTemplate?.sha256===r.oldTemplate?.observedSha256).map(r=>r.doc)).size===6);
 return {ok:checks.every(x=>x.ok),passed:checks.filter(x=>x.ok).length,total:checks.length,checks};
}
if(typeof require==="function"&&require.main===module){
 const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto");
 const {execFileSync}=require("node:child_process");
 const [manifest,a,b,build,catalog]=process.argv.slice(2);
 if(!catalog) throw Error("usage: node verify.cjs manifest.json 1415-root 1439-root build-root catalog-root");
 const m=JSON.parse(fs.readFileSync(manifest,"utf8")); const roots={1415:a,1439:b};
 const head=root=>execFileSync("git",["-C",root,"rev-parse","HEAD"],{encoding:"utf8"}).trim();
 for(const pr of [1415,1439])if(head(roots[pr])!==m.sources.find(s=>s.pr===pr).head)throw Error("source HEAD mismatch");
 const targets={"pgextwin/build-clean-candidate":build,"pgextwin/catalog-clean-candidate":catalog};
 for(const [repo,root] of Object.entries(targets))if(head(root)!==m.currentHeads[repo])throw Error("target HEAD mismatch; remeasure preimage");
 const read=(root,p)=>{try{return fs.readFileSync(path.join(root,p))}catch(e){if(e.code==="ENOENT")return null;throw e}};
 const result=evaluate(m,r=>read(roots[r.source.pr],r.source.path),r=>read(targets[r.repo],r.path),v=>({bytes:v.length,sha256:crypto.createHash("sha256").update(v).digest("hex")}));
 console.log(JSON.stringify(result,null,2));process.exitCode=result.ok?0:1;
}
