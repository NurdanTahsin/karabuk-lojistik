"""Chrome ile rehber kontrolü. python tests/rehber_tarayici.py [site-url]"""
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import sys
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]

class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

@contextmanager
def local_server():
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=root)) as server:
        Thread(target=server.serve_forever,daemon=True).start()
        try: yield f'http://127.0.0.1:{server.server_port}/'
        finally: server.shutdown()

def check(browser,url,w,h):
    ctx=browser.new_context(viewport={'width':w,'height':h},reduced_motion='reduce')
    p=ctx.new_page()
    p.set_default_timeout(3500)
    errors=[]
    p.on('pageerror',lambda err:errors.append(str(err)))
    p.goto(url,timeout=35000)
    tour=p.locator('#guide')
    tour.wait_for()
    for i in range(7):
        p.wait_for_timeout(70)
        box=p.locator('#guide-card').bounding_box()
        light=p.locator('#guide-light').bounding_box()
        def right(r):return r['x']+r['width']
        def bottom(r):return r['y']+r['height']
        if '--screens' in sys.argv and w in (1360,390):
            p.screenshot(path=str(root.parent/'tmp'/f'tour-{w}-{i}.png'))
        assert box['x']>=0 and box['y']>=0 and right(box)<=w+1 and bottom(box)<=h+1,(w,h,i,box)
        assert right(box)<=light['x'] or right(light)<=box['x'] or bottom(box)<=light['y'] or bottom(light)<=box['y'],(w,h,i,box,light)
        target=['.brand','#origin','#routes','#tabs','.toggles','.views','#report-link'][i]
        t=p.locator(target).bounding_box()
        assert light['y']<=t['y']+1 and bottom(light)>=bottom(t)-1,(w,h,i,t,light)
        if i<6:p.click('#guide-next')
    p.click('#guide-prev')
    assert '5 / 5' in p.inner_text('#guide-status')
    p.keyboard.press('ArrowRight')
    p.click('#guide-next')
    assert not tour.is_visible()
    p.reload(timeout=35000)
    assert not tour.is_visible()
    p.click('#guide-open')
    p.keyboard.press('ArrowRight')
    p.keyboard.press('ArrowLeft')
    assert 'hoş geldiniz' in p.inner_text('#guide-title')
    p.click('#guide-skip')
    p.click('#guide-open')
    p.keyboard.press('Escape')
    assert not tour.is_visible()
    p.click('#guide-open')
    for _ in range(6):p.keyboard.press('ArrowRight')
    with p.expect_download(timeout=13000) as dl:p.click('#guide-download')
    assert Path(dl.value.path()).read_bytes().startswith(b'%PDF')
    assert not tour.is_visible()
    p.select_option('#origin','O')
    assert 'O1' in p.inner_text('#result')
    assert '19,885' in p.inner_text('#network-note') and '2.918' in p.inner_text('#network-note')
    p.click('[data-value="konut"]')
    assert '209 m artıyor' in p.inner_text('#result')
    p.select_option('#radius','200')
    assert '347 m azalıyor' in p.inner_text('#result')
    p.click('[data-pane="counts"]')
    assert p.inner_text('#trafficrows').count('Tahmin')==2
    p.select_option('#tableyear','2025')
    assert p.is_visible('#missing-traffic') and 'doğrulanamadı' in p.inner_text('#missing-traffic')
    p.click('[data-pane="profile"]')
    p.select_option('#step','200')
    assert '%3,58' in p.inner_text('#grades')
    p.click('[data-pane="water"]')
    p.click('#mapwater')
    assert '264 m artıyor' in p.inner_text('#result')
    assert p.evaluate('document.documentElement.scrollWidth')<=w
    assert not errors,errors
    ctx.close()
    print('OK',w,h,flush=True)

if __name__=='__main__':
    live=next((arg for arg in sys.argv if arg.startswith('https://')),None)
    with sync_playwright() as pw,local_server() as local:
        browser=pw.chromium.launch(channel='chrome',headless=True)
        for w,h in ([(1360,840),(390,844)] if live else [(1360,840),(390,844),(1024,680),(320,568),(844,390),(700,450),(1920,1080)]):
            check(browser,live or local,w,h)
        browser.close()
