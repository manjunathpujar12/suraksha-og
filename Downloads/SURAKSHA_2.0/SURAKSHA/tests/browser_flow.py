"""Optional mobile Chromium integration test. Speech providers are deterministic doubles."""
import os
import sys
import tempfile
import threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from werkzeug.serving import make_server
from playwright.sync_api import sync_playwright, expect
from app import create_app
from strings import COPY

SPEECH = """
window.spoken=[];
window.micStarts=0;
Object.defineProperty(window,'speechSynthesis',{value:{
  cancel(){},getVoices(){return ['en-IN','kn-IN','hi-IN'].map(lang=>({lang}))},
  speak(u){window.spoken.push([u.lang,u.text]);u.onstart();u.onend()}
}});
window.SpeechSynthesisUtterance=class { constructor(text){this.text=text} };
window.SpeechRecognition=class {
  start(){window.micStarts++;window.rec=this;this.onstart()}
  abort(){}
};
"""
def run():
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        app=create_app({'SESSION_PATH':tmp+'/sessions','CATALOG_MODE':'local'})
        server=make_server('127.0.0.1',0,app)
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None)
        try:
            for lang in ('kn','en','hi'):
                ctx=browser.new_context(viewport={'width':360,'height':780})
                ctx.add_init_script(SPEECH)
                page=ctx.new_page()
                errors=[]
                page.on("pageerror",lambda exc:errors.append(str(exc)))
                page.goto(f'http://127.0.0.1:{server.server_port}/')
                assert page.evaluate("spoken[0][1]")==COPY['greeting']['en']
                page.locator(f'[name=lang][value={lang}]').click()
                for step,val in [('name','Anu'),('age','35'),('budget','100')]:
                    page.wait_for_function('window.spoken?.length > 0'); assert page.evaluate('spoken[0]')==[lang+'-IN',COPY['ask_'+step][lang]], (step,page.url,page.evaluate('spoken'),page.locator('h1').inner_text())
                    assert page.evaluate('micStarts')==0
                    if step=='age' or (step=='name' and lang=='en') or (step=='budget' and lang=='kn'):
                        page.locator('[data-mic]').click()
                        words=({'kn':'೩೪','hi':'३४','en':'34'}[lang] if step=='age' else val)
                        page.evaluate('w=>rec.onresult({results:[[{transcript:w}]]})',words)
                        expect(page.locator('#'+step)).to_have_value('34' if step=='age' else val)
                        page.locator('#'+step).fill(val)
                        expect(page.locator('#'+step)).to_have_value(val)
                    elif step=='budget' and lang=='hi':
                        page.locator('[name=unsure]').check()
                    else: page.locator('#'+step).fill(val)
                    page.locator('[value=continue]').click()
                page.locator('main a[href="/finder"]').first.click()
                page.locator('button[value=life]').click()
                page.locator('button[value=yes]').click()
                expect(page.locator('article h2')).to_contain_text('PMJJBY')
                expect(page.locator('.tag')).to_have_text(COPY['potential'][lang])
                page.goto(f'http://127.0.0.1:{server.server_port}/schemes?search=PMSBY&status=active')
                expect(page.locator('main article')).to_have_count(1)
                page.locator('main article input').check()
                page.locator('form[action="/compare"] button').click()
                expect(page.locator('table')).to_contain_text('PMSBY')
                page.goto(f'http://127.0.0.1:{server.server_port}/assistant')
                page.locator('#typed').fill({'en':'PMSBY premium','hi':'PMSBY प्रीमियम','kn':'PMSBY ಕಂತು'}[lang])
                page.locator('main form button.primary').click()
                expect(page.locator('article')).to_contain_text('20.00')
                expect(page.locator('article a[href^="https://"]').first).to_be_visible()
                assert not errors,errors
                ctx.close()
                print('PASS mobile Chromium',lang,flush=True)
        finally:
            browser.close()
            server.shutdown()
            thread.join()
if __name__=='__main__': run()
