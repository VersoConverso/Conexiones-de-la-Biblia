"""v40: escuchar en voz alta. Se prueba con una voz simulada (registra lo que se le pide decir y cuándo termina)."""
import sys, re, json, time
sys.path.insert(0, '.')
from fontpeek import ctx, wait
from fontpeek import cfg_open, cfg_close, set_ver, set_size, set_wj, cur_ver, cur_size   # v84: la configuración (el engrane de abajo)
from playwright.sync_api import sync_playwright
base = 'http://127.0.0.1:8765/index.html'
OUT = '../shots41/'
import os; os.makedirs(OUT, exist_ok=True)
D = '../build/data'
RV = open(f'{D}/rv1909.txt', encoding='utf-8').read().split('\n')
fails = []
def check(name, cond, info=''):
    print(('  ok ' if cond else '  ** FALLA ') + name + (' — ' + str(info)[:400] if info else ''))
    if not cond: fails.append(name)
MOCK = r'''
(() => {
  const T = window.__tts = { log: [], ms: 40, hold: false, never: false, fail: null, voices: [
    { name: 'Mónica', lang: 'es-ES', voiceURI: 'monica', localService: true, default: false },
    { name: 'Samantha', lang: 'en-US', voiceURI: 'samantha', localService: true, default: true },
    { name: 'Paulina', lang: 'es-MX', voiceURI: 'paulina', localService: true, default: false },
    { name: 'Google español de Estados Unidos', lang: 'es-US', voiceURI: 'google-us', localService: false, default: false } ] };
  class U {
    constructor(t) { this.text = t; this.lang = ''; this.voice = null; this.rate = 1; this._l = {}; }
    addEventListener(n, f) { (this._l[n] = this._l[n] || []).push(f); }
    _fire(n, x) { const ev = Object.assign({ type: n, utterance: this }, x || {}); if (typeof this['on' + n] === 'function') this['on' + n](ev); (this._l[n] || []).forEach((f) => f(ev)); }
  }
  const S = { speaking: false, pending: false, paused: false, _cur: null, _t: 0, _l: {},
    getVoices() { return T.voices; },
    speak(u) {
      T.log.push({ text: u.text, rate: u.rate, voice: u.voice ? u.voice.name : null, lang: u.lang, t: Date.now() });
      this._cur = u; this.speaking = !T.never;
      if (T.never) return;
      setTimeout(() => {
        if (this._cur !== u) return;
        if (T.fail) { const f = T.fail; T.fail = null; this._cur = null; this.speaking = false; u._fire('error', { error: f }); return; }
        u._fire('start');
        if (T.hold) return;
        this._t = setTimeout(() => { if (this._cur !== u) return; this._cur = null; this.speaking = false; u._fire('end'); }, T.ms);
      }, 5);
    },
    cancel() { const u = this._cur; this._cur = null; this.speaking = false; clearTimeout(this._t); if (u) setTimeout(() => u._fire('error', { error: 'interrupted' }), 0); },
    pause() {}, resume() {},
    addEventListener(n, f) { (this._l[n] = this._l[n] || []).push(f); } };
  Object.defineProperty(window, 'speechSynthesis', { value: S, configurable: true });
  window.SpeechSynthesisUtterance = U;
})();
'''
NO_TTS = "Object.defineProperty(window, 'speechSynthesis', { value: undefined, configurable: true }); window.SpeechSynthesisUtterance = undefined;"
ONE = {'Abdías', 'Filemón', '2 Juan', '3 Juan', 'Judas'}
def speak_ref(full):
    m = re.match(r'^(.*) (\d+):(\d+)(?:-(?:(\d+):)?(\d+))?$', full)
    book, c, v, c2, v2 = m.groups()
    mm = re.match(r'^([123]) (.+)$', book)
    if mm: name = ({'1': 'Primero', '2': 'Segundo'} if mm.group(2) in ('Samuel', 'Reyes', 'Crónicas') else {'1': 'Primera', '2': 'Segunda', '3': 'Tercera'})[mm.group(1)] + ' de ' + mm.group(2)
    else: name = 'Salmo' if book == 'Salmos' else book
    s = name + ('' if book in ONE else ' ' + c) + ', '
    if not v2: return s + 'versículo ' + v + '.'
    if not c2: return s + 'versículos ' + v + (' y ' if int(v2) == int(v) + 1 else ' al ') + v2 + '.'
    return s + 'versículo ' + v + ', al capítulo ' + c2 + ', versículo ' + v2 + '.'
