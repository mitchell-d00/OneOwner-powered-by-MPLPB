"""User-visible startup failures and safe retry in isolated Chromium profiles.

No shared/user browser profile is read or cleared. Storage denials are injected
only in these disposable test contexts; native ledger/save guards stay active.
"""
import argparse,json,threading
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright,expect

INJECT = r'''(() => {
 if (!/^https?:$/.test(location.protocol)) return;
 const store=window.localStorage,set=Storage.prototype.setItem;
 const recovered=store.getItem('startup-smoke-recovered')==='yes';
 set.call(store,'startup-smoke-preserve','keep');
 window.__startupSmokeRecover=()=>{window.__startupSmokeBlocked=false;set.call(store,'startup-smoke-recovered','yes');};
 window.__startupSmokeRead=()=>store.getItem('startup-smoke-preserve');
 window.__startupSmokeBlocked=!recovered;
 const name=MODE==='quota'?'QuotaExceededError':'SecurityError';
 if(MODE==='quota')Storage.prototype.setItem=function(k,v){if(window.__startupSmokeBlocked)throw new DOMException('Injected quota limit',name);return set.call(this,k,v);};
 else Object.defineProperty(window,'localStorage',{configurable:true,get(){if(window.__startupSmokeBlocked)throw new DOMException('Injected storage denial',name);return store;}});
 const Original=window.Worker;window.__startupSmokeWorkers=0;
 window.Worker=class extends Original{constructor(...args){window.__startupSmokeWorkers++;super(...args);}};
})();'''

def main():
 p=argparse.ArgumentParser();p.add_argument('--html',type=Path);p.add_argument('--url');p.add_argument('--browser-executable',default='/usr/bin/chromium');p.add_argument('--kind',choices=['oneowner','combined'],default='oneowner');p.add_argument('--output',type=Path,required=True);p.add_argument('--baseline',action='store_true');a=p.parse_args()
 if a.output.exists():raise SystemExit('Choose a fresh evidence path')
 server=None
 if a.html:
  class Quiet(SimpleHTTPRequestHandler):
   def log_message(self,*args):pass
  server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(a.html.resolve().parent)));thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();url='http://127.0.0.1:%s/%s'%(server.server_port,a.html.name)
 else:url=a.url
 report={'scope':'Developer-authored real Chromium user-flow probes in isolated profiles; not an iPad/device qualification or a new AI study.','kind':a.kind,'url':url,'baseline':a.baseline,'cases':[],'result':'INCOMPLETE'}
 try:
  with sync_playwright() as p:
   browser=p.chromium.launch(executable_path=a.browser_executable,headless=True,args=['--no-sandbox'])
   try:
    for mode in ['denied','quota']:
     context=browser.new_context(viewport={'width':820,'height':1180},has_touch=True);context.add_init_script('const MODE='+json.dumps(mode)+';'+INJECT);page=context.new_page();errors=[];page.on('pageerror',lambda err:errors.append(str(err)));page.goto(url,wait_until='domcontentloaded',timeout=90000)
     if a.kind=='oneowner':
      expect(page.locator('#oo-screen')).to_contain_text('storage',timeout=20000);retry=page.locator('#oo-startup-retry');message=page.locator('#oo-screen').inner_text();blocked=page.locator('#oo-collection-name').inner_text()=='Startup blocked'
     else:
      expect(page.locator('#connection-error')).to_contain_text('storage',timeout=20000);retry=page.locator('#connection-retry');message=page.locator('#connection').inner_text();blocked=page.locator('#connection').get_attribute('data-runtime-state')=='failed'
     count=page.evaluate('window.__startupSmokeWorkers');preserved=page.evaluate('window.__startupSmokeRead()');assert count==0 and preserved=='keep'
     case={'mode':mode,'no_worker_started':count==0,'existing_marker_preserved':preserved=='keep','error_ui_visible':True,'retry_visible':retry.count()>0 and retry.is_visible(),'terminal_status':blocked,'message':message,'page_errors':errors}
     if not a.baseline:
      assert case['retry_visible'] and blocked,case
      assert ('full' if mode=='quota' else 'denied') in message.lower(),case
      assert ('Do not clear' in message) or ('do not clear' in message),case
      if mode=='denied':
       page.evaluate('window.__startupSmokeRecover()');retry.click()
       if a.kind=='oneowner':expect(page.locator('#oo-notice')).to_contain_text('Ready.',timeout=150000)
       else:expect(page.locator('#workspace')).to_be_visible(timeout=150000)
       assert page.evaluate('window.__startupSmokeRead()')=='keep';case['retry_reaches_real_runtime']=True;case['marker_survives_retry']=True
       second=context.new_page();second.goto(url,wait_until='domcontentloaded',timeout=90000)
       if a.kind=='oneowner':
        expect(second.locator('#oo-screen')).to_contain_text('Another app tab',timeout=20000);again=second.locator('#oo-startup-retry')
       else:
        expect(second.locator('#connection-error')).to_contain_text('already open',timeout=20000);again=second.locator('#connection-retry')
       expect(again).to_be_visible();case['second_writer_blocked']=True;page.close();again.click()
       if a.kind=='oneowner':expect(second.locator('#oo-notice')).to_contain_text('Ready.',timeout=150000)
       else:expect(second.locator('#workspace')).to_be_visible(timeout=150000)
       assert second.evaluate('window.__startupSmokeRead()')=='keep';case['retry_after_other_tab_closes']=True
      assert not errors,errors
     report['cases'].append(case);context.close()
    report['result']='BASELINE_FAILURE_REPRODUCED' if a.baseline else 'PASS'
   finally:browser.close()
 except Exception as exc:report['error']=str(exc);raise
 finally:
  if server:server.shutdown();server.server_close();thread.join(timeout=3)
  a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
