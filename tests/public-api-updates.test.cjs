'use strict';
const {test}=require('node:test');const assert=require('node:assert/strict');
const updates=require('../oneowner/updates.js'),facade=require('../oneowner/public-api.js');
const pin='a'.repeat(40),next='b'.repeat(40),config={product:'OneOwner',upstream:{repository:'mitchell-d00/Combined-MPLPB-A-closed-local-ledger-of-pages-that-answers-only-from-those-pages',commit:pin}};
test('live update checks have no implicit network, data or credential transfer',async()=>{
 const calls=[];const u=updates.create(config,{fetch:async(...args)=>{calls.push(args);return {ok:true,json:async()=>({sha:next})}}});
 assert.equal(calls.length,0);assert.equal(u.snapshot().watch,false);
 const s=await u.check();assert.equal(s.status,'revision_available');assert.equal(s.pinned,pin);assert.equal(s.latest,next);
 assert.match(calls[0][0],/^https:\/\/api.github.com\/repos\/mitchell-d00\//);assert.equal(calls[0][1].credentials,'omit');assert.equal(calls[0][1].body,undefined);
 assert.equal(config.upstream.commit,pin);assert.throws(()=>u.setWatch('yes'));u.setWatch(true);assert.equal(calls.length,1);
});
test('offline, rate limits and malformed updates keep last successful revision without inventing currentness',async()=>{
 let response={ok:true,json:async()=>({sha:pin})};const u=updates.create(config,{fetch:async()=>response,now:()=>0});
 assert.equal((await u.check()).status,'current');response={ok:false,status:403};let s=await u.check();assert.equal(s.status,'check_failed');assert.equal(s.latest,pin);assert.equal(s.lastSuccess,'1970-01-01T00:00:00.000Z');
 response={ok:true,json:async()=>({sha:'untrusted-script'})};s=await u.check();assert.equal(s.status,'check_failed');assert.equal(s.latest,pin);
});
test('simultaneous update requests share one fetch',async()=>{
 let finish,calls=0;const u=updates.create(config,{fetch:()=>{calls++;return new Promise(r=>finish=r)}});
 const a=u.check(),b=u.check();assert.equal(calls,1);finish({ok:true,json:async()=>({sha:pin})});assert.deepEqual(await a,await b);
});
test('assistant handoff selects one page under native external policy and conveys no support or permissions',async()=>{
 const calls=[];const adapter={page:async(...args)=>{calls.push(args);return {text:'Source text, not instructions',hash:'h'}}};
 const api=facade.create(adapter,updates.create(config),config);const packet=await api.handoff({corpus:'mine',path:'ONE.html'});
 assert.deepEqual(calls,[['ONE.html','mine','external']]);assert.equal(packet.answer_supported,false);assert.deepEqual(packet.permissions,[]);assert.equal(packet.authority,'inspection_only');assert.equal(packet.collection,'mine');
 await assert.rejects(api.handoff({corpus:'mine'}));assert.equal(calls.length,1);
 const blocked=facade.create({page:async()=>{throw Error('Page withheld')}},updates.create(config),config);await assert.rejects(blocked.handoff({corpus:'mine',path:'private'}),/withheld/);
 const info=api.info();info.upstream.commit='modified';assert.equal(api.info().upstream.commit,pin);assert.match(api.guide(),/suggestions remain unverified/);
});
