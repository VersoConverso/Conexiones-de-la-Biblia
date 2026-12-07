"""v40: escuchar en voz alta con la voz del propio dispositivo (síntesis de voz del navegador).
Lee lo que se ve en la lista: el versículo estudiado y sus conexiones, o los resultados de una búsqueda o de un número
Strong. Barra abajo con anterior, pausa, siguiente, velocidad, voz y detener; marca el pasaje que se está leyendo."""
W = '..'
s = open(f'{W}/index.v39_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:140])
    s = s.replace(old, new)

# ---------- HTML: botón junto al menú ⋮ y barra de lectura ----------
SPK = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path class="f" d="M4 9.5h3.5L12 6v12l-4.5-3.5H4z"/>'
       '<path d="M15.5 9.5a3.5 3.5 0 0 1 0 5"/><path d="M18 7a7 7 0 0 1 0 10"/></svg>')
rep('''              <div class="menu">
                <button class="btn" type="button" id="lsMenuBtn"''', '''              <button class="btn" type="button" id="lsListen" aria-pressed="false" aria-label="Escuchar en voz alta" title="Escuchar en voz alta" hidden>''' + SPK + '''</button>
              <div class="menu">
                <button class="btn" type="button" id="lsMenuBtn"''')
I = lambda body: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + body + '</svg>'
rep('''<div class="toast" id="toast" role="status" aria-live="polite" hidden></div>''', '''<div class="tts" id="tts" role="region" aria-label="Lectura en voz alta" hidden>
  <div class="tts-in">
    <button type="button" class="tts-where" id="ttsWhere" title="Ver lo que se está leyendo"><span class="tts-st" id="ttsState">Leyendo</span><span class="tts-ref" id="ttsRef"></span></button>
    <div class="tts-ctl">
      <button type="button" id="ttsPrev" aria-label="Anterior" title="Anterior">''' + I('<path d="M6.5 6v12"/><path class="f" d="M18 6l-9 6 9 6z"/>') + '''</button>
      <button type="button" id="ttsPlay" aria-label="Pausa" title="Pausa"></button>
      <button type="button" id="ttsNext" aria-label="Siguiente" title="Siguiente">''' + I('<path d="M17.5 6v12"/><path class="f" d="M6 6l9 6-9 6z"/>') + '''</button>
      <button type="button" id="ttsRate" aria-label="Velocidad: normal" title="Velocidad">1×</button>
      <div class="tts-vbox" id="ttsVbox" hidden><button type="button" id="ttsVoice" aria-haspopup="menu" aria-expanded="false" aria-controls="ttsVoices" aria-label="Voz" title="Voz">''' + I('<circle cx="9" cy="8" r="3.2"/><path d="M3.5 19c.6-3.2 2.8-5 5.5-5s4.9 1.8 5.5 5"/><path d="M16.5 6.2a4 4 0 0 1 0 5.6"/><path d="M19 4a7.2 7.2 0 0 1 0 10"/>') + '''</button>
        <div class="menu-pop" id="ttsVoices" role="menu" aria-label="Voz" hidden></div></div>
      <button type="button" id="ttsStop" aria-label="Detener" title="Detener">''' + I('<path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/>') + '''</button>
    </div>
  </div>
</div>
<div class="toast" id="toast" role="status" aria-live="polite" hidden></div>''')

