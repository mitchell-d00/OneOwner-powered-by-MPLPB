/* Read-only public revision checks. Never downloads or executes an engine update. */
(function(root,factory){const value=factory();if(typeof module==='object'&&module.exports)module.exports=value;else root.OneOwnerUpdates=value;})(typeof globalThis!=='undefined'?globalThis:this,function(){
 'use strict';
 const KEY='oneowner-update-preferences-v1',INTERVAL=300000;
 function create(config,{fetch:request,storage,now=()=>Date.now(),onChange=()=>{}}={}) {
  const repository=config.upstream.repository,pinned=config.upstream.commit;
  if(!/^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/.test(repository)||!/^[a-f0-9]{40}$/.test(pinned))throw Error('Invalid reviewed upstream configuration');
  let watch=false;try{watch=JSON.parse(storage?.getItem(KEY)||'{}').watch===true;}catch(_){}
  let state={watch,status:'not_checked',pinned,latest:null,lastChecked:null,lastSuccess:null,error:null},inFlight=null;
  const snapshot=()=>JSON.parse(JSON.stringify(state));
  function notify(){onChange(snapshot());}
  async function check(){
   if(inFlight)return inFlight;
   inFlight=(async()=>{
    state={...state,status:'checking',error:null};notify();
    try{
     const controller=new AbortController();const deadline=setTimeout(()=>controller.abort(),15000);
     let response;try{response=await request('https://api.github.com/repos/'+repository+'/commits/main',{credentials:'omit',cache:'no-store',signal:controller.signal,headers:{Accept:'application/vnd.github+json'}});}finally{clearTimeout(deadline);}
     if(!response.ok)throw Error('Update service returned '+response.status);
     const data=await response.json();if(!data||!/^[a-f0-9]{40}$/.test(data.sha))throw Error('Invalid upstream revision');
     const stamp=new Date(now()).toISOString();state={...state,status:data.sha===pinned?'current':'revision_available',latest:data.sha,lastChecked:stamp,lastSuccess:stamp,error:null};
    }catch(error){state={...state,status:'check_failed',lastChecked:new Date(now()).toISOString(),error:String(error.message||error)};}
    notify();return snapshot();
   })();
   try{return await inFlight;}finally{inFlight=null;}
  }
  function setWatch(enabled){if(typeof enabled!=='boolean')throw Error('Update polling needs an explicit boolean');watch=enabled;state.watch=enabled;try{storage?.setItem(KEY,JSON.stringify({watch:enabled}));}catch(_){}notify();return snapshot();}
  return Object.freeze({snapshot,check,setWatch,interval:INTERVAL});
 }
 return Object.freeze({create,INTERVAL});
});
