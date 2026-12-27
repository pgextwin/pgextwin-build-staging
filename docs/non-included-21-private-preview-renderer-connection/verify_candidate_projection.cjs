function sha256(s) {
const bytes=Array.from(unescape(encodeURIComponent(s)),c=>c.charCodeAt(0));
const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
let H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19];
const bits=bytes.length*8;bytes.push(128);while(bytes.length%64!==56)bytes.push(0);
for(let j=7;j>=0;j--)bytes.push(Math.floor(bits/(2**(8*j)))%256);
const R=(x,n)=>(x>>>n)|(x<<(32-n));
for(let off=0;off<bytes.length;off+=64){let w=new Int32Array(64);for(let j=0;j<16;j++){let p=off+j*4;w[j]=(bytes[p]<<24)|(bytes[p+1]<<16)|(bytes[p+2]<<8)|bytes[p+3]}for(let j=16;j<64;j++){let a=w[j-15],b=w[j-2];w[j]=(w[j-16]+(R(a,7)^R(a,18)^(a>>>3))+w[j-7]+(R(b,17)^R(b,19)^(b>>>10)))|0}let [a,b,c,d,e,f,g,h]=H;for(let j=0;j<64;j++){let s1=R(e,6)^R(e,11)^R(e,25),ch=(e&f)^(~e&g),t1=(h+s1+ch+K[j]+w[j])|0,s0=R(a,2)^R(a,13)^R(a,22),maj=(a&b)^(a&c)^(b&c),t2=(s0+maj)|0;h=g;g=f;f=e;e=(d+t1)|0;d=c;c=b;b=a;a=(t1+t2)|0}H=H.map((x,j)=>(x+[a,b,c,d,e,f,g,h][j])|0)}
return H.map(x=>(x>>>0).toString(16).padStart(8,"0")).join("");
}
function esc(x){return x.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;").replace(/'/g,"&#x27;")}
const headings={en:["Private preview only","Non-included","Official builds under observation","Central candidates"],ja:["非公開プレビュー","非収録","公式配布物の確認対象","中央ビルド候補"]};
function seedHtml(lang,data,watch,matrix){
 const h=headings[lang],lines=["# pgextwin · "+h[0]];
 for(const [title,rows] of [[h[1],data],[h[2],watch]]) {
  lines.push("","## "+title,"");
  for(const row of rows)lines.push("- "+row.displayName[lang]+" ("+row.id+") — "+row.reason[lang]+" <"+row.officialUrl+">");
 }
 lines.push("","## "+h[3],"");
 for(const key of Object.keys(matrix).sort())lines.push("- "+key+" · PG "+matrix[key].join(", "));
 const body=lines.join("\n")+"\n";
 return '<!doctype html><html lang="'+lang+'"><meta charset="utf-8"><meta name="robots" content="noindex"><title>pgextwin</title><pre style="white-space:pre-wrap">'+esc(body)+'</pre></html>\n';
}

const reviewedLabel={en:"Last reviewed",ja:"最終確認日"};
const labels={"en":{"notIncludedColItem":"Extension / Package","notIncludedColOfficial":"Official URL","notIncludedColReason":"Reason"},"ja":{"notIncludedColItem":"対象","notIncludedColOfficial":"公式 URL","notIncludedColReason":"判断理由"}};
const existingIds=["pgroonga","pg_lockout","pg_prohibit_commands","pgagent","edb_language_pack","asp_bluefin","postgresql_minor_updates","edb_commercial_tools"];
const pendingIds=["semver","pg_uuidv7","hll","pg_jsonschema","periods","sqlite_fdw","icu_ext","pg_hashids","sslutils","file_textarray_fdw","pldotnet","timescaledb_toolkit","plpgsql_sec","pg_statsinfo","documentdb","citus","pg_similarity","pg_mooncake","pgsodium","vectors","pg_net"];
const watchIds=["timescaledb","hypopg","pg_qualstats","pg_permissions","pg_squeeze"];
const canonicalSHA="9e39d0033bba85bccb5da6ac75f4a769be854312259c1e0b03474a6da5cc0f8c";
const preSHA={"en":"1b1f03e393563a0519a2dbcd36bb335199bcb4928d294526e28d46c7fb13f038","ja":"6a15ffa1a1607a3152c90bc7facddd97ac3de87577545d9fa6080c7c8d1607f2"};
function requireCheck(x,m){if(!x)throw Error(m)}
function rowHtml(item,lang){
 return '<tr data-not-included-id="'+esc(item.id)+'"><th scope="row">'+esc(item.displayName[lang])+'</th><td><a class="inline-link" href="'+esc(item.officialUrl)+'" target="_blank" rel="noopener noreferrer">'+esc(item.officialUrl)+'</a></td><td>'+esc(item.reason[lang])+'<br/><small>'+reviewedLabel[lang]+' <time datetime="'+esc(item.lastReviewedOn)+'">'+esc(item.lastReviewedOn)+'</time></small></td></tr>';
}
function buildCandidate(lang,page,canonicalRaw,fragment){
 requireCheck(lang==="en"||lang==="ja","language");
 requireCheck(sha256(canonicalRaw)===canonicalSHA,"canonical source SHA");
 requireCheck(sha256(page)===preSHA[lang],"exact noindex skeleton preimage");
 const items=JSON.parse(canonicalRaw).items,ids=items.map(x=>x.id);
 requireCheck(ids.length===29&&new Set(ids).size===29&&ids.join(",")===[...existingIds,...pendingIds].join(","),"canonical exact scope/order");
 requireCheck(ids.every(i=>!watchIds.includes(i)&&i!=="pg_stat_kcache"),"not-included overlaps official watch/outside scope");
 const pending=fragment.surfaces["site/"+lang+"/index.html"];
 requireCheck(fragment.count===21&&pending.length===21&&fragment.canonicalSeedSha256===canonicalSHA,"existing #1412 fragments scope");
 for(let j=0;j<21;j++) requireCheck(pending[j]===rowHtml(items[8+j],lang),"existing fragment mismatch "+pendingIds[j]);
 const lines=items.map(item=>"- "+item.displayName[lang]+" ("+item.id+") — "+item.reason[lang]+" <"+item.officialUrl+">").join("\n");
 const h=headings[lang];
 const start=esc("\n## "+h[1]+"\n\n"),next=esc("\n\n## "+h[2]+"\n\n");
 const needle=start+esc(lines)+next;
 requireCheck(page.split(needle).length===2,"unique exact non-included preview block");
 const headingsHtml=["notIncludedColItem","notIncludedColOfficial","notIncludedColReason"].map(k=>'<th scope="col">'+esc(labels[lang][k])+'</th>').join("");
 const rows=[...items.slice(0,8).map(x=>rowHtml(x,lang)),...pending];
 const table='</pre>\n<table class="binary-table not-included-table" data-not-included-tier="cli-unsupported">\n<thead><tr>'+headingsHtml+'</tr></thead>\n<tbody>\n'+rows.join("\n")+'\n</tbody></table>\n<pre style="white-space:pre-wrap">';
 const out=page.replace(needle,start+table+next);
 requireCheck(out.includes('<meta name="robots" content="noindex">'),"noindex retained");
 const rowIds=[...out.matchAll(/data-not-included-id="([^"]+)"/g)].map(x=>x[1]);
 requireCheck(rowIds.join(",")===ids.join(","),"candidate exact 29 row identity");
 requireCheck(rows.slice(8).every((x,i)=>x===pending[i]),"existing 21 fragments exact");
 requireCheck(out.split("## "+h[2]).length===2&&out.split("## "+h[3]).length===2,"watch/central body retained");
 return out;
}

const pinnedFragmentSHA="ae1659a9b5cf227be1498abbe22968fa04d03f93c1d2d6139609bb1dc1e107c4";
const pinnedPostSHA={"en":"f86e704fc78295dec0986bd8cba2a9ebe27088f86e74bc218efe8e165a2f6ecd","ja":"cc4c55f2589de2b4fab0697dc8c022355d17c9ff214387cb80c40f60fbda15c2"};
function verifyProjection(canonicalRaw,fragmentRaw,pages,mode){
 requireCheck(sha256(canonicalRaw)===canonicalSHA,"canonical JSON changed");
 requireCheck(sha256(fragmentRaw)===pinnedFragmentSHA,"existing #1412 fragments changed");
 const fragment=JSON.parse(fragmentRaw);
 const output={mode,canonicalRows:29,existing:8,pending:21,noindex:true,actualSiteChange:false,results:{}};
 for(const lang of ["en","ja"]){
   const page=pages[lang];
   if(mode==="pre"){
     const candidate=buildCandidate(lang,page,canonicalRaw,fragment);
     requireCheck(sha256(candidate)===pinnedPostSHA[lang],"generated postimage differs");
     output.results[lang]={preimageSha256:sha256(page),expectedPostimageSha256:sha256(candidate),candidateRows:29,reusedPendingRows:21};
   }else if(mode==="post"){
     requireCheck(sha256(page)===pinnedPostSHA[lang],"candidate exact postimage differs");
     const ids=[...page.matchAll(/data-not-included-id="([^"]+)"/g)].map(x=>x[1]);
     requireCheck(ids.join(",")===[...existingIds,...pendingIds].join(","),"candidate 29 row order");
     requireCheck(page.includes('<meta name="robots" content="noindex">'),"noindex missing");
     output.results[lang]={postimageSha256:sha256(page),candidateRows:29,reusedPendingRows:21};
   }else throw Error("mode must be pre or post");
 }
 return output;
}
// Read-only verifier: requires the exact existing #1412 fragment JSON and the
// candidate catalog checkout. Never writes a file, invokes a browser or goes online.
if(typeof require==="function"&&require.main===module){
 const fs=require("node:fs"),path=require("node:path"),args=process.argv.slice(2);
 if(args.length!==3||!["pre","post"].includes(args[0])){console.error("usage: node verify_candidate_projection.cjs pre|post <catalog-root> <existing-1412-fragments.json>");process.exitCode=2}
 else{
 const [mode,root,fragmentPath]=args;
 const get=p=>fs.readFileSync(path.join(root,p),"utf8");
 console.log(JSON.stringify(verifyProjection(get("site/data/not-included.json"),fs.readFileSync(fragmentPath,"utf8"),{en:get("site/en/index.html"),ja:get("site/ja/index.html")},mode),null,2));
 }
}