# ---------- estilos ----------
rep('''#lsMenuBtn { display: grid; place-items: center; width: 36px; padding: 0; }''', '''#lsMenuBtn { display: grid; place-items: center; width: 36px; padding: 0; }
/* escuchar: el botón junto al menú, la barra de lectura abajo y el pasaje que se está leyendo */
#lsListen { display: grid; place-items: center; width: 36px; padding: 0; }
#lsListen[hidden] { display: none; }
#lsListen svg, .tts svg { width: 19px; height: 19px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
#lsListen svg .f, .tts svg .f { fill: currentColor; }
#lsListen[aria-pressed="true"] { background: var(--ink); border-color: var(--ink); color: var(--surface); }
.lv-head.tts-cur { background: var(--grid); box-shadow: inset 3px 0 0 var(--ink-2); }
/* en las filas, el fondo y la raya se dibujan por fuera (sin mover el texto, que no tiene margen a la izquierda) */
a.lv-go.tts-cur, a.ls-go.tts-cur { background: var(--grid); border-radius: 8px; box-shadow: 0 0 0 8px var(--grid), -3px 0 0 8px var(--ink-2); }
@media (max-width: 380px) { .ls-tools, .ls-tools .pnav { gap: 4px; } .ls-top { gap: 8px; } .ls-tools .pnav .btn, #lsListen, #lsMenuBtn { width: 32px; } }   /* que el título no ocupe tres líneas */
.tts { position: fixed; left: 0; right: 0; bottom: 0; z-index: 60; padding: 8px 10px calc(8px + env(safe-area-inset-bottom, 0px)); background: var(--surface); border-top: 1px solid var(--border); box-shadow: 0 -8px 24px rgba(0, 0, 0, 0.12); }
.tts[hidden] { display: none; }
.tts-in { display: flex; align-items: center; gap: 8px; max-width: 720px; margin: 0 auto; }
.tts-where { flex: 1 1 auto; min-width: 0; height: 44px; display: flex; flex-direction: column; justify-content: center; align-items: flex-start; padding: 0 6px; border: 0; border-radius: 8px; background: transparent; text-align: left; }
.tts-where:hover { background: var(--grid); }
.tts-st { font-size: 11.5px; line-height: 1.25; color: var(--ink-2); }
.tts-ref { max-width: 100%; font: 600 14px/1.25 var(--font-body); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.tts-ctl { display: flex; gap: 4px; flex: none; }
.tts-ctl button { width: 42px; height: 44px; padding: 0; display: grid; place-items: center; border: 1px solid var(--axis); border-radius: 8px; background: var(--surface); }
.tts-ctl button:hover { background: var(--grid); }
#ttsPlay { background: var(--ink); border-color: var(--ink); color: var(--surface); }
#ttsPlay:hover { background: var(--ink); opacity: 0.88; }
#ttsRate { font: 600 13px/1 var(--font-body); font-variant-numeric: tabular-nums; }
.tts-vbox { position: relative; }
.tts-vbox[hidden] { display: none; }
#ttsVoices { top: auto; bottom: calc(100% + 8px); min-width: 250px; max-height: min(60vh, 420px); overflow-y: auto; }
#ttsVoice[aria-expanded="true"] { background: var(--grid); }
#ttsVoices .sz-chk { flex: none; width: 18px; text-align: center; visibility: hidden; }
#ttsVoices [aria-checked="true"] .sz-chk { visibility: visible; }
#ttsVoices .sz-name { flex: 1 1 auto; min-width: 0; overflow: hidden; text-overflow: ellipsis; }
#ttsVoices .sz-name small { display: block; margin-top: 1px; font-size: 12px; color: var(--ink-2); }
#ttsVoices button { height: auto; min-height: 44px; padding-top: 6px; padding-bottom: 6px; }
body.tts-on .wrap { padding-bottom: 110px; }
body.tts-on .toast { bottom: calc(84px + env(safe-area-inset-bottom, 0px)); }
@media (max-width: 400px) { .tts { padding-left: 6px; padding-right: 6px; } .tts-in { gap: 4px; } .tts-ctl { gap: 3px; } .tts-ctl button { width: 40px; } }''')

