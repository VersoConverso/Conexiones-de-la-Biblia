from lib2 import *
SW="""(dx)=>{const el=document.getElementById('listBody');const r=el.getBoundingClientRect();const x0=innerWidth/2,y0=innerHeight/2;
const mk=(x,y)=>new Touch({identifier:1,target:el,clientX:x,clientY:y});
el.dispatchEvent(new TouchEvent('touchstart',{touches:[mk(x0,y0)],changedTouches:[mk(x0,y0)],bubbles:true}));
for(let i=1;i<=6;i++)el.dispatchEvent(new TouchEvent('touchmove',{touches:[mk(x0+dx*i/6,y0+2)],changedTouches:[mk(x0+dx*i/6,y0+2)],bubbles:true}));
el.dispatchEvent(new TouchEvent('touchend',{touches:[],changedTouches:[mk(x0+dx,y0+2)],bubbles:true}));}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=page(b,390,844,'light','Mateo 16:1')
    print('antes',pg.evaluate("document.getElementById('rdRunT').textContent"))
    pg.evaluate(SW,-200); pg.wait_for_timeout(2000)
    print('tras deslizar izq',pg.evaluate("document.getElementById('lsTitle').textContent"), pg.evaluate("document.body.classList.contains('st-mir')"), pg.evaluate("[...document.querySelectorAll('#rdMir .rdm')].map(e=>e.title||e.getAttribute('aria-label')).join(' | ')"))
    pg.evaluate(SW,200); pg.wait_for_timeout(2000)
    print('tras deslizar der',pg.evaluate("document.getElementById('lsTitle').textContent"), pg.evaluate("document.body.classList.contains('st-mir')"))
    # escritorio
    c=b.new_context(viewport={'width':1280,'height':800}); c.add_init_script(INIT); c.route('**/*',lambda r:r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
    q=c.new_page(); q.on('pageerror',lambda e:print('ERR',e)); q.goto('http://127.0.0.1:8816/index.html'); q.wait_for_timeout(1800); q.click('#newsOk'); q.fill('#jump','Mateo 16:1'); q.keyboard.press('Enter'); q.wait_for_timeout(2000); q.click('#rdcMode'); q.wait_for_timeout(2000)
    q.screenshot(path='/tmp/w116/desk.png')
    print('desk', q.evaluate("[document.body.className, getComputedStyle(document.getElementById('rdcPrev')).visibility, getComputedStyle(document.getElementById('rdcNext')).visibility, document.getElementById('rdcPrev').getAttribute('aria-label')]"))
    q.click('#rdcNext'); q.wait_for_timeout(1500); print('desk tras →', q.evaluate("document.getElementById('rdRunT').textContent"))
    # Judas
    pg=page(b,390,844,'light','Judas 3')
    print('judas', pg.evaluate("[document.getElementById('rdcL').textContent, document.getElementById('rdcN').hidden]"))
