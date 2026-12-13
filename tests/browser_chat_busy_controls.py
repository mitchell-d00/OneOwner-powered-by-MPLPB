"""Real chat DOM with delayed fake API calls; no native-reader result is scored."""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--browser-executable')
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit('Use a fresh output path; first outcomes are retained')
    root = Path(__file__).resolve().parents[1]
    checks = []
    def check(name, result):
        checks.append({'name': name, 'passed': bool(result)})
    with sync_playwright() as pw:
        launch = {'headless': True, 'args': ['--no-sandbox', '--disable-dev-shm-usage']}
        if args.browser_executable:
            launch['executable_path'] = args.browser_executable
        browser = pw.chromium.launch(**launch)
        context = browser.new_context()
        network = []
        def route(request):
            if request.request.url == 'https://oneowner-controls.test/':
                request.fulfill(content_type='text/html', body='<main id="chat"></main>')
            else:
                network.append(request.request.url)
                request.abort()
        context.route('**/*', route)
        page = context.new_page()
        page.goto('https://oneowner-controls.test/')
        for name in ['discovery.js', 'hub.js', 'chat.js']:
            page.add_script_tag(content=(root / 'oneowner' / name).read_text())
        page.evaluate('''() => {
          localStorage.setItem('oneowner-chat-sessions-v1', JSON.stringify({fixture:[{id:'prior-session',label:'Prior notes'}]}));
          window.created=[];window.refreshed=[];
          const api={
            resumeChat:()=>new Promise(resolve=>{window.releaseResume=()=>resolve({corpus:'fixture',turns:[],notes:[]});}),
            chat:()=>new Promise(resolve=>{window.releaseChat=()=>resolve({corpus:'fixture',session:'prior-session',mind:{notes:[]},response:{kind:'casual',support_label:'not_source_supported',message:'Fixture reply, not evidence.'}});}),
            createCollection:async name=>{created.push(name);return {corpus:'new-fixture'};}
          };
          window.handle=OneOwnerChat.mount(document.querySelector('#chat'),{api,corpus:'fixture',refreshCollections:async corpus=>refreshed.push(corpus)});
          document.querySelector('details.oo-assistant-config:last-of-type').open=true;
        }''')
        page.wait_for_function('typeof releaseResume === "function"')
        controls = lambda: page.evaluate('''() => ({
          name:document.querySelector('#oo-chat-collection-name').disabled,
          create:document.querySelector('#oo-chat-create-collection').disabled,
          send:document.querySelector('#oo-chat-send').disabled
        })''')
        initial = controls()
        check('collection_creation_is_disabled_during_resume', all(initial.values()))
        page.evaluate('releaseResume()')
        page.wait_for_function('!document.querySelector("#oo-chat-send").disabled')
        check('collection_controls_reenable_after_resume', not any(controls().values()))
        page.locator('#oo-chat-collection-name').fill('Maple reading notes')
        page.locator('#oo-chat-create-collection').click()
        page.wait_for_function('created.length===1 && refreshed.length===1')
        check('creation_after_resume_calls_original_api_once', page.evaluate('created[0]==="Maple reading notes" && refreshed[0]==="new-fixture"'))
        page.locator('#oo-chat-input').fill('Review my notes')
        page.locator('#oo-chat-send').click()
        page.wait_for_function('typeof releaseChat === "function"')
        check('collection_creation_is_disabled_during_native_turn', all(controls().values()))
        page.evaluate('releaseChat()')
        page.wait_for_function('!document.querySelector("#oo-chat-send").disabled')
        page.locator('#oo-chat-collection-name').fill('   ')
        page.locator('#oo-chat-create-collection').click()
        page.wait_for_function('document.querySelector("#oo-chat-status").textContent.includes("Name your collection first")')
        check('blank_collection_name_does_not_call_api', page.evaluate('created.length===1'))
        check('controls_reenable_after_validation_error', not any(controls().values()))
        check('fixture_reply_retains_unsupported_label', 'not_source_supported' in page.locator('.oo-chat-assistant').last.inner_text())
        check('no_external_network_requests', not network)
        browser.close()
    result={'scope':'Product busy-state UI controls using delayed fake API; not native-reader qualification','checks':checks,'outcome':'PASS' if all(x['passed'] for x in checks) else 'FAIL'}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))
    if result['outcome'] != 'PASS':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