# ---------- código ----------
JS = r'''
/* ---------- escuchar: la voz del propio teléfono o computadora (síntesis de voz del navegador) ----------
   Lee lo que se ve en la lista, en orden: el versículo estudiado (con «Las dos», en ambas versiones) y sus conexiones,
   o los resultados de una búsqueda o de un número Strong. Antes de cada pasaje dice su cita completa. No lee las
   conexiones de los versículos contraídos: con «Contraer todo» se escuchan solo los versículos estudiados.
   Cada pasaje se dice en frases de hasta 160 letras: así la pausa funciona igual en todos los navegadores
   (se corta la frase y al seguir se repite) y Chrome no corta las voces por internet, que paran a los 15 segundos. */
const TTS_OK = (() => { try { return !!window.speechSynthesis && typeof window.SpeechSynthesisUtterance === 'function'; } catch (_) { return false; } })();
const TTS_RATES = [0.8, 1, 1.2, 1.5], TTS_RATE_KEY = 'conexiones-biblia-velocidad', TTS_VOICE_KEY = 'conexiones-biblia-voz';
const TTS = { state: 'off', cur: null, k: 0, gen: 0, page: '', rate: 1, voice: null, ok: false, dog: 0, wake: null };
const ICON_PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path class="f" d="M8 5.5v13l10.5-6.5z"/></svg>';
const ICON_PAUSE = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path class="f" d="M7 5.5h3.5v13H7zM13.5 5.5H17v13h-3.5z"/></svg>';
/* «1 Juan» → «Primera de Juan»; «2 Reyes» → «Segundo de Reyes»; «Salmos 23» → «Salmo 23» */
function ttsBook(b) {
  const n = BOOKS[b][0], m = /^([123]) (.+)$/.exec(n);
  if (!m) return n === 'Salmos' ? 'Salmo' : n;
  return (/^(Samuel|Reyes|Crónicas)$/.test(m[2]) ? ['', 'Primero', 'Segundo'] : ['', 'Primera', 'Segunda', 'Tercera'])[+m[1]] + ' de ' + m[2];
}
/* la cita como se dice: «Mateo 24, versículo 12», «Santiago 4, versículos 1 al 4», «Judas, versículo 3» */
function ttsRef(v, x) {
  const c = verseChap[v], b = chapBook[c], e = Math.min(TOTAL - 1, v + x), c2 = verseChap[e];
  const s = ttsBook(b) + (BOOKS[b][4] === 1 ? '' : ' ' + chapNum[c]) + ', ';
  if (e === v) return s + 'versículo ' + verseNo(v);
  if (c2 === c) return s + 'versículos ' + verseNo(v) + (e === v + 1 ? ' y ' : ' al ') + verseNo(e);
  return s + 'versículo ' + verseNo(v) + ', al capítulo ' + chapNum[c2] + ', versículo ' + verseNo(e);
}
/* el texto de una fila, igual que se ve (hasta 8 versículos o 700 letras) */
function ttsRowText(v, x) {
  const e = Math.min(TOTAL - 1, v + x), out = [];
  let i = rowAt(v).s, shown = 0, used = 0;
  while (i <= e) {
    let j = i + 1; while (j < TOTAL && !vtext[j]) j++;
    const t = vtext[i];
    if (t) { if (shown && (shown >= 8 || used + t.length > 700)) break; out.push(t); used += t.length; shown++; }
    i = j;
  }
  return out.join(' ');
}
function ttsCut(t, re) {                                /* corta después de cada signo, sin perderlo */
  const out = []; let last = 0, m; re.lastIndex = 0;
  while ((m = re.exec(t))) { out.push(t.slice(last, m.index + m[0].length).trim()); last = m.index + m[0].length; }
  out.push(t.slice(last).trim());
  return out.filter(Boolean);
}
function ttsChunks(t, max = 160) {
  const out = []; let cur = '';
  const add = (p) => { if (cur && cur.length + 1 + p.length > max) { out.push(cur); cur = ''; } cur = cur ? cur + ' ' + p : p; };
  for (const f of ttsCut(t, /[.;:?!][»”’"]*\s+/g)) {
    if (f.length <= max) { add(f); continue; }
    for (const p of ttsCut(f, /,\s+/g)) {                /* frase muy larga: por comas y, si hace falta, por palabras */
      if (p.length <= max) { add(p); continue; }
      let w = '';
      for (const x of p.split(' ')) { if (w && w.length + 1 + x.length > max) { add(w); w = ''; } w = w ? w + ' ' + x : x; }
      if (w) add(w);
    }
  }
  if (cur) out.push(cur);
  return out;
}
/* lo que se puede leer, en el orden de la pantalla (sin las conexiones de los versículos contraídos) */
function ttsItems() {
  const out = [];
  for (const e of $('listBody').querySelectorAll('.ls-vt[data-v], a.lv-go[data-v]')) {
    if (e.closest('.ls-grp.closed > .ls-box')) continue;
    const own = e.classList.contains('ls-vt'), g = e.closest('.ls-grp');
    out.push({ e, own, key: (own ? 'o:' : 'r:') + e.dataset.v + ':' + (e.dataset.x || '') + ':' + (e.dataset.mv || '') + ':' + (g ? g.dataset.v : '') });
  }
  return out;
}
function ttsParts(it) {
  const v = +it.e.dataset.v;
  let s0, x, txt;
  if (it.own) {
    const r = rowAt(v); if (!r.text) return null;
    s0 = r.s; x = r.e - r.s; txt = [r.text];
    if (verPref === 'ambas' && VT.bes && it.e.classList.contains('lv-vt')) {     /* «Las dos»: también la BES */
      const b = []; for (let i = r.s; i <= r.e; i++) if (VT.bes[i]) b.push(VT.bes[i]);
      txt = ['Reina-Valera: ' + r.text, 'Español Sencillo: ' + b.join(' ')];
    }
  } else { s0 = v; x = +it.e.dataset.x || 0; txt = [ttsRowText(v, x)]; }
  const parts = [ttsRef(s0, x) + '.'];
  for (const t of txt) if (/[\p{L}\p{N}]/u.test(t.replace(/^(Reina-Valera|Español Sencillo): /, ''))) parts.push(...ttsChunks(t));
  if (parts.length < 2) return null;                    /* sin texto en esta versión: se salta */
  const bk = chapBook[verseChap[s0]], full = refText(s0, x);
  return { parts, short: BOOKS[bk][1] + ' ' + full.slice(BOOKS[bk][0].length + 1) };
}
const ttsPageKey = () => (pas.word ? 'w' + pas.word.s : pas.search != null ? 's' + pas.search : 'p' + pas.blocks.map((b) => b.v0 + '-' + b.v1).join(','))
  + '|' + verPref + '|' + (ls.cur ? ls.cur.view : '');
function ttsVoices() {
  let vs = [];
  try { vs = speechSynthesis.getVoices() || []; } catch (_) { /* sin voces */ }
  const rank = (v) => {                                 /* primero de México, luego de Estados Unidos o Latinoamérica, al final de España */
    const l = String(v.lang || '').replace('_', '-').toLowerCase();
    return (l === 'es-mx' ? 0 : l === 'es-us' || l === 'es-419' ? 1 : l === 'es-es' ? 3 : 2) * 2 + (v.localService === false ? 1 : 0);
  };
  return [...vs].filter((v) => /^es([-_]|$)/i.test(v.lang || '')).sort((a, b) => rank(a) - rank(b) || String(a.name).localeCompare(String(b.name)));
}
function ttsPickVoice() {
  const vs = ttsVoices(); let saved = '';
  try { saved = localStorage.getItem(TTS_VOICE_KEY) || ''; } catch (_) { /* sin memoria */ }
  TTS.voice = vs.find((v) => v.voiceURI === saved) || vs[0] || null;
  $('ttsVbox').hidden = vs.length < 2;
  return vs;
}
const TTS_LANGS = { mx: 'México', us: 'Estados Unidos', es: 'España', ar: 'Argentina', co: 'Colombia', cl: 'Chile', pe: 'Perú', ve: 'Venezuela', 419: 'Latinoamérica' };
const ttsLangName = (l) => { const r = String(l || '').split(/[-_]/)[1]; return (r && TTS_LANGS[r.toLowerCase()]) || l || 'Español'; };
function ttsUi() {
  const on = TTS.state !== 'off', play = TTS.state === 'play';
  $('tts').hidden = !on; document.body.classList.toggle('tts-on', on);
  const lb = $('lsListen'), t = on ? 'Dejar de escuchar' : 'Escuchar en voz alta';
  lb.setAttribute('aria-pressed', String(on)); lb.setAttribute('aria-label', t); lb.title = t;
  $('ttsState').textContent = play ? 'Leyendo' : 'En pausa';
  const pb = $('ttsPlay'), pt = play ? 'Pausa' : 'Seguir';
  pb.innerHTML = play ? ICON_PAUSE : ICON_PLAY; pb.setAttribute('aria-label', pt); pb.title = pt;
  const rb = $('ttsRate');
  rb.textContent = TTS.rate + '×'; rb.setAttribute('aria-label', 'Velocidad: ' + (TTS.rate === 1 ? 'normal' : TTS.rate + ' veces'));
}
/* que se vea el pasaje que se lee (debajo del versículo fijo de arriba y arriba de la barra) */
function ttsReveal(hl) {
  if (!hl || !hl.isConnected) return;
  const r = hl.getBoundingClientRect(), bottom = window.innerHeight - ($('tts').offsetHeight || 0);
  const g = hl.closest('.ls-grp.lv'), hd = g && !hl.classList.contains('lv-head') ? g.querySelector('.lv-head') : null;
  const top = hd && !hd.classList.contains('nostick') ? hd.offsetHeight : 0;
  if (r.top >= top + 2 && r.bottom <= bottom - 2) return;
  const room = bottom - top, y = r.height < room ? r.top - top - Math.min(24, (room - r.height) / 2) : r.top - top - 8;
  window.scrollBy({ top: y, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
}
const ttsMark = (it) => (it.own ? it.e.closest('.lv-head') || it.e.closest('a.ls-go') || it.e : it.e);
function ttsSet(it, p) {
  if (TTS.cur) TTS.cur.hl.classList.remove('tts-cur');
  const hl = ttsMark(it);
  TTS.cur = { e: it.e, key: it.key, own: it.own, hl, parts: p.parts };
  TTS.k = 0;
  hl.classList.add('tts-cur');
  $('ttsRef').textContent = p.short;
  ttsReveal(hl);
}
/* mantener la pantalla encendida mientras lee (si el navegador lo permite): al apagarse, casi todos dejan de leer */
function ttsWake(on) {
  try {
    if (on && !TTS.wake && navigator.wakeLock && document.visibilityState === 'visible') {
      TTS.wake = 1;
      navigator.wakeLock.request('screen').then((w) => {
        if (TTS.state !== 'play') { w.release().catch(() => {}); TTS.wake = null; return; }
        TTS.wake = w; w.addEventListener('release', () => { if (TTS.wake === w) TTS.wake = null; });
      }, () => { TTS.wake = null; });
    } else if (!on && TTS.wake) { const w = TTS.wake; TTS.wake = null; if (w !== 1) w.release().catch(() => {}); }
  } catch (_) { TTS.wake = null; }
}
function ttsSay() {
  const c = TTS.cur; if (!c || TTS.state !== 'play') return;
  const g = ++TTS.gen, u = new SpeechSynthesisUtterance(c.parts[TTS.k]);
  if (TTS.voice) { u.voice = TTS.voice; u.lang = TTS.voice.lang; } else u.lang = 'es-MX';
  u.rate = TTS.rate;
  u.onstart = () => { if (g === TTS.gen) { TTS.ok = true; clearTimeout(TTS.dog); } };
  u.onend = () => {
    if (g !== TTS.gen || TTS.state !== 'play') return;
    if (++TTS.k < c.parts.length) ttsSay(); else ttsGo(1, true);
  };
  u.onerror = (e) => {
    if (g !== TTS.gen) return;
    const er = e && e.error;
    ttsPause();
    if (er === 'interrupted' || er === 'canceled') return;   /* lo cortó el sistema (otra app, la pantalla): queda en pausa */
    toast(er === 'not-allowed' ? 'Toca ▶ para seguir escuchando.'
      : er === 'language-unavailable' || er === 'voice-unavailable' ? 'No hay voz en español en este dispositivo; se instala en sus ajustes de voz.'
      : 'No se pudo leer en voz alta.');
  };
  clearTimeout(TTS.dog);
  if (!TTS.ok) TTS.dog = setTimeout(() => {               /* nunca empezó: este navegador o visor no tiene voz */
    if (g !== TTS.gen || TTS.ok || speechSynthesis.speaking) return;
    ttsStop(); toast('Aquí no se puede leer en voz alta. Abre la página en Chrome o Safari.');
  }, 8000);
  try {
    if (speechSynthesis.speaking || speechSynthesis.pending) {   /* tras cortar otra frase, Chrome necesita un momento */
      speechSynthesis.cancel(); setTimeout(() => { if (g === TTS.gen) speechSynthesis.speak(u); }, 60);
    } else speechSynthesis.speak(u);
  } catch (_) { ttsStop(); toast('No se pudo leer en voz alta.'); }
}
/* el pasaje siguiente (d = 1) o anterior (d = -1) entre los que se ven; al terminar, pide más si hay «Ver más» */
function ttsGo(d, auto) {
  const c = TTS.cur; if (!c) return;
  let items = ttsItems(), n = items.findIndex((x) => x.e === c.e);
  if (n < 0) n = items.findIndex((x) => x.key === c.key);
  if (n >= 0) n += d;
  else if (c.e.isConnected) {                           /* quedó oculto (versículo contraído): el que sigue o el anterior */
    const f = items.findIndex((x) => c.e.compareDocumentPosition(x.e) & Node.DOCUMENT_POSITION_FOLLOWING);
    n = (f < 0 ? items.length : f) - (d < 0 ? 1 : 0);
  } else { ttsStop(); return; }                         /* la lista cambió y ya no está: no se sabe por dónde seguir */
  for (;;) {
    for (; n >= 0 && n < items.length; n += d) {
      const p = ttsParts(items[n]);
      if (p) { ttsSet(items[n], p); if (TTS.state === 'play') ttsSay(); return; }
    }
    const more = d > 0 && auto ? $('listBody').querySelector('.wd-more') : null;
    if (more && !more.hidden && !more.disabled) {
      more.click();
      const all = ttsItems();
      if (all.length > items.length) { n = items.length; items = all; continue; }
    }
    break;
  }
  if (d < 0) { TTS.k = 0; if (TTS.state === 'play') ttsSay(); return; }   /* ya era el primero: vuelve a empezarlo */
  ttsStop();
  if (auto) toast('Terminó la lectura.');
}
function ttsStart() {
  if (!TTS_OK) return;
  if (vstate !== 'ready') { toast('Todavía se está cargando el texto.'); return; }
  const items = ttsItems();
  let n = 0, p = null;
  for (; n < items.length && !(p = ttsParts(items[n])); n++);
  if (!p) { toast('No hay texto para leer.'); return; }
  ttsPickVoice();
  TTS.state = 'play'; TTS.ok = false; TTS.page = ttsPageKey();
  ttsUi(); ttsSet(items[n], p); ttsWake(true);
  ttsSay();
}
function ttsPause() {
  if (TTS.state !== 'play') return;
  TTS.state = 'pause'; TTS.gen++; clearTimeout(TTS.dog);
  try { speechSynthesis.cancel(); } catch (_) { /* nada */ }
  ttsUi(); ttsWake(false);
}
function ttsResume() {
  if (TTS.state !== 'pause' || !TTS.cur) return;
  TTS.state = 'play'; ttsUi(); ttsWake(true); ttsSay();       /* repite la frase que se cortó */
}
function ttsStop() {
  if (TTS.state === 'off') return;
  TTS.state = 'off'; TTS.gen++; clearTimeout(TTS.dog);
  try { speechSynthesis.cancel(); } catch (_) { /* nada */ }
  if (TTS.cur) TTS.cur.hl.classList.remove('tts-cur');
  TTS.cur = null; setVoiceMenu(false); ttsUi(); ttsWake(false);
}
/* después de dibujar la lista: el botón, y si se estaba leyendo, sigue con la misma fila (o se detiene si es otra página) */
function ttsKick() { if (TTS_OK) Promise.resolve().then(ttsAfter); }
function ttsAfter() {
  const has = !$('resCard').hidden && (!!pas.word || pas.search != null || pas.blocks.length > 0);
  $('lsListen').hidden = !has;
  if (TTS.state === 'off') return;
  if (!has || ttsPageKey() !== TTS.page) { ttsStop(); return; }
  const c = TTS.cur; if (!c || c.e.isConnected) return;
  const it = ttsItems().find((x) => x.key === c.key);
  if (it) { c.hl.classList.remove('tts-cur'); c.e = it.e; c.hl = ttsMark(it); c.hl.classList.add('tts-cur'); }
}
function setVoiceMenu(open) {
  const m = $('ttsVoices'), b = $('ttsVoice');
  if (m.hidden === !open) return;
  m.hidden = !open; b.setAttribute('aria-expanded', String(open));
  if (!open) return;
  m.textContent = '';
  for (const v of ttsVoices()) {
    const it = el('button'); it.type = 'button'; it.dataset.uri = v.voiceURI;
    it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', String(!!TTS.voice && v.voiceURI === TTS.voice.voiceURI));
    const chk = el('span', 'sz-chk', '✓'), nm = el('span', 'sz-name', v.name);
    chk.setAttribute('aria-hidden', 'true');
    nm.append(el('small', null, ttsLangName(v.lang) + (v.localService === false ? ' · por internet' : '')));
    it.append(chk, nm); m.append(it);
  }
  const f = m.querySelector('[aria-checked="true"]') || m.querySelector('button'); if (f) f.focus();
}
function wireTts() {
  if (!TTS_OK) return;
  try { const r = parseFloat(localStorage.getItem(TTS_RATE_KEY)); if (TTS_RATES.includes(r)) TTS.rate = r; } catch (_) { /* sin memoria */ }
  ttsPickVoice();
  const vc = () => { ttsPickVoice(); };
  if (speechSynthesis.addEventListener) speechSynthesis.addEventListener('voiceschanged', vc); else speechSynthesis.onvoiceschanged = vc;
  $('lsListen').addEventListener('click', () => { if (TTS.state === 'off') ttsStart(); else ttsStop(); });
  $('ttsPlay').addEventListener('click', () => { if (TTS.state === 'play') ttsPause(); else ttsResume(); });
  $('ttsPrev').addEventListener('click', () => ttsGo(-1, false));
  $('ttsNext').addEventListener('click', () => ttsGo(1, false));
  $('ttsStop').addEventListener('click', () => { ttsStop(); $('lsListen').focus({ preventScroll: true }); });
  $('ttsWhere').addEventListener('click', () => { if (TTS.cur) { const hl = TTS.cur.hl; hl.scrollIntoView({ block: 'center', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); } });
  $('ttsRate').addEventListener('click', () => {
    TTS.rate = TTS_RATES[(TTS_RATES.indexOf(TTS.rate) + 1) % TTS_RATES.length];
    try { localStorage.setItem(TTS_RATE_KEY, String(TTS.rate)); } catch (_) { /* sin memoria: vale mientras la página esté abierta */ }
    ttsUi();
    if (TTS.state === 'play') ttsSay();                 /* la frase actual, ya con la nueva velocidad */
  });
  const m = $('ttsVoices'), vb = $('ttsVoice');
  vb.addEventListener('click', () => setVoiceMenu(m.hidden));
  m.addEventListener('click', (e) => {
    const it = e.target.closest && e.target.closest('[role="menuitemradio"]'); if (!it) return;
    const v = ttsVoices().find((x) => x.voiceURI === it.dataset.uri);
    if (v) { TTS.voice = v; try { localStorage.setItem(TTS_VOICE_KEY, v.voiceURI); } catch (_) { /* sin memoria */ } }
    setVoiceMenu(false); vb.focus({ preventScroll: true });
    if (TTS.state === 'play') ttsSay();
  });
  m.addEventListener('keydown', (e) => {
    const items = [...m.querySelectorAll('button')], i = items.indexOf(document.activeElement);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); const n = items.length, d = e.key === 'ArrowDown' ? 1 : -1;
      if (n) items[i < 0 ? (d > 0 ? 0 : n - 1) : (i + d + n) % n].focus();
    } else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); setVoiceMenu(false); vb.focus(); }
    else if (e.key === 'Tab') setVoiceMenu(false);
  });
  document.addEventListener('click', (e) => { if (!m.hidden && !(e.target.closest && e.target.closest('.tts-vbox'))) setVoiceMenu(false); });
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible' && TTS.state === 'play') ttsWake(true); });
  window.addEventListener('pagehide', () => { try { speechSynthesis.cancel(); } catch (_) { /* nada */ } });   /* que no siga hablando al salir */
  ttsUi();
}
'''
rep('''/* menú ⋮ del título */''', JS.lstrip('\n') + '''
/* menú ⋮ del título */''')
rep('''function renderLista() {
  if (!ready) return;
  hideVtip(); setMenu(false); pressCancel();''', '''function renderLista() {
  if (!ready) return;
  hideVtip(); setMenu(false); pressCancel(); ttsKick();''')
