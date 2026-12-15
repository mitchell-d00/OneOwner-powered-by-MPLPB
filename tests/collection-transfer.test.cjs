'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const {create}=require('../oneowner/adapter.js');
const backup={schema:'mplpb-source-collection-backup-v1',content:{collection_id:'mind-transfer'},sha256:'engine-checked'};
function fixture(overrides={}) {
  const calls=[];
  const api={query:async()=>({ok:true,data:{reader:{kind:'not_in_corpus'}}}),listCorpora:async()=>({ok:true,data:[]}),
    exportCollection:async value=>{calls.push(['export',value]);return {ok:true,data:backup}},
    restoreCollection:async value=>{calls.push(['restore',value]);return {ok:true,data:{corpus:'mind-transfer',members:3}}},...overrides};
  return {adapter:create(api),calls};
}
test('collection backup delegates original bytes to the engine without copying conversation state',async()=>{
 const {adapter,calls}=fixture();assert.equal(await adapter.exportCollection('mind-transfer'),backup);
 assert.deepEqual(calls,[['export',{corpus:'mind-transfer'}]]);
});
test('restore delegates the untouched backup and propagates native validation/collision refusal',async()=>{
 const {adapter,calls}=fixture();assert.deepEqual(await adapter.restoreCollection(backup),{corpus:'mind-transfer',members:3});
 assert.equal(calls[0][1],backup);
 const bad=fixture({restoreCollection:async()=>({ok:false,error:'Collection already exists'})});
 await assert.rejects(bad.adapter.restoreCollection(backup),/already exists/);
});
test('missing native transfer API, bundled corpora and malformed input cannot gain a fallback writer',async()=>{
 const missing=fixture({exportCollection:undefined,restoreCollection:undefined});
 await assert.rejects(missing.adapter.exportCollection('mind-transfer'),/unavailable/);
 await assert.rejects(missing.adapter.restoreCollection(backup),/unavailable/);
 const {adapter,calls}=fixture();
 for(const key of ['',null,'logic','mind-'])await assert.rejects(adapter.exportCollection(key));
 for(const input of [null,[],{}, {schema:'invented',content:{},sha256:'x'}])await assert.rejects(adapter.restoreCollection(input));
 assert.equal(calls.length,0);
});
