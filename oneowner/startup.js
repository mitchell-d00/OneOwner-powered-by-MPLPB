(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.OneOwnerStartup=api;})(typeof globalThis!=='undefined'?globalThis:this,function(){
  'use strict';
  const protect='Do not clear this site’s browser data: it can erase saved pages and chats.';
  function explain(error,getStorage,nativeStatus){
    const original=String(error&&error.message||error),name=String(error&&error.name||'');
    if(/already open|another.*tab/i.test(original))return {reason:'writer-busy',title:'Another app tab is using this ledger',message:original,help:'MPLPB and OneOwner share one saved ledger on this origin. Close the other app tab, then retry here. '+protect};
    if(/two minutes|startup.*finish|startup.*timed out/i.test(original))return {reason:'timeout',title:'Ledger startup timed out',message:original,help:'Close other MPLPB or OneOwner tabs and retry. '+protect};
    const stage=nativeStatus?.failure?.stage||nativeStatus?.phase;
    if(stage?.startsWith('ledger-'))return {reason:'ledger-storage',title:'Ledger storage check failed',message:original,help:'The browser could not verify the ledger save during '+stage+'. A quota error does not establish that the device is full. '+protect};
    let cause=name;
    if(/storage/i.test(original)&&!(/storage is full/i.test(original)||/Quota/i.test(name))){
      const key='oneowner-startup-probe-'+Date.now()+'-'+Math.random();let store,written=false;
      try{store=getStorage();store.setItem(key,'1');written=true;if(store.getItem(key)!=='1')throw Error('Storage check was not retained');cause='available';}
      catch(e){cause=String(e&&e.name||'Error');}
      finally{if(written)try{store.removeItem(key);}catch(_){}}
    }
    if(/Quota/i.test(cause)||/storage is full/i.test(original))return {reason:'storage-full',title:'Browser interface storage check failed',message:original,help:'The interface reported a quota limit. This does not establish that the device or native ledger storage is full. '+protect};
    if(cause==='SecurityError'||cause==='NotAllowedError')return {reason:'storage-denied',title:'This browser denied site storage',message:original,help:'Open a regular tab with storage allowed for this site, then retry. '+protect};
    if(/storage/i.test(original))return {reason:'storage-check',title:'Browser storage check failed',message:original,help:(cause==='available'?'Storage responds now. Close other app tabs and retry. ':'Check this site’s storage permissions or available space, then retry. ')+protect};
    return {reason:'runtime',title:'Ledger unavailable',message:original,help:'The verified runtime must start before pages or answers are available. Retry startup. '+protect};
  }
  function waitReady(start,options={}){
    const schedule=options.setTimeout||setTimeout,cancel=options.clearTimeout||clearTimeout;
    let timer;
    return Promise.race([Promise.resolve().then(start),new Promise((_,reject)=>{timer=schedule(()=>reject(Error('Ledger startup did not finish within two minutes. Retry startup without clearing saved data.')),options.timeoutMs||120000);})]).finally(()=>cancel(timer));
  }
  function interfaceWarning(nativeStatus){
    return nativeStatus?.interface?.available===false ? 'The ledger passed its separate save check. Browser interface storage is unavailable: settings, conversation links and Hub records may not be saved. Export important conversations before closing. No saved data was cleared.' : '';
  }
  return {explain,waitReady,interfaceWarning};
});
