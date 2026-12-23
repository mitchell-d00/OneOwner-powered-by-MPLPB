"""Isolated storage-boundary browser controls; never uses a shared profile."""
import argparse, datetime, hashlib, json, threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

INJECT = r'''(() => {
 if (!/^https?:$/.test(location.protocol)) return;
 const store=window.localStorage,set=Storage.prototype.setItem;
 if(store.getItem('__boundary_preserve')!=='keep')set.call(store,'__boundary_preserve','keep');
 window.__boundaryRead=()=>store.getItem('__boundary_preserve');
 if(MODE==='real-quota'){
   if(store.getItem('__boundary_fill')===null){
     let lo=0,hi=6*1024*1024;
     while(lo<=hi){const n=Math.floor((lo+hi)/2);try{set.call(store,'__boundary_fill','x'.repeat(n));lo=n+1;}catch(e){if(e.name!=='QuotaExceededError')throw e;hi=n-1;}}
   }
   let blocked=false;try{set.call(store,'__boundary_new_key','1');store.removeItem('__boundary_new_key');}catch(e){blocked=e.name==='QuotaExceededError';}
   window.__boundaryRealQuota=blocked;
 }
 if(MODE==='interface-quota'||MODE==='both-quota')Storage.prototype.setItem=function(k,v){throw new DOMException('Injected interface quota','QuotaExceededError');};
 if(MODE==='interface-denied')Object.defineProperty(window,'localStorage',{configurable:true,get(){throw new DOMException('Injected interface denial','SecurityError');}});
 if(MODE.startsWith('ledger-')||MODE==='both-quota'){
   const OriginalBlob=window.Blob;
   window.Blob=class extends OriginalBlob{
     constructor(parts,options){
       if(options?.type==='text/javascript' && String(parts[0]).includes('Serialized Python operations')){
         const name=MODE==='ledger-denied'?'SecurityError':'QuotaExceededError';
         const prefix='const originalIDB=indexedDB;Object.defineProperty(globalThis,"indexedDB",{value:new Proxy(originalIDB,{get(target,key){if(key==="open")return function(db,...args){if(db==="/mplpb-browser-save-v1")throw new DOMException("Injected ledger open failure",'+JSON.stringify(name)+');return target.open(db,...args);};const value=target[key];return typeof value==="function"?value.bind(target):value;}})});\n';
         parts=[prefix,...parts];
       }
       super(parts,options);
     }
   };
 }
})();'''

CREATE = r'''async () => {
 const state=await MPLPB.ready();if(!state.ok)throw Error(state.error);
 const c=await MPLPB.createCollection('Storage boundary fixture');if(!c.ok)throw Error(c.error);
 const r=await MPLPB.chat('hello',{corpus:state.data.corpora[0].key});if(!r.ok)throw Error(r.error);
 const e=await MPLPB.exportChat(r.data.session);if(!e.ok)throw Error(e.error);
 return {corpus:c.data.corpus,session:r.data.session,turns:e.data.turns.length,chain_intact:e.data.chain_intact};
}'''
RESTORE = r'''async fixture => {
 const state=await MPLPB.ready();if(!state.ok)throw Error(state.error);
 const e=await MPLPB.exportChat(fixture.session);if(!e.ok)throw Error(e.error);
 return {collection_retained:state.data.corpora.some(c=>c.key===fixture.corpus),
   transcript_retained:e.data.chain_intact && e.data.turns.length===fixture.turns};
}'''