rep('''  wireLista(); wireSources(); wireSize(); wireRecent(); showNews();''', '''  wireLista(); wireSources(); wireSize(); wireRecent(); wireTts(); showNews();''')

# ---------- avisos largos en varias líneas (antes se cortaban con «…») ----------
rep('''function toast(msg) {
  const t = $('toast'); t.textContent = msg; t.hidden = false;''', '''function toast(msg) {
  const t = $('toast'); t.textContent = msg; t.hidden = false; t.classList.toggle('long', msg.length > 42);''')
rep('''.toast[hidden] { display: none; }''', '''.toast[hidden] { display: none; }
.toast.long { width: max-content; max-width: min(420px, calc(100vw - 32px)); white-space: normal; text-align: center; border-radius: 16px; line-height: 1.35; }''')
rep('''  clearTimeout(toastTimer); toastTimer = setTimeout(() => { t.hidden = true; }, 2000);''', '''  clearTimeout(toastTimer); toastTimer = setTimeout(() => { t.hidden = true; }, msg.length > 42 ? 4000 : 2000);''')

# ---------- novedades ----------
rep('''const NOVEDADES = {
  id: '2026-11-29.4', fecha: '29 de noviembre de 2026',
  consejos: [
    ['Nuevo: Biblia en Español Sencillo.', ' En «Aa» elige «Español Sencillo» para leer en español actual, o «Las dos» para compararla con la Reina-Valera 1909.'],
    ['Nuevo: hebreo y griego.', ' Junto a cada versículo, toca «Hebreo» o «Griego» para ver sus palabras originales; toca una para ver su significado y dónde más aparece.'],
    ['¿Conoces el número Strong?', ' Escríbelo en el cuadro de búsqueda; por ejemplo, G26 (ἀγάπη, amor) o H2617 (חֶסֶד, misericordia). En los resultados va resaltada la palabra española que la traduce.']
  ]
};''', '''const NOVEDADES = {
  id: '2026-11-30.1', fecha: '30 de noviembre de 2026',
  consejos: [
    ['Nuevo: escuchar.', ' Toca la bocina, junto a ⋮, y la voz de tu teléfono lee el versículo y sus conexiones, en la versión que elegiste en «Aa». Lo que está leyendo se marca en la lista.',
      ' Abre la página en Chrome o Safari: junto a ⋮ aparece una bocina, y la voz del teléfono lee el versículo y sus conexiones.'],
    ['Abajo están los controles:', ' anterior, pausa, siguiente, velocidad y, si tu teléfono tiene varias, la voz.'],
    ['¿Solo el capítulo?', ' Con «Contraer todo» (en ⋮) se escuchan solo los versículos que estudias, sin sus conexiones.']
  ]
};''')

