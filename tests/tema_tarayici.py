"""Mobil renk ve tema tercihi kontrolleri. python tests/tema_tarayici.py [--webkit] [site-url]"""
import sys
from playwright.sync_api import sync_playwright
from rehber_tarayici import local_server,root

def check(browser,url,width,engine,forced=False):
    ctx=browser.new_context(viewport={'width':width,'height':844},is_mobile=True,
                            has_touch=True,color_scheme='dark',reduced_motion='reduce')
    p=ctx.new_page()
    p.set_default_timeout(5000)
    errors=[]
    p.on('pageerror',lambda err:errors.append(str(err)))
    if forced:
        session=ctx.new_cdp_session(p)
        session.send('Emulation.setAutoDarkModeOverride',{'enabled':True})
    def screen(suffix):
        if '--screens' in sys.argv:
            p.screenshot(path=str(root.parent/'tmp'/f'{engine}-{width}-{suffix}.png'),full_page=suffix!='guide')
    def css(sel,key):
        return p.locator(sel).first.evaluate('(el,key)=>getComputedStyle(el)[key]',key)
    def theme(name):
        assert p.get_attribute('html','data-theme')==name
        assert name in css('html','colorScheme')
        assert p.evaluate('document.documentElement.scrollWidth')<=width
        assert css('#canvas g g path:nth-child(3)','stroke')==css('.row b','color')
        assert css('#canvas g g path:nth-child(4)','stroke')==css('.row:last-child b','color')
        assert css('#su','stroke')==css('.legend span:nth-child(4) i','backgroundColor')
        assert css('#guide-card','backgroundColor')==css('main','backgroundColor')
    p.goto(url,timeout=40000)
    p.wait_for_selector('#guide[open]')
    theme('dark')
    screen('guide')
    p.tap('#guide-skip')
    screen('map')
    p.tap('#showprofile')
    p.wait_for_function('''()=>document.querySelector('#graph path') &&
        getComputedStyle(document.querySelector('#graph path')).stroke===
        getComputedStyle(document.querySelector('.row b')).color''')
    p.tap('#traffic')
    screen('profile')
    p.tap('#about')
    assert css('#info','backgroundColor')==css('main','backgroundColor')
    p.tap('#close')
    previous=css('#map','backgroundColor')
    p.select_option('#theme','light')
    theme('light')
    assert previous!=css('#map','backgroundColor')
    assert p.is_checked('#traffic')
    p.wait_for_function('''()=>document.querySelector('#graph path') &&
        getComputedStyle(document.querySelector('#graph path')).stroke===
        getComputedStyle(document.querySelector('.row b')).color''')
    screen('light')
    p.reload(timeout=40000)
    theme('light')
    assert p.input_value('#theme')=='light'
    p.select_option('#theme','auto')
    theme('dark')
    p.emulate_media(color_scheme='light')
    p.wait_for_selector('html[data-theme=light]')
    theme('light')
    p.select_option('#theme','dark')
    p.reload(timeout=40000)
    theme('dark')
    assert not errors,errors
    print('OK',engine,width,flush=True)
    ctx.close()

if __name__=='__main__':
    live=next((x for x in sys.argv if x.startswith('https://')),None)
    with sync_playwright() as pw,local_server() as local:
        chrome=pw.chromium.launch(channel='chrome',headless=True)
        for w in ([390] if live else [390,320,360,412]):
            check(chrome,live or local,w,'chrome')
        check(chrome,live or local,390,'forced',True)
        chrome.close()
        if '--webkit' in sys.argv:
            webkit=pw.webkit.launch(headless=True)
            check(webkit,live or local,375,'webkit')
            webkit.close()