def main():
 p=argparse.ArgumentParser();p.add_argument('--html',type=Path);p.add_argument('--url');p.add_argument('--browser-executable',default='/usr/bin/chromium');p.add_argument('--engine',choices=['chromium','webkit'],default='chromium');p.add_argument('--kind',choices=['oneowner','combined'],default='oneowner');p.add_argument('--case',action='append',choices=['interface-denied','interface-quota','real-quota','ledger-denied','ledger-quota','both-quota']);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 if a.output.exists():raise SystemExit('Choose a fresh evidence path')
 if bool(a.html)==bool(a.url):raise SystemExit('Choose exactly one of --html or --url')
 server=None;thread=None
 if a.html:
  class Quiet(SimpleHTTPRequestHandler):
   def log_message(self,*args):pass
  server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(a.html.resolve().parent)));thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();url='http://127.0.0.1:%s/%s'%(server.server_port,a.html.name)
 else:url=a.url
 report={'scope':'Developer-authored isolated browser controls: real localStorage exhaustion, injected interface/ledger API failures, native durability and lock recovery. Not an iPad or independent human qualification.','kind':a.kind,'engine':a.engine,'url':url,'recorded_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'html_sha256':hashlib.sha256(a.html.read_bytes()).hexdigest() if a.html else None,'cases':[],'result':'INCOMPLETE'}
 def ready(page):
  if a.kind=='oneowner':expect(page.locator('#oo-notice')).to_contain_text('Ready.',timeout=150000)
  else:expect(page.locator('#workspace')).to_be_visible(timeout=150000)
 try:
  with sync_playwright() as pw:
   browser=pw.webkit.launch(headless=True) if a.engine=='webkit' else pw.chromium.launch(executable_path=a.browser_executable,headless=True,args=['--no-sandbox'])
   report['browser_version']=browser.version
   try:
    for mode in a.case or ['interface-denied','interface-quota','real-quota','ledger-denied','ledger-quota','both-quota']:
     case={'mode':mode,'fault':'real localStorage quota' if mode=='real-quota' else 'injected API failure'};report['cases'].append(case)
     context=browser.new_context(viewport={'width':820,'height':1180},has_touch=True);context.add_init_script('const MODE='+json.dumps(mode)+';'+INJECT);page=context.new_page();errors=[];page.on('pageerror',lambda err:errors.append(str(err)));page.goto(url,wait_until='domcontentloaded',timeout=90000)
     if mode.startswith('ledger-') or mode=='both-quota':
      expect(page.locator('#oo-startup-retry' if a.kind=='oneowner' else '#connection-retry')).to_be_visible(timeout=150000)
      failure=page.locator('#oo-screen' if a.kind=='oneowner' else '#connection-error');expect(failure).to_contain_text('ledger',timeout=10000)
      state=page.evaluate('MPLPBBrowserStorage.status()');case.update({'runtime_status':state,'message':failure.inner_text()})
      assert not state['ledger_verified'] and state['failure']['stage'].startswith('ledger-'),case
      if a.kind=='combined':assert not page.locator('#workspace').is_visible(),case
      else:assert page.locator('#oo-collection-name').inner_text()=='Startup blocked',case
      case['native_failure_remains_blocked']=True
     else:
      ready(page);warning=page.locator('#oo-interface-storage' if a.kind=='oneowner' else '#browser-interface-storage');expect(warning).to_be_visible();expect(warning).to_contain_text('conversation',timeout=10000)
      state=page.evaluate('MPLPBBrowserStorage.status()');case['runtime_status']=state;assert state['ledger_verified'] and state['interface']['available'] is False,case
      if mode=='real-quota':assert page.evaluate('window.__boundaryRealQuota'),case
      if a.kind=='oneowner':
       if not page.locator('#oo-nav').is_visible():page.get_by_text('Menu',exact=True).click()
       page.get_by_role('button',name='Chat',exact=True).click()
       page.locator('#oo-chat-input').fill('hello');page.locator('#oo-chat-send').click()
       expect(page.locator('#oo-chat-status')).to_contain_text('export this session',timeout=90000)
       case['product_chat_available_with_index_warning']=True
      fixture=page.evaluate(CREATE);assert fixture['chain_intact'] and fixture['turns']>0,fixture
      case['native_saved_fixture']=fixture
      assert page.evaluate('window.__boundaryRead()')=='keep'
      page.reload(wait_until='domcontentloaded');ready(page);retained=page.evaluate(RESTORE,fixture);case.update(retained);assert all(retained.values()),case
      case['marker_preserved']=page.evaluate('window.__boundaryRead()')=='keep';assert case['marker_preserved']
      if mode=='interface-denied':
       second=context.new_page();second.goto(url,wait_until='domcontentloaded',timeout=90000)
       failure=second.locator('#oo-screen' if a.kind=='oneowner' else '#connection-error');expect(failure).to_contain_text('another',timeout=20000)
       again=second.locator('#oo-startup-retry' if a.kind=='oneowner' else '#connection-retry');expect(again).to_be_visible();case['second_writer_blocked']=True;page.close();again.click();ready(second);case['retry_after_other_tab_closes']=True
     case['page_errors']=errors;assert not errors,errors;case['result']='PASS';context.close()
    report['result']='PASS'
   finally:browser.close()
 except Exception as exc:report['result']='FAIL';report['error']=str(exc);raise
 finally:
  if server:server.shutdown();server.server_close();thread.join(timeout=3)
  a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