# ---------- fuentes y método ----------
rep('''    <p>La <b>Biblia en Español Sencillo</b> 2026,''', '''    <p><b>Escuchar.</b> La lectura en voz alta usa las voces que ya trae tu teléfono o computadora (la síntesis de voz del navegador); por eso la voz y el acento dependen del dispositivo, y en algunas apps que muestran páginas por dentro no está disponible (ahí no aparece el botón). Antes de cada pasaje se dice su cita, y se lee el mismo texto que se ve: con «Las dos», el versículo que estudias en ambas versiones. Algunas voces de computadora funcionan por internet; las del teléfono suelen funcionar sin conexión.</p>
    <p>La <b>Biblia en Español Sencillo</b> 2026,''')
rep('''Se quitaron las marcas de palabra y los nombres de quien habla en el Cantar de los Cantares, y se conserva «Selah».''',
    '''Se quitaron las marcas de palabra (también las que venían dentro de «Selah») y los nombres de quien habla en el Cantar de los Cantares, y se conserva «Selah».''')

rep('''  for (const [b, t] of NOVEDADES.consejos) { const li = el('li'); li.append(el('b', null, b), t); ol.append(li); }''',
    '''  for (const [b, t, alt] of NOVEDADES.consejos) { const li = el('li'); li.append(el('b', null, b), alt && !TTS_OK ? alt : t); ol.append(li); }   /* alt: donde no hay voces */''')

open(f'{W}/build/index.html', 'w', encoding='utf-8').write(s)
print('ok')
