"""Native-WASM product integration: new pin, transfer, API and AI-guide boundaries."""
import argparse,copy,hashlib,json,threading,zipfile
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from browser_support import navigate

def main():
 p=argparse.ArgumentParser();p.add_argument('--html',type=Path,required=True);p.add_argument('--browser-executable');p.add_argument('--output',type=Path,required=True);p.add_argument('--screenshots',type=Path);a=p.parse_args()
 if a.output.exists():raise SystemExit('Choose a fresh output path')
 from playwright.sync_api import sync_playwright,expect
 html=a.html.resolve();pin=json.loads((Path(__file__).parents[1]/'upstream.lock.json').read_text())['commit']
 class Quiet(SimpleHTTPRequestHandler):
  def log_message(self,*_):pass
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(html.parent)));thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();base='http://127.0.0.1:%d/'%server.server_port
 report={'schema':'oneowner-current-product-v1','artifact_sha256':hashlib.sha256(html.read_bytes()).hexdigest(),'expected_engine':pin,'checks':[],'unexpected_network':[],'page_errors':[],'result':'INCOMPLETE','scope':'Developer-authored real Chromium/WASM checks; GitHub update replies are synthetic, not a live provider or independent usability study.'}
 def check(name,value):
  report['checks'].append({'name':name,'passed':bool(value)})
  if not value:raise AssertionError(name)
 try:
  with TemporaryDirectory(prefix='oneowner-transfer-') as tmp,sync_playwright() as pw:
   options={'headless':True,'args':['--no-sandbox','--disable-dev-shm-usage']}
   if a.browser_executable:options['executable_path']=a.browser_executable
   browser=pw.chromium.launch(**options)
   try:
    def context():
     ctx=browser.new_context(viewport={'width':1024,'height':900},has_touch=True,accept_downloads=True)
     def guard(route):
      if route.request.url.startswith(base) or route.request.url.startswith(('data:','blob:')):route.continue_()
      else:report['unexpected_network'].append(route.request.url);route.abort()
     ctx.route('**/*',guard);page=ctx.new_page();page.on('pageerror',lambda e:report['page_errors'].append(str(e)));page.goto(base+html.name,wait_until='domcontentloaded');page.wait_for_function("document.querySelector('#oo-notice')?.dataset.kind==='ok'",timeout=180000);return ctx,page
    first,page=context()
    check('current_reviewed_engine_exposed',page.evaluate('OneOwner.info().upstream.commit')==pin)
    check('polling_initially_off',page.evaluate('OneOwner.updateStatus().watch') is False)
    for key in ['backup','ai','updates']:check(key+'_navigation',page.locator('[data-screen="'+key+'"]').count()==1)
    # Fixture setup uses the public facade; subsequent download/restore use actual UI controls.
    fixture=page.evaluate('''async()=>{
      const c=await OneOwner.createCollection('Everyday transfer fixture');
      await OneOwner.importSource({corpus:c.corpus,title:'Orchard studio hours',url:'https://example.org/orchard-hours',text:'Name: Orchard Studio.\\n\\nOpening time: 09:15.'});
      const q=await OneOwner.ask('What time does Orchard Studio open?',{corpus:c.corpus});
      return {corpus:c.corpus,query:q};
    }''')
    check('current_native_cited_answer',fixture['query']['supported'] is True)
    page.reload();page.wait_for_function("document.querySelector('#oo-notice')?.dataset.kind==='ok'",timeout=180000);page.locator('#oo-corpus').select_option(fixture['corpus'])
    navigate(page,'ai');check('six_standard_AI_guides_named',all(page.get_by_text(name,exact=False).count()>0 for name in ['ChatGPT','Grok','Copilot','Meta AI','Claude','Gemini']))
    check('guide_is_unverified_and_user_controlled','suggestions remain unverified' in page.locator('#oo-ai-guide').input_value())
    # Imported machine captures must keep their native external-delivery hold.
    blocked=page.evaluate('''async key=>{const pages=await OneOwner.pages({corpus:key});try{await OneOwner.handoff({corpus:key,path:pages[0].path});return false;}catch(_){return true;}}''',fixture['corpus'])
    check('AI_handoff_does_not_bypass_external_delivery_hold',blocked)
    with page.expect_download() as event:page.locator('#oo-ai-guide-download').click()
    check('plain_text_guide_download',event.value.suggested_filename=='OneOwner-AI-guide.txt')
    navigate(page,'backup')
    with page.expect_download() as event:page.locator('#oo-backup-download').click()
    backup_path=Path(tmp)/'backup.json';event.value.save_as(backup_path);backup=json.loads(backup_path.read_text());check('native_backup_download',backup['schema']=='mplpb-source-collection-backup-v1')
    check('backup_excludes_global_chat_and_hub',all('oneowner-hub' not in x['path'] and 'session' not in x['path'] for x in backup['content']['files']))
    first.close();second,page=context();navigate(page,'backup')
    before=page.evaluate('OneOwner.collections()');bad=copy.deepcopy(backup);bad['sha256']='0'*64;bad_path=Path(tmp)/'damaged.json';bad_path.write_text(json.dumps(bad))
    page.locator('#oo-backup-file').set_input_files(bad_path);page.locator('#oo-backup-restore').click();expect(page.locator('#oo-notice')).to_contain_text('Stopped:',timeout=60000)
    check('damaged_backup_does_not_create_collection',page.evaluate('OneOwner.collections()')==before)
    page.locator('#oo-backup-file').set_input_files(backup_path);page.locator('#oo-backup-restore').click();expect(page.locator('#oo-notice')).to_contain_text('Restored',timeout=60000)
    restored=page.evaluate("key=>OneOwner.ask('What time does Orchard Studio open?',{corpus:key})",fixture['corpus']);check('fresh_browser_restore_preserves_cited_answer',restored==fixture['query'])
    page.locator('#oo-backup-file').set_input_files(backup_path);page.locator('#oo-backup-restore').click();expect(page.locator('#oo-notice')).to_contain_text('Stopped:',timeout=60000)
    check('existing_collection_collision_refused',page.evaluate("key=>OneOwner.ask('What time does Orchard Studio open?',{corpus:key})",fixture['corpus'])==restored)
    page.reload();page.wait_for_function("document.querySelector('#oo-notice')?.dataset.kind==='ok'",timeout=180000)
    check('restored_collection_survives_reload',page.evaluate("key=>OneOwner.ask('What time does Orchard Studio open?',{corpus:key})",fixture['corpus'])==restored)
    navigate(page,'updates');seen=[]
    def update(route):
     seen.append({'method':route.request.method,'body':route.request.post_data,'authorization':route.request.headers.get('authorization'),'cookie':route.request.headers.get('cookie')});route.fulfill(json={'sha':'f'*40})
    page.route('https://api.github.com/repos/**',update);page.locator('#oo-check-updates').click();expect(page.locator('#oo-updates-status')).to_contain_text('available for review',timeout=30000)
    check('public_update_check_has_no_private_payload',len(seen)==1 and seen[0]=={'method':'GET','body':None,'authorization':None,'cookie':None})
    check('update_check_does_not_replace_engine',page.evaluate('OneOwner.info().upstream.commit')==pin)
    page.unroute('https://api.github.com/repos/**',update);page.route('https://api.github.com/repos/**',lambda route:route.fulfill(status=403,json={'message':'rate limited'}));page.locator('#oo-check-updates').click();expect(page.locator('#oo-updates-status')).to_contain_text('unavailable',timeout=30000)
    check('failed_check_retains_dated_last_success',page.evaluate('OneOwner.updateStatus().latest')=='f'*40 and bool(page.evaluate('OneOwner.updateStatus().lastSuccess')))
    for width in [390,768,1024]:
     page.set_viewport_size({'width':width,'height':900});check('touch_width_'+str(width),page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'))
    if a.screenshots:a.screenshots.mkdir(parents=True,exist_ok=True);page.screenshot(path=str(a.screenshots/'updates-mobile.png'),full_page=True)
    check('default_operation_has_no_unexpected_network',not report['unexpected_network']);check('no_browser_errors',not report['page_errors']);second.close();report['result']='PASS'
   finally:browser.close()
 except Exception as error:report['error']=str(error);raise
 finally:
  server.shutdown();server.server_close();thread.join(timeout=3);a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
