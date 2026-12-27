"use strict";
// Read-only interpretation of the existing #1454 receipt, not a new formal gate.
const RUN="52113945032", HEAD_PREFIX="f7f1eb7a";
const phases={
 dispatch_scope:[".github/workflows/cli-contract-fixtures.yml"],
 checkout_identity:[".github/workflows/cli-contract-fixtures.yml","tools/cli-fixture/source-pins.json"],
 fixed_fixture_source:["tools/cli-fixture/source-pins.json"],
 sdk:["global.json","dotnet/global.json","tools/cli-fixture/run-cli-contract-fixtures.ps1"],
 restore:["dotnet/global.json","dotnet/src/PgExtWin.Cli/PgExtWin.Cli.csproj","dotnet/tests/PgExtWin.Contract.Tests/PgExtWin.Contract.Tests.csproj"],
 dependency_graph:["dotnet/src/PgExtWin.Cli/PgExtWin.Cli.csproj","dotnet/tests/PgExtWin.Contract.Tests/PgExtWin.Contract.Tests.csproj","tools/cli-fixture/run-cli-contract-fixtures.ps1"],
 build:["dotnet/tests/PgExtWin.Contract.Tests/PgExtWin.Contract.Tests.csproj","dotnet/src/PgExtWin.Cli/Program.cs","dotnet/src/PgExtWin.Cli/WindowsProtectedApplyCandidate.cs","dotnet/tests/PgExtWin.Contract.Tests/Program.cs"],
 fixture_egress_isolation:["tools/cli-fixture/run-cli-contract-fixtures.ps1"],
 fixture_test:["dotnet/tests/PgExtWin.Contract.Tests/CliV1ContractTests.cs","dotnet/tests/PgExtWin.Contract.Tests/FixtureListDownloadVerifyCandidateTests.cs","dotnet/tests/PgExtWin.Contract.Tests/InstallCandidateTests.cs","dotnet/tests/PgExtWin.Contract.Tests/WindowsProtectedApplyCandidateTests.cs","dotnet/tests/PgExtWin.Contract.Tests/WindowsApplyJournalFixture.cs"],
 fixture_egress_cleanup:["tools/cli-fixture/run-cli-contract-fixtures.ps1"],
 contract_modes:["tools/cli-fixture/run-cli-contract-fixtures.ps1"]
};
function baseOutput(){
 return {schema:"pgextwin.cli-v1-fixture-receipt-interpretation/v1",run:RUN,fixtureStatus:"pending_receipt",candidateCompletion:"0/1",productionApplyEnabled:false,
 actualSignedFeed:false,actualRelease:false,actualRegistryAssetsSupplied:false,actualPgE2e:false,
 observedModes:[],nextInputs:[],remaining:[
 "Genuine production registry/asset bindings, authorized real signed fixed feed and independent trust; no actual signing in this input.",
 "Production protected multi-file journal, atomic ownership ledger commit and native crash recovery connection; --apply stays exit 5.",
 "Real Windows release EXE, production signed-plan and isolated PG E2E/rollback and actual power-loss acceptance; #1454 is fixture-only.",
 "Existing --parity projection pending158 remains unassigned; no fabricated classification."
 ]};
}
function evaluate(receipt,expectedCommit){
 const out=baseOutput();
 const rows={
  list:"existing v1 source and test-only fixture; real signed feed path unmeasured",
  download:"existing v1 original pinning and component fixture; real asset GET not performed",
  verify:"existing offline receipt and exact byte checks; production signed feed unmeasured",
  install:"opt-in signed plan and protected primitives/harness candidates; production Apply not connected",
  fixedFeedUrlAndSignature:"fixed URL and verifier source preserved; synthetic proof only",
  windowsE2eRollback:"portable fixture and Windows candidate prepared; real Windows/PG E2E not demonstrated"
 };
 out.rows=rows;
 if(receipt==null) {out.nextInputs=[{action:"receive existing result-only artifact from Muse",artifactName:"cli-contract-fixture-"+RUN+"-a1",membership:"pgextwin-cli-fixture-receipt.json",expectedCommitPrefix:HEAD_PREFIX}];return out;}
 const reject=(reason)=>{out.fixtureStatus="unbound_or_inconsistent_receipt";out.reason=reason;out.nextInputs=[{action:"read back exact Run/attempt/dispatch input and original sanitized receipt; do not infer success"}];return out};
 if(typeof expectedCommit!=="string"||!/^f7f1eb7a[0-9a-f]{32}$/.test(expectedCommit))return reject("full reviewed dispatch commit must be supplied; no prefix-only claim");
 if(receipt.schema!=="pgextwin.cli-contract-fixture-receipt/v1"||String(receipt.runId)!==RUN||String(receipt.runAttempt)!=="1"||receipt.commit!==expectedCommit)return reject("receipt identity does not match existing workflow Run, attempt or exact expected commit");
 if(receipt.fixtureOnly!==true||receipt.realPgApply!==false||receipt.realSignature!==false||receipt.formalBindingCount!==0)return reject("receipt is not the existing fixture-only result shape");
 if(receipt.realProductionFeedVerified===true||receipt.realProductionRegistryOrAssetFetched===true)return reject("production operation is outside this fixture observation");
 out.commit=receipt.commit;
 out.receiptStatus=receipt.status;
 out.receiptPhase=receipt.phase??null;
 if(receipt.status==="not_started"){
  out.fixtureStatus="not_started_receipt_only";
  out.nextInputs=[{action:"check job completion and existing runner result; initial receipt contains no tests"}];
  return out;
 }
 if(!["pass","fail"].includes(receipt.status))return reject("unrecognized receipt status");
 const source=receipt.sourceCheck;
 if(source!=null)out.sourceCheck={expected:source.expected??null,matched:source.matched??null,unexpectedCount:source.unexpectedCount??null,passed:source.passed===true};
 const modes=Array.isArray(receipt.modes)?receipt.modes:[];
 if(modes.some(m=>typeof m.installPlan!=="boolean")||new Set(modes.map(m=>m.installPlan)).size!==modes.length)return reject("duplicate or invalid existing fixture mode");
 for(const m of modes){
  let pass=m.status==="pass"&&m.phase==="complete"&&m.restoreExitCode===0&&m.buildExitCode===0&&m.fixtureExitCode===0&&Number.isInteger(m.fixtureChecks)&&m.fixtureChecks>0&&m.timedOut===false&&m.temporaryFirewallBlocked===true&&m.temporaryFirewallCleanup===true;
  if(m.status==="pass"&&!pass)return reject("mode says pass but existing exit/count/isolation fields disagree");
  const codes=Array.isArray(m.diagnosticCodes)?m.diagnosticCodes.filter(x=>typeof x==="string"&&/^(CS|MSB|NU|NETSDK|IL|CA)[0-9]{3,5}$/.test(x)):[];
  out.observedModes.push({installPlan:m.installPlan,status:pass?"component_fixture_pass":m.status==="fail"?"fixture_fail":"not_completed",phase:m.phase??null,restoreExitCode:m.restoreExitCode??null,buildExitCode:m.buildExitCode??null,fixtureExitCode:m.fixtureExitCode??null,fixtureChecks:pass?m.fixtureChecks:null,diagnosticCodes:codes,timedOut:m.timedOut??null});
 }
 const core=out.observedModes.find(m=>m.installPlan===false);
 const opt=out.observedModes.find(m=>m.installPlan===true);
 if(core?.status==="component_fixture_pass"){
  rows.list="core component fixture PASS (aggregate test count only); real signed feed path unmeasured";
  rows.download="core component fixture PASS (aggregate test count only); real asset GET not performed";
  rows.verify="core component fixture PASS (aggregate test count only); no production proof acceptance";
 }
 if(opt?.status==="component_fixture_pass"){
  rows.install="opt-in aggregate fixture PASS; production Windows Apply and actual signed install grant remain unavailable";
  rows.windowsE2eRollback="Windows opt-in aggregate fixture PASS; no per-case skip/receipt or real PG/power-loss result asserted";
 }
 if(receipt.status==="pass"){
  if(modes.length!==2||core?.status!=="component_fixture_pass"||opt?.status!=="component_fixture_pass"||
     receipt.phase!=="complete"||receipt.runner!=="windows-2022"||receipt.architecture!=="X64"||receipt.sdkVersion!=="11.0.100"||
     source?.expected!==32||source?.matched!==32||source?.unexpectedCount!==0||source?.passed!==true||receipt.scratchCleanup!==true)
   return reject("aggregate pass disagrees with existing workflow source, SDK, two-mode or cleanup observations");
  out.fixtureStatus="two_mode_fixture_pass";
  out.nextInputs=[{action:"record exact core/opt-in counts; do not convert fixture pass into actual signed feed or protected production Apply"}
  ];
 }else{
  out.fixtureStatus="fixture_failed";
  for(const m of out.observedModes.filter(x=>x.status!=="component_fixture_pass"))
   out.nextInputs.push({action:"inspect only actual failure diagnostics before minimal repair",installPlan:m.installPlan,phase:m.phase,diagnosticCodes:m.diagnosticCodes,relevantPaths:phases[m.phase]??[]});
  if(!out.nextInputs.length||receipt.phase!=="contract_modes")
   out.nextInputs.push({action:"inspect existing workflow phase/receipt (no guessed correction)",phase:receipt.phase??null,relevantPaths:phases[receipt.phase]??[]});
 }
 return out;
}
function selfTest(){
 const sha=HEAD_PREFIX+"0".repeat(32);
 const mode=i=>({installPlan:i,status:"pass",phase:"complete",restoreExitCode:0,buildExitCode:0,fixtureExitCode:0,fixtureChecks:i?99:33,timedOut:false,temporaryFirewallBlocked:true,temporaryFirewallCleanup:true,diagnosticCodes:[]});
 const good=()=>({schema:"pgextwin.cli-contract-fixture-receipt/v1",status:"pass",phase:"complete",fixtureOnly:true,commit:sha,runId:RUN,runAttempt:"1",runner:"windows-2022",architecture:"X64",sdkVersion:"11.0.100",sourceCheck:{expected:32,matched:32,unexpectedCount:0,passed:true},modes:[mode(false),mode(true)],scratchCleanup:true,realPgApply:false,realSignature:false,formalBindingCount:0,realProductionFeedVerified:false,realProductionRegistryOrAssetFetched:false});
 const cases=[];
 function c(name,fn){const ok=!!fn();cases.push({name,ok});if(!ok)throw Error(name)}
 c("pending receipt remains pending",()=>evaluate(null,null).fixtureStatus==="pending_receipt");
 c("initial receipt not counted",()=>{let r=good();r.status="not_started";delete r.phase;delete r.modes;return evaluate(r,sha).fixtureStatus==="not_started_receipt_only"});
 c("two exact mode pass recorded",()=>{const r=evaluate(good(),sha);return r.fixtureStatus==="two_mode_fixture_pass"&&r.observedModes.map(x=>x.fixtureChecks).join(",")==="33,99"});
 c("fixture pass cannot authorize production",()=>{const r=evaluate(good(),sha);return r.candidateCompletion==="0/1"&&!r.productionApplyEnabled&&!r.actualSignedFeed&&!r.actualPgE2e});
 c("prefix-only commit denied",()=>evaluate(good(),HEAD_PREFIX).fixtureStatus==="unbound_or_inconsistent_receipt");
 c("other commit denied",()=>{let r=good();r.commit=HEAD_PREFIX+"1".repeat(32);return evaluate(r,sha).fixtureStatus==="unbound_or_inconsistent_receipt"});
 c("other run denied",()=>{let r=good();r.runId="0";return evaluate(r,sha).fixtureStatus==="unbound_or_inconsistent_receipt"});
 c("other attempt denied",()=>{let r=good();r.runAttempt="2";return evaluate(r,sha).fixtureStatus==="unbound_or_inconsistent_receipt"});
 c("production signature flag outside fixture",()=>{let r=good();r.realSignature=true;return evaluate(r,sha).fixtureStatus==="unbound_or_inconsistent_receipt"});
 c("missing mode cannot become pass",()=>{let r=good();r.modes.pop();return evaluate(r,sha).fixtureStatus==="unbound_or_inconsistent_receipt"});
 c("duplicate mode denied",()=>{let r=good();r.modes=[mode(false),mode(false)];return evaluate(r,sha).fixtureStatus==="unbound_or_inconsistent_receipt"});
 c("source mismatch contradictory pass",()=>{let r=good();r.sourceCheck.matched=31;return evaluate(r,sha).fixtureStatus==="unbound_or_inconsistent_receipt"});
 c("cleanup mismatch contradictory pass",()=>{let r=good();r.scratchCleanup=false;return evaluate(r,sha).fixtureStatus==="unbound_or_inconsistent_receipt"});
 c("timed out mode cannot become pass",()=>{let r=good();r.modes[0].timedOut=true;return evaluate(r,sha).fixtureStatus==="unbound_or_inconsistent_receipt"});
 c("failure isolates actual diagnostic phase",()=>{let r=good();r.status="fail";r.phase="contract_modes";r.modes[1]={...mode(true),status:"fail",phase:"build",buildExitCode:1,fixtureExitCode:null,fixtureChecks:null,diagnosticCodes:["CS1234"]};const x=evaluate(r,sha);return x.fixtureStatus==="fixture_failed"&&x.nextInputs[0].diagnosticCodes[0]==="CS1234"&&x.rows.list.startsWith("core component fixture PASS")&&x.rows.install.startsWith("opt-in signed plan")});
 c("early SDK failure retained",()=>{let r=good();r.status="fail";r.phase="sdk";r.modes=[];return evaluate(r,sha).nextInputs[0].relevantPaths.includes("global.json")});
 return {passed:cases.filter(x=>x.ok).length,total:cases.length,cases};
}

// Node CLI wrapper: read supplied receipt only; no network, no writes.
// node assess_fixture_receipt.cjs --self-test
// node assess_fixture_receipt.cjs <receipt.json> <full-reviewed-dispatch-commit>
if (typeof require==="function" && require.main===module){
 const fs=require("node:fs");const args=process.argv.slice(2);
 if(args.length===1&&args[0]==="--self-test") console.log(JSON.stringify(selfTest(),null,2));
 else if(args.length===0) console.log(JSON.stringify(evaluate(null,null),null,2));
 else if(args.length===2) console.log(JSON.stringify(evaluate(JSON.parse(fs.readFileSync(args[0],"utf8")),args[1]),null,2));
 else {console.error("expected receipt.json and full dispatch commit, --self-test, or no arguments");process.exitCode=2;}
}
