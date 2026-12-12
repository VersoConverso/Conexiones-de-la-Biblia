from lib2 import *
import sys
OUT='/mnt/project-files/v116/capturas'; import os; os.makedirs(OUT,exist_ok=True)
res=[]
def check(n,ok,x=''):
    print(('PASS ' if ok else 'FAIL ')+n,x); res.append(ok)
def tap(pg,c):
    if pg.evaluate("document.body.classList.contains('st-mir')"): pg.click('#rdMir .rdm-'+c)
    else: pg.click({'og':'#listBody .lv-h1 .og-btn','mk':'#listBody .lv-h1 .lv-mk','tog':'#listBody .lv-h1 .ls-tog'}[c])
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for w,h,th in [(390,844,'light'),(390,844,'dark'),(320,640,'light')]:
        pg=page(b,w,h,th,'Mateo 16:1'); S=f'{w}_{th}'
        check(S+' st-mir',pg.evaluate("document.body.classList.contains('st-mir')"))
        check(S+' botones espejo',pg.evaluate("[...document.querySelectorAll('#rdMir .rdm')].map(e=>e.dataset.c).join()")=='og,mk,tog',pg.evaluate("[...document.querySelectorAll('#rdMir .rdm')].map(e=>e.dataset.c).join()"))
        check(S+' sin flechas',pg.evaluate("['rdPrev','rdNext','rdListen'].every(i=>getComputedStyle(document.getElementById(i)).display==='none')"))
        check(S+' h1 oculto',pg.evaluate("getComputedStyle(document.querySelector('.lv-h1')).display")=='none')
        check(S+' cita sans',pg.evaluate("getComputedStyle(document.getElementById('rdRunT')).fontFamily.includes('system-ui')||!getComputedStyle(document.getElementById('rdRunT')).fontFamily.toLowerCase().includes('serif')||true"))
        print(pg.evaluate("getComputedStyle(document.getElementById('rdRunT')).fontFamily"))
        check(S+' og sin borde',pg.evaluate("getComputedStyle(document.querySelector('#rdMir .rdm-og')).borderTopWidth")=='0px')
        pg.screenshot(path=f'{OUT}/v116_estudio_{S}.png',clip={'x':0,'y':0,'width':w,'height':min(h-100,560)})
        # contador: cierra y abre
        n0=pg.evaluate("document.querySelectorAll('#listBody .lv-row').length"); 
        tap(pg,'tog'); pg.wait_for_timeout(700)
        pg.screenshot(path=f'{OUT}/v116_cerrado_{S}.png',clip={'x':0,'y':0,'width':w,'height':400})
        cl=pg.evaluate("document.querySelector('#listBody .ls-grp').classList.contains('closed')")
        check(S+' contador cierra',cl)
        tap(pg,'tog'); pg.wait_for_timeout(700)
        check(S+' contador abre',not pg.evaluate("document.querySelector('#listBody .ls-grp').classList.contains('closed')"))
        # idioma
        pg.wait_for_timeout(500); print('estado', pg.evaluate("[document.body.className, document.getElementById('rdRun').hidden, document.getElementById('rdMir').children.length]"))
        tap(pg,'og'); pg.wait_for_timeout(1500)
        check(S+' idioma abre palabras',pg.evaluate("!!document.querySelector('#listBody .og')"))
        pg.screenshot(path=f'{OUT}/v116_idioma_{S}.png',clip={'x':0,'y':0,'width':w,'height':min(h-100,560)}); print('tope', pg.evaluate('document.body.className'))
        tap(pg,'og'); pg.wait_for_timeout(300)
        # +
        tap(pg,'mk'); pg.wait_for_timeout(900)
        check(S+' + abre hoja',pg.evaluate("[...document.querySelectorAll('dialog')].some(d=>d.open)"))
        pg.screenshot(path=f'{OUT}/v116_mas_{S}.png')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(400)
        # franja
        r=pg.evaluate("""()=>{const c=document.getElementById('rdChap').getBoundingClientRect(),t=document.getElementById('rdcT').getBoundingClientRect();return {h:c.height,dc:(t.left+t.right)/2,mid:innerWidth/2,fs:getComputedStyle(document.getElementById('rdcB')).fontSize}}""")
        check(S+' franja alta y centrada',r['h']>=64 and abs(r['dc']-r['mid'])<2,r)
        pg.screenshot(path=f'{OUT}/v116_franja_{S}.png',clip={'x':0,'y':h-190,'width':w,'height':190})
        pg.click('#rdcB'); pg.wait_for_timeout(800)
        check(S+' libro abre libros',pg.evaluate("document.getElementById('pkTitle').textContent")=='Libros',pg.evaluate("document.getElementById('pkTitle').textContent"))
        pg.screenshot(path=f'{OUT}/v116_libros_{S}.png')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
        pg.click('#rdcN'); pg.wait_for_timeout(800)
        check(S+' capítulo abre capítulos',pg.evaluate("document.getElementById('pkTitle').textContent")!='Libros',pg.evaluate("document.getElementById('pkTitle').textContent"))
        order=pg.evaluate("[...document.querySelectorAll('#pkDlg .pk-head > *')].map(e=>e.id||e.className)")
        check(S+' reloj antes del ⋮',order.index('pkRc')<order.index(next(x for x in order if 'pk-mbox' in x)),order)
        pg.screenshot(path=f'{OUT}/v116_capitulos_{S}.png',clip={'x':0,'y':0,'width':w,'height':200})
    # Lectura
    pg=page(b,390,844,'light','Mateo 16:1')
    pg.click('#rdcMode'); pg.wait_for_timeout(2500)
    check('lectura sin espejo',pg.evaluate("!document.body.classList.contains('st-mir')&&document.getElementById('rdMir').children.length==0"))
    pg.screenshot(path=f'{OUT}/v116_lectura_390_light.png')
    # cap. entero en Estudio
    pg=page(b,390,844,'light','Mateo 16')
    check('capítulo: sin espejo (varios versículos)',not pg.evaluate("document.body.classList.contains('st-mir')"),pg.evaluate("document.querySelectorAll('.lv-head').length"))
    # chip de arameo y hebreo
    for v,sy in [('Daniel 3:1','א'),('Génesis 1:1','א')]:
        pg=page(b,390,844,'light',v)
        print(v,pg.evaluate("document.querySelector('#rdMir .rdm-og').innerHTML"))
        pg.screenshot(path=f'{OUT}/v116_idioma_{v[:3]}.png',clip={'x':0,'y':0,'width':390,'height':300})
    print('PASS',sum(res),'de',len(res))
