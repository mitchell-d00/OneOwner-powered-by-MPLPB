const assert=require('node:assert/strict');
const startup=require('../oneowner/startup.js');
function denied(name){return ()=>{throw Object.assign(Error('denied'),{name});};}
for(const [name,reason] of [['SecurityError','storage-denied'],['QuotaExceededError','storage-full']]){
 const result=startup.explain(Error('Browser storage is blocked; session resume cannot be guaranteed.'),denied(name));
 assert.equal(result.reason,reason);assert.match(result.help,/Do not clear/);
}
assert.equal(startup.explain(Error('MPLPB is already open in another tab.'),()=>{throw Error('Must not probe');}).reason,'writer-busy');
let cancelled=0;
(async()=>{
 assert.equal(await startup.waitReady(()=>Promise.resolve('ready'),{setTimeout:()=>1,clearTimeout:()=>cancelled++}),'ready');assert.equal(cancelled,1);
 let expire;const blocked=startup.waitReady(()=>new Promise(()=>{}),{setTimeout:fn=>(expire=fn,2),clearTimeout:()=>cancelled++});expire();await assert.rejects(blocked,/two minutes/);assert.equal(cancelled,2);
 await assert.rejects(startup.waitReady(()=>Promise.reject(Error('native failure'))),/native failure/);
 console.log('PASS startup diagnostics: denied/full storage, shared writer, ready/rejected/deadline paths, timer cleanup; no native fallback or data deletion.');
})().catch(e=>{console.error(e);process.exitCode=1;});