REF = re.compile(r'^\S.*, versículos? \d+( (y|al) \d+)?(, al capítulo \d+, versículo \d+)?\.$')
SEQ = r'''[...document.querySelectorAll('#listBody .ls-vt[data-v], #listBody a.lv-go[data-v]')].filter(e => !e.closest('.ls-grp.closed > .ls-box')).map(e =>
  e.classList.contains('ls-vt') ? (e.closest('.ls-grp').querySelector('.lv-hr') || {}).textContent || e.closest('a.ls-go').dataset.go : e.querySelector('.lv-ref > .sr').textContent.replace(/\. $/, ''))'''
log = lambda p: p.evaluate('window.__tts.log')
refs = lambda p: [e['text'] for e in log(p) if REF.match(e['text'])]
def listen(p): p.click('#lsListen'); p.wait_for_function('window.__tts.log.length > 0', timeout=10000)
def until_end(p, timeout=60000): p.wait_for_function("document.getElementById('tts').hidden", timeout=timeout)
def wait_any(p): p.wait_for_selector('#listBody .sr-list .sr-row', timeout=60000); p.wait_for_timeout(600)

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    def newpage(w=412, h=915, mock=True, **kw):
        c = ctx(b, viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=w < 700, has_touch=w < 700, **kw)
        c.add_init_script(MOCK if mock else NO_TTS)
        p = c.new_page(); errs = []
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        return p, errs

    # --- 1) el versículo estudiado y sus conexiones, en orden, con su cita completa ---
    p, errs = newpage()
    p.goto(base + '#mateo-24:12'); wait(p)
    check('botón visible junto al menú', p.is_visible('#lsListen'))
    seq = p.evaluate(SEQ)
    p.evaluate('window.__tts.ms = 5')
    listen(p)
    first = log(p)[0]
    check('empieza con la cita del versículo estudiado', first['text'] == 'Mateo 24, versículo 12.', first)
    check('voz de México por omisión', first['voice'] == 'Paulina' and first['lang'] == 'es-MX', first)
    check('velocidad normal: 1× = 0.8 del navegador', first['rate'] == 0.8 and p.inner_text('#ttsRate') == '1×', first)
    until_end(p)
    got = refs(p); exp = [speak_ref(x) for x in seq]
    check(f'lee todo en el orden de la pantalla ({len(exp)} pasajes)', got == exp, list(zip(got, exp))[:4])
    texts = [e['text'] for e in log(p)]
    v12 = RV[[i for i, l in enumerate(RV) if l.startswith('Y por haberse multiplicado la maldad')][0]]
    check('dice el texto de la RV1909 después de la cita', texts[1] == v12, texts[1])
    check('al terminar: barra oculta y aviso', p.is_hidden('#tts') and 'Terminó la lectura' in p.inner_text('#toast'), p.inner_text('#toast'))
    check('nada queda marcado', p.evaluate("document.querySelectorAll('.tts-cur').length") == 0)
    rng = [x for x in seq if '-' in x]
    check('las citas con rango se dicen completas', any(re.search(r'versículos \d+ (y|al) \d+\.$', r) for r in got) or not rng, rng[:3])

    # --- 2) controles: siguiente, anterior, pausa, seguir, velocidad, voz ---
    p.reload(); wait(p)
    p.evaluate('window.__tts.log.length = 0; window.__tts.hold = true')
    listen(p)
    p.wait_for_timeout(300)
    check('marca el versículo estudiado', p.evaluate("!!document.querySelector('.lv-head.tts-cur')"))
    p.screenshot(path=OUT + 'leyendo_movil.png')
    p.click('#ttsNext'); p.wait_for_timeout(300)
    check('siguiente: la primera conexión', log(p)[-1]['text'] == speak_ref(seq[1]) and p.evaluate("!!document.querySelector('a.lv-go.tts-cur')"), log(p)[-1])
    check('la barra muestra la cita abreviada', p.inner_text('#ttsRef').startswith(seq[1].split(' ')[0][:2]), p.inner_text('#ttsRef'))
    p.click('#ttsPrev'); p.wait_for_timeout(300)
    check('anterior: vuelve al versículo estudiado', log(p)[-1]['text'] == 'Mateo 24, versículo 12.')
    n0 = len(log(p))
    p.click('#ttsPlay'); p.wait_for_timeout(400)
    check('pausa: deja de hablar y lo dice', len(log(p)) == n0 and p.inner_text('#ttsState') == 'En pausa' and p.get_attribute('#ttsPlay', 'aria-label') == 'Seguir'
          and p.evaluate('window.speechSynthesis._cur') is None)
    p.click('#ttsPlay'); p.wait_for_timeout(300)
    check('seguir: repite la frase que se cortó', len(log(p)) == n0 + 1 and log(p)[-1]['text'] == log(p)[-2]['text'] and p.inner_text('#ttsState') == 'Leyendo')
    p.click('#ttsRate'); p.wait_for_timeout(200)
    its = p.evaluate("[...document.querySelectorAll('#ttsRates [data-rate]')].map(b => [b.querySelector('.sz-name').firstChild.textContent, b.querySelector('small').textContent, b.getAttribute('aria-checked')])")
    check('lista de velocidades: de 0.5× a 1.5×, con 1× (normal) marcada', its == [['0.5×', 'muy lenta', 'false'], ['0.75×', 'lenta', 'false'], ['1×', 'normal', 'true'], ['1.25×', 'rápida', 'false'], ['1.5×', 'muy rápida', 'false']], its)
    p.screenshot(path=OUT + 'velocidades_movil.png')
    p.click('#ttsVoice'); p.wait_for_timeout(200)
    check('con las velocidades abiertas, tocar la voz solo las cierra (v67)', p.is_hidden('#ttsRates') and p.is_hidden('#ttsVoices'))
    p.click('#ttsVoice'); p.wait_for_timeout(200)
    check('…y el toque siguiente abre las voces', p.is_hidden('#ttsRates') and p.is_visible('#ttsVoices'))
    p.click('#ttsRate'); p.wait_for_timeout(200); p.click('#ttsRate'); p.wait_for_timeout(200)
    check('y al revés', p.is_hidden('#ttsVoices') and p.is_visible('#ttsRates'))
    p.click('#ttsRates [data-rate="0.5"]'); p.wait_for_timeout(300)
    check('0.5×: la voz a 0.4, en la frase actual', p.inner_text('#ttsRate') == '0.5×' and log(p)[-1]['rate'] == 0.4 and p.is_hidden('#ttsRates')
          and p.get_attribute('#ttsRate', 'aria-label') == 'Velocidad: 0.5×, muy lenta', (p.inner_text('#ttsRate'), log(p)[-1]))
    check('menú de voces: solo las de español', p.is_visible('#ttsVoice'))
    p.click('#ttsVoice'); p.wait_for_timeout(200)
    names = p.evaluate("[...document.querySelectorAll('#ttsVoices .sz-name')].map(x => x.firstChild.textContent)")
    check('voces en orden: México, EE. UU. (por internet) y España', names == ['Paulina', 'Google español de Estados Unidos', 'Mónica'], names)
    sm = p.evaluate("[...document.querySelectorAll('#ttsVoices small')].map(x => x.textContent)")
    check('cada voz dice de dónde es', sm == ['México', 'Estados Unidos · por internet', 'España'], sm)
    p.screenshot(path=OUT + 'voces_movil.png')
    p.click('#ttsVoices [data-uri="monica"]'); p.wait_for_timeout(300)
    check('cambiar de voz: la frase actual con la nueva voz', log(p)[-1]['voice'] == 'Mónica' and p.is_hidden('#ttsVoices'), log(p)[-1])
    p.click('#ttsStop'); p.wait_for_timeout(200)
    check('detener: sin barra, sin marca y sin voz', p.is_hidden('#tts') and p.evaluate("document.querySelectorAll('.tts-cur').length") == 0 and p.evaluate('window.speechSynthesis._cur') is None
          and p.get_attribute('#lsListen', 'aria-pressed') == 'false')
    p.reload(); wait(p)
    p.evaluate('window.__tts.log.length = 0; window.__tts.hold = true')
    listen(p)
    check('recuerda la velocidad y la voz', log(p)[0]['rate'] == 0.4 and p.inner_text('#ttsRate') == '0.5×' and log(p)[0]['voice'] == 'Mónica', log(p)[0])
    for old, lab, rate in (('1.2', '1.5×', 1.2), ('0.8', '1×', 0.8), ('1', '1×', 0.8)):   # lo guardado por la versión anterior
        p.click('#ttsStop'); p.evaluate(f"localStorage.setItem('conexiones-biblia-velocidad', '{old}')"); p.reload(); wait(p)
        p.evaluate('window.__tts.log.length = 0; window.__tts.hold = true'); listen(p)
        check(f'velocidad guardada antes ({old}) → {lab}', p.inner_text('#ttsRate') == lab and log(p)[0]['rate'] == rate, (p.inner_text('#ttsRate'), log(p)[0]['rate']))
    p.click('#lsListen'); p.wait_for_timeout(200)
    check('el botón de arriba también detiene', p.is_hidden('#tts'))

    # --- 3) que se vea lo que se lee; volver a dibujar la lista no corta la lectura; ir a otro pasaje sí ---
    listen(p)
    for _ in range(7): p.click('#ttsNext'); p.wait_for_timeout(250)
    p.wait_for_timeout(700)
    vis = p.evaluate("(() => { const r = document.querySelector('.tts-cur').getBoundingClientRect(), bar = document.getElementById('tts').getBoundingClientRect(); return [r.top, r.bottom, bar.top, scrollY]; })()")
    check('baja la pantalla hasta lo que se lee (arriba de la barra)', vis[0] >= 0 and vis[1] <= vis[2] + 1 and vis[3] > 0, vis)
    k0 = p.evaluate("(() => { const a = document.querySelector('a.lv-go.tts-cur'); return a.dataset.v + ':' + a.dataset.x; })()")
    opts = p.evaluate("[...document.getElementById('lsort').options].map(o => o.value)")
    p.select_option('#lsort', opts[1]); p.wait_for_timeout(500)
    k1 = p.evaluate("(() => { const a = document.querySelector('a.lv-go.tts-cur'); return a && a.dataset.v + ':' + a.dataset.x; })()")
    check('otro orden: sigue leyendo la misma conexión', p.is_visible('#tts') and k1 == k0 and p.evaluate("document.querySelectorAll('.tts-cur').length") == 1, (k0, k1))
    p.select_option('#lsort', opts[0]); p.wait_for_timeout(400)
    p.click('#listBody a.lv-go'); p.wait_for_timeout(300); p.click('#rdsStudy'); p.wait_for_timeout(800)   # v56: su hoja → «Ver sus conexiones»
    check('ir a otro pasaje detiene la lectura', p.is_hidden('#tts') and p.evaluate('window.speechSynthesis._cur') is None)
    check('sin errores (1)', not errs, errs)

    # --- 4) «Las dos», capítulo contraído y vista compacta ---
    p, errs = newpage()
    p.goto(base + '#mateo-24:12'); wait(p)
    set_ver(p, 'ambas'); p.wait_for_selector('.lv-vt2', timeout=20000); p.wait_for_timeout(500)   # v84: en la configuración
    p.evaluate('window.__tts.hold = false; window.__tts.ms = 5')
    listen(p); p.wait_for_function('window.__tts.log.length >= 3')
    t3 = [e['text'] for e in log(p)[:3]]
    check('«Las dos»: el versículo estudiado en las dos versiones', t3[0] == 'Mateo 24, versículo 12.' and t3[1].startswith('Reina-Valera: Y por haberse') and t3[2].startswith('Español Sencillo: '), t3)
    until_end(p)
    set_ver(p, 'rv'); p.wait_for_timeout(500)
    p.goto(base + '#juan-3'); wait(p)
    p.click('#lsMenuBtn'); p.click('#lsClose'); p.wait_for_timeout(300)
    p.evaluate('window.__tts.log.length = 0')
    listen(p); until_end(p)
    got = refs(p)
    check('capítulo con «Contraer todo»: solo los 36 versículos, en orden', got == ['Juan 3, versículo %d.' % i for i in range(1, 37)], got[:3] + got[-2:])
    p.click('#lsMenuBtn'); p.click('#lsOpen'); p.wait_for_timeout(300)
    p.goto(base + '#mateo-24:12'); wait(p)
    p.click('#lsMenuBtn'); p.click('#lsView'); p.wait_for_selector('#listBody .ls-sum'); p.wait_for_timeout(400)
    p.evaluate('window.__tts.log.length = 0')
    listen(p); until_end(p)
    check('vista compacta: lee el versículo estudiado (las fichas no tienen texto)', refs(p) == ['Mateo 24, versículo 12.'], refs(p))
    p.click('#lsMenuBtn'); p.click('#lsView'); p.wait_for_timeout(400)
    # textos largos: frases de hasta 160 letras, sin perder nada
    p.goto(base + '#ester-8:9'); wait(p)
    p.evaluate('window.__tts.log.length = 0; window.__tts.hold = true')
    listen(p); p.wait_for_timeout(200)
    for _ in range(15):                                  # la voz simulada no termina sola: se termina cada frase a mano
        if len(refs(p)) > 1 or p.is_hidden('#tts'): break
        p.evaluate("(() => { const S = window.speechSynthesis, u = S._cur; if (u) { S._cur = null; S.speaking = false; u._fire('end'); } })()"); p.wait_for_timeout(150)
    ts = [e['text'] for e in log(p)]
    i2 = next((i for i, t in enumerate(ts[1:], 1) if REF.match(t)), len(ts))
    chunks = ts[1:i2]
    shown = p.evaluate("document.querySelector('#listBody .lv-vt').textContent")   # el texto que se ve (Ester 3:12 empieza igual)
    check(f'versículo largo en {len(chunks)} frases de ≤ 160 letras, completas', len(chunks) > 2 and all(len(x) <= 160 for x in chunks) and ' '.join(chunks).split() == shown.split(), ([len(x) for x in chunks], len(shown)))
    p.click('#ttsStop')
    check('sin errores (2)', not errs, errs)

    # --- 5) número Strong (con «Ver más») y búsqueda ---
    p, errs = newpage()
    p.goto(base + '#palabra=G26'); wait_any(p)
    nrows0 = p.evaluate("document.querySelectorAll('#listBody .sr-row').length")
    p.evaluate('window.__tts.ms = 1')
    listen(p); until_end(p, 120000)
    nrows = p.evaluate("document.querySelectorAll('#listBody .sr-row').length")
    seq = p.evaluate(SEQ)
    check(f'G26: lee todas las filas y pide «Ver más» ({nrows0} → {nrows})', nrows > nrows0 and refs(p) == [speak_ref(x) for x in seq], (len(refs(p)), len(seq)))
    p.goto(base + '#buscar=' + 'amor%20de%20Dios'); wait_any(p)
    p.evaluate('window.__tts.log.length = 0')
    listen(p); until_end(p, 60000)
    seq = p.evaluate(SEQ)
    check(f'búsqueda: lee los {len(seq)} resultados', refs(p) == [speak_ref(x) for x in seq], (refs(p)[:2], seq[:2]))
    check('sin errores (3)', not errs, errs)

    # --- 6) fallas: error de la voz, corte del sistema, voz que nunca empieza; sin voces ---
    p, errs = newpage()
    p.goto(base + '#juan-3:16'); wait(p)
    p.evaluate("window.__tts.fail = 'synthesis-failed'")
    p.click('#lsListen'); p.wait_for_timeout(400)
    check('error de la voz: queda en pausa con aviso', p.inner_text('#ttsState') == 'En pausa' and 'No se pudo leer' in p.inner_text('#toast'), p.inner_text('#toast'))
    p.click('#ttsPlay'); p.wait_for_timeout(300)
    check('y se puede seguir', p.inner_text('#ttsState') == 'Leyendo')
    p.wait_for_selector('#toast', state='hidden', timeout=10000)
    p.evaluate('window.__tts.hold = true'); p.click('#ttsNext'); p.wait_for_timeout(300)
    p.evaluate('window.speechSynthesis.cancel()'); p.wait_for_timeout(300)
    check('si el sistema corta la voz (otra app): en pausa, sin aviso de error', p.inner_text('#ttsState') == 'En pausa' and p.is_hidden('#toast'))
    p.click('#ttsStop')
    p.evaluate('window.__tts.never = true')
    p.click('#lsListen'); p.wait_for_timeout(8600)
    check('voz que nunca empieza: se detiene y explica', p.is_hidden('#tts') and 'Chrome o Safari' in p.inner_text('#toast') and p.evaluate("document.getElementById('toast').classList.contains('long')"), p.inner_text('#toast'))
    p.screenshot(path=OUT + 'aviso_largo.png')
    check('sin errores (4)', not errs, errs)
    p, errs = newpage(mock=False)
    p.goto(base + '#juan-3:16'); wait(p)
    check('sin voces en el navegador: no aparece el botón', p.is_hidden('#lsListen'))
    c2 = ctx(b, seen=False, viewport={'width': 412, 'height': 915}); c2.add_init_script(NO_TTS); p2 = c2.new_page()
    p2.goto(base); p2.wait_for_selector('#news:not([hidden])', timeout=30000)
    t = p2.inner_text('#newsTips')
    check('novedades sin voces: los consejos de la versión nueva (v84: la configuración; las barras; los grupos)', 'Configuración:' in t and 'Memorizar:' in t and 'Al leer:' in t and 'bocina' not in t and len(t) > 100, t[:400])
    c3 = ctx(b, seen=False, viewport={'width': 412, 'height': 915}); c3.add_init_script(MOCK); p3 = c3.new_page()
    p3.goto(base); p3.wait_for_selector('#news:not([hidden])', timeout=30000)
    t = p3.inner_text('#newsTips')
    check('novedades con voces: los mismos consejos', 'Configuración:' in t and 'Memorizar:' in t and 'Al leer:' in t and 'Chrome o Safari' not in t and ' de 2026' in p3.inner_text('#newsDate'), t[:400])
    p3.screenshot(path=OUT + 'novedades.png')

    # --- 7) pantallas chicas, modo oscuro y computadora ---
    for w, dark in ((360, False), (412, True)):
        p, errs = newpage(w=w, h=780, color_scheme='dark' if dark else 'light')
        p.goto(base + '#1-tesalonicenses-4:16'); wait(p)
        p.evaluate('window.__tts.hold = true')
        listen(p); p.click('#ttsNext'); p.wait_for_timeout(600)
        lay = p.evaluate("""(() => { const t = document.getElementById('lsTitle').getBoundingClientRect(), b = document.getElementById('lsListen').getBoundingClientRect(),
          bar = [...document.querySelectorAll('.tts-ctl button')].filter(x => x.offsetParent).map(x => x.getBoundingClientRect());
          return { over: document.documentElement.scrollWidth - innerWidth, titleR: t.right, btnL: b.left, barR: Math.max(...bar.map(r => r.right)), w: innerWidth, h: Math.min(...bar.map(r => r.height)) }; })()""")
        check(f'{w}px: todo cabe (barra, título y botón)', lay['over'] <= 0 and lay['titleR'] <= lay['btnL'] and lay['barR'] <= lay['w'] and lay['h'] >= 44, lay)
        check(f'{w}px: primera de Tesalonicenses', log(p)[0]['text'] == 'Primera de Tesalonicenses 4, versículo 16.', log(p)[0]['text'])
        p.screenshot(path=OUT + f'barra_{w}{"_oscuro" if dark else ""}.png')
        check(f'sin errores ({w}px)', not errs, errs)
    p, errs = newpage(w=1280, h=900)
    p.goto(base + '#salmos-23:1'); wait(p)
    p.evaluate('window.__tts.hold = true')
    listen(p); p.click('#ttsNext'); p.wait_for_timeout(600)
    check('Salmo en singular', log(p)[0]['text'] == 'Salmo 23, versículo 1.', log(p)[0]['text'])
    p.screenshot(path=OUT + 'escritorio.png')
    p.goto(base + '#judas-3'); wait(p)
    p.evaluate('window.__tts.log.length = 0'); listen(p)
    check('libro de un solo capítulo: «Judas, versículo 3»', log(p)[0]['text'] == 'Judas, versículo 3.', log(p)[0]['text'])
    p.click('#ttsStop')
    p.goto(base + '#2-reyes-2:11'); wait(p)
    p.evaluate('window.__tts.log.length = 0'); listen(p)
    check('«Segundo de Reyes»', log(p)[0]['text'] == 'Segundo de Reyes 2, versículo 11.', log(p)[0]['text'])
    check('sin errores (escritorio)', not errs, errs)
    b.close()
print('FALLAS:', fails if fails else 'ninguna')
