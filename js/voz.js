'use strict';
/* ---------- escuchar: la voz del propio teléfono o computadora (síntesis de voz del navegador) ----------
   Lee lo que se ve en la lista, en orden: el versículo estudiado (con «Las dos», en ambas versiones) y sus conexiones,
   o los resultados de una búsqueda o de un número Strong. Antes de cada pasaje dice su cita completa. No lee las
   conexiones de los versículos contraídos: con «Contraer todo» se escuchan solo los versículos estudiados.
   Cada pasaje se dice en frases de hasta 160 letras: así la pausa funciona igual en todos los navegadores
   (se corta la frase y al seguir se repite) y Chrome no corta las voces por internet, que paran a los 15 segundos. */
const TTS_OK = (() => { try { return !!window.speechSynthesis && typeof window.SpeechSynthesisUtterance === 'function'; } catch (_) { return false; } })();
/* velocidades: «1×» es 0.8 de la velocidad del navegador, que para leer la Biblia se oye apresurada (0.5× es 0.4) */
const TTS_SPEEDS = [[0.5, 'muy lenta'], [0.75, 'lenta'], [1, 'normal'], [1.25, 'rápida'], [1.5, 'muy rápida']], TTS_BASE = 0.8;
const TTS_RATE_KEY = 'conexiones-biblia-velocidad', TTS_VOICE_KEY = 'conexiones-biblia-voz';
const ttsSpeedName = (r) => (TTS_SPEEDS.find(([x]) => x === r) || [0, ''])[1];
const TTS = { state: 'off', cur: null, k: 0, gen: 0, page: '', rate: 1, voice: null, ok: false, dog: 0, wake: null, timer: 0, tmin: 0, tick: 0 };
/* temporizador: la voz se detiene al cumplirse, al terminar el versículo que lee (en pausa, se detiene ahí mismo) */
const TTS_TIMERS = [0, 15, 30, 45, 60];
function ttsTimerSet(min) {
  clearInterval(TTS.tick); TTS.tick = 0;
  TTS.tmin = min; TTS.timer = min ? Date.now() + min * 60000 : 0;
  if (min) TTS.tick = setInterval(ttsTimerTick, 15000);
  ttsUi();
}
const ttsTimerLeft = () => Math.max(0, Math.ceil((TTS.timer - Date.now()) / 60000));
const ttsTimerDue = () => !!TTS.timer && Date.now() >= TTS.timer;
function ttsTimerTick() {
  if (!TTS.timer) return;
  if (ttsTimerDue() && TTS.state === 'pause') { ttsStop(); toast('Se cumplió el temporizador.'); return; }
  ttsUi();
}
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
  if (rd.on) {                                          /* Lectura: cada versículo (o fila de la RV1909), en el orden en que se ve */
    for (const e of $('listBody').querySelectorAll('.rd-v[data-v]')) out.push({ e, own: false, rd: true, key: 'v:' + e.dataset.ver + ':' + e.dataset.v });
    return out;
  }
  for (const e of $('listBody').querySelectorAll('.ls-vt[data-v], a.lv-go[data-v]')) {
    if (e.closest('.ls-grp.closed > .ls-box')) continue;
    const own = e.classList.contains('ls-vt'), g = e.closest('.ls-grp');
    out.push({ e, own, key: (own ? 'o:' : 'r:') + e.dataset.v + ':' + (e.dataset.x || '') + ':' + (e.dataset.mv || '') + ':' + (g ? g.dataset.v : '') });
  }
  return out;
}
function ttsParts(it) {
  if (it.rd) {                                          /* Lectura: la cita solo donde la marca la página (al empezar un pasaje o un capítulo) */
    const v = +it.e.dataset.v, x = +it.e.dataset.e - v, T = txOf(it.e.dataset.ver) || vtext || [], tx = T[v] || '';
    const say = it.say != null ? it.say : it.e.dataset.say, parts = say ? [say + '.'] : [];
    if (/[\p{L}\p{N}]/u.test(tx)) parts.push(...ttsChunks(tx)); else return null;
    const bk = chapBook[verseChap[v]], full = refText(v, x);
    return { parts, short: BOOKS[bk][1] + ' ' + full.slice(BOOKS[bk][0].length + 1) };
  }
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
  + '|' + verPref + '|' + (ls.cur ? ls.cur.view : '') + '|' + (rd.on ? 'L' : 'E');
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
  const t2 = on ? t : 'Escuchar desde aquí';
  $('rdListen').setAttribute('aria-pressed', String(on)); $('rdListen').setAttribute('aria-label', t2); $('rdListen').title = t2;
  const left = TTS.timer ? ttsTimerLeft() : 0, tm = !TTS.timer ? '' : left > 0 ? ' · ' + left + ' min' : ' · último versículo';
  $('ttsState').textContent = (play ? 'Leyendo' : 'En pausa') + tm;
  $('ttsWhere').title = 'Ver lo que se está leyendo' + (TTS.timer ? (left > 0 ? '. Se detiene en ' + left + (left === 1 ? ' minuto' : ' minutos') : '. Se detiene al terminar este versículo') : '');
  const pb = $('ttsPlay'), pt = play ? 'Pausa' : 'Seguir';
  pb.innerHTML = play ? ICON_PAUSE : ICON_PLAY; pb.setAttribute('aria-label', pt); pb.title = pt;
  const rb = $('ttsRate');
  rb.textContent = TTS.rate + '×'; rb.classList.toggle('tm-on', !!TTS.timer);
  rb.setAttribute('aria-label', 'Velocidad: ' + TTS.rate + '×, ' + ttsSpeedName(TTS.rate) + (TTS.timer ? '. Temporizador: ' + (left > 0 ? left + ' min' : 'al terminar este versículo') : ''));
}
/* que se vea el pasaje que se lee (debajo del versículo fijo de arriba y arriba de la barra) */
function ttsReveal(hl) {                                /* lo que se lee, arriba, debajo de la barra (ver ttsTarget) */
  if (!hl || !hl.isConnected) return;
  tailSync();
  const y = Math.max(0, Math.round(ttsTarget(hl)));
  if (Math.abs(y - window.scrollY) < 3) return;
  window.scrollTo({ top: y, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
}
const ttsMark = (it) => (it.own ? it.e.closest('.lv-head') || it.e.closest('a.ls-go') || it.e : it.e);
function ttsSet(it, p) {
  if (TTS.cur) TTS.cur.hl.classList.remove('tts-cur');
  const hl = ttsMark(it);
  TTS.cur = { e: it.e, key: it.key, own: it.own, hl, parts: p.parts };
  TTS.k = 0;
  hl.classList.add('tts-cur'); pinSync();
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
  u.rate = Math.round(TTS.rate * TTS_BASE * 100) / 100;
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
  if (auto && ttsTimerDue()) { ttsStop(); toast('Se cumplió el temporizador.'); return; }   /* terminó el versículo: se detiene */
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
  if (vstate !== 'ready' && !(rd.on && $('listBody').querySelector('.rd-v'))) { toast('Todavía se está cargando el texto.'); return; }
  const items = ttsItems();
  let n = 0, p = null;
  for (; n < items.length && !(p = ttsParts(items[n])); n++);
  if (!p) { toast('No hay texto para leer.'); return; }
  ttsPickVoice();
  TTS.state = 'play'; TTS.ok = false; TTS.page = ttsPageKey();
  ttsUi(); ttsSet(items[n], p); ttsWake(true);
  ttsSay();
}
/* «Escuchar desde aquí» (hoja de un versículo): empieza en ese versículo y dice su cita */
function ttsStartAt(span) {
  if (!TTS_OK || !span) return;
  if (TTS.state !== 'off') ttsStop();
  const it = ttsItems().find((x) => x.e === span); if (!it) return;
  if (it.rd) it.say = ttsRef(+span.dataset.v, +span.dataset.e - +span.dataset.v);
  const p = ttsParts(it); if (!p) return;
  ttsPickVoice();
  TTS.state = 'play'; TTS.ok = false; TTS.page = ttsPageKey();
  ttsUi(); ttsSet(it, p); ttsWake(true);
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
  TTS.cur = null; clearInterval(TTS.tick); TTS.tick = 0; TTS.timer = 0; TTS.tmin = 0;   /* el temporizador es de cada lectura */
  pinSync(); setVoiceMenu(false); setRateMenu(false); ttsUi(); ttsWake(false);
}
/* después de dibujar la lista: el botón, y si se estaba leyendo, sigue con la misma fila (o se detiene si es otra página) */
function ttsKick() { if (TTS_OK) Promise.resolve().then(ttsAfter); }
function ttsAfter() {
  const has = !$('resCard').hidden && (!!pas.word || pas.search != null || pas.blocks.length > 0);
  $('lsListen').hidden = !has;
  rdRunSync();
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
  setRateMenu(false);
  m.textContent = '';
  for (const v of ttsVoices()) {
    const it = el('button'); it.type = 'button'; it.dataset.uri = v.voiceURI;
    it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', String(!!TTS.voice && v.voiceURI === TTS.voice.voiceURI));
    const chk = chkEl('sz-chk'), nm = el('span', 'sz-name', v.name);
    chk.setAttribute('aria-hidden', 'true');
    nm.append(el('small', null, ttsLangName(v.lang) + (v.localService === false ? ' · por internet' : '')));
    it.append(chk, nm); m.append(it);
  }
  const f = m.querySelector('[aria-checked="true"]') || m.querySelector('button'); if (f) f.focus();
}
function setRateMenu(open) {
  const m = $('ttsRates'), b = $('ttsRate');
  if (m.hidden === !open) return;
  m.hidden = !open; b.setAttribute('aria-expanded', String(open));
  if (!open) return;
  setVoiceMenu(false);
  m.textContent = '';
  for (const [r, name] of TTS_SPEEDS) {
    const it = el('button'); it.type = 'button'; it.dataset.rate = String(r);
    it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', String(r === TTS.rate));
    const chk = chkEl('sz-chk'), nm = el('span', 'sz-name', r + '×');
    chk.setAttribute('aria-hidden', 'true');
    nm.append(el('small', null, name));
    it.append(chk, nm); m.append(it);
  }
  const sep = el('div', 'mn-sep'), lab = el('div', 'mn-lab', 'Detener en (minutos)'), row = el('div', 'tm-row');
  sep.setAttribute('role', 'separator'); lab.setAttribute('role', 'presentation');
  row.setAttribute('role', 'group'); row.setAttribute('aria-label', 'Temporizador');
  for (const n of TTS_TIMERS) {
    const it = el('button', null, n ? String(n) : 'No'); it.type = 'button'; it.dataset.min = String(n);
    it.setAttribute('role', 'menuitemradio'); it.setAttribute('aria-checked', String(n === TTS.tmin));
    it.setAttribute('aria-label', n ? 'Detener en ' + n + ' minutos' : 'Sin temporizador');
    row.append(it);
  }
  m.append(sep, lab, row);
  const f = m.querySelector('[data-rate][aria-checked="true"]'); if (f) f.focus();
}
/* flechas, Escape y Tab dentro de una lista de la barra */
function ttsMenuKeys(m, close, btn) {
  m.addEventListener('keydown', (e) => {
    const items = [...m.querySelectorAll('button')], i = items.indexOf(document.activeElement);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); const n = items.length, d = e.key === 'ArrowDown' ? 1 : -1;
      if (n) items[i < 0 ? (d > 0 ? 0 : n - 1) : (i + d + n) % n].focus();
    } else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); close(); btn.focus(); }
    else if (e.key === 'Tab') close();
  });
}
function wireTts() {
  if (!TTS_OK) return;
  try {                                                 /* la versión anterior guardaba la velocidad del navegador (0.8, 1, 1.2 o 1.5) */
    const r = parseFloat(localStorage.getItem(TTS_RATE_KEY)), k = TTS_SPEEDS.some(([x]) => x === r) ? r : { 0.8: 1, 1.2: 1.5 }[r];
    if (k) TTS.rate = k;
  } catch (_) { /* sin memoria */ }
  ttsPickVoice();
  const vc = () => { ttsPickVoice(); };
  if (speechSynthesis.addEventListener) speechSynthesis.addEventListener('voiceschanged', vc); else speechSynthesis.onvoiceschanged = vc;
  $('lsListen').addEventListener('click', () => { if (TTS.state === 'off') ttsStart(); else ttsStop(); });
  $('ttsPlay').addEventListener('click', () => { if (TTS.state === 'play') ttsPause(); else ttsResume(); });
  $('ttsPrev').addEventListener('click', () => ttsGo(-1, false));
  $('ttsNext').addEventListener('click', () => ttsGo(1, false));
  $('ttsStop').addEventListener('click', () => { ttsStop(); $('lsListen').focus({ preventScroll: true }); });
  $('ttsWhere').addEventListener('click', () => { if (TTS.cur) ttsReveal(TTS.cur.hl); });
  const rm = $('ttsRates'), rb = $('ttsRate');
  rb.addEventListener('click', () => setRateMenu(rm.hidden));
  rm.addEventListener('click', (e) => {
    const it = e.target.closest && e.target.closest('[role="menuitemradio"]'); if (!it) return;
    if (it.dataset.min != null) {                       /* temporizador */
      const n = +it.dataset.min; ttsTimerSet(n);
      setRateMenu(false); rb.focus({ preventScroll: true });
      toast(n ? 'La voz se detendrá en ' + n + ' minutos.' : 'Sin temporizador.');
      return;
    }
    TTS.rate = +it.dataset.rate;
    try { localStorage.setItem(TTS_RATE_KEY, String(TTS.rate)); } catch (_) { /* sin memoria: vale mientras la página esté abierta */ }
    setRateMenu(false); rb.focus({ preventScroll: true }); ttsUi();
    if (TTS.state === 'play') ttsSay();                 /* la frase actual, ya con la nueva velocidad */
  });
  ttsMenuKeys(rm, () => setRateMenu(false), rb);
  document.addEventListener('click', (e) => { if (!rm.hidden && !(e.target.closest && e.target.closest('.tts-rbox'))) setRateMenu(false); });
  const m = $('ttsVoices'), vb = $('ttsVoice');
  vb.addEventListener('click', () => setVoiceMenu(m.hidden));
  m.addEventListener('click', (e) => {
    const it = e.target.closest && e.target.closest('[role="menuitemradio"]'); if (!it) return;
    const v = ttsVoices().find((x) => x.voiceURI === it.dataset.uri);
    if (v) { TTS.voice = v; try { localStorage.setItem(TTS_VOICE_KEY, v.voiceURI); } catch (_) { /* sin memoria */ } }
    setVoiceMenu(false); vb.focus({ preventScroll: true });
    if (TTS.state === 'play') ttsSay();
  });
  ttsMenuKeys(m, () => setVoiceMenu(false), vb);
  document.addEventListener('click', (e) => { if (!m.hidden && !(e.target.closest && e.target.closest('.tts-vbox'))) setVoiceMenu(false); });
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible' && TTS.state === 'play') ttsWake(true); });
  window.addEventListener('pagehide', () => { try { speechSynthesis.cancel(); } catch (_) { /* nada */ } });   /* que no siga hablando al salir */
  ttsUi();
}

/* menú ⋮ del título */
let menuSrc = 'head';                                   /* de dónde se abrió el menú ⋮: del título o de la barra de arriba */
function setMenu(open, focusFirst, src) {
  const m = $('lsMenu'), b = $('lsMenuBtn'), rb = $('rdMenuBtn');
  if (open) {                                           /* el mismo menú, debajo del botón que lo abrió */
    menuSrc = src === 'bar' ? 'bar' : src === 'tb' ? 'tb' : 'head';
    const box = menuSrc === 'bar' ? $('rdMenuBox') : menuSrc === 'tb' ? $('tbMenuBox') : b.parentElement;
    if (m.parentElement !== box) box.append(m);
  }
  if (open) syncMenuItems();                            /* lo que aplica ahora (p. ej., si ya todo está contraído) */
  m.hidden = !open;
  b.setAttribute('aria-expanded', String(open && menuSrc === 'head')); rb.setAttribute('aria-expanded', String(open && menuSrc === 'bar'));
  $('tbMenuBtn').setAttribute('aria-expanded', String(open && menuSrc === 'tb'));
  if (open) { hideVtip(); if (focusFirst) { const f = m.querySelector('button:not(:disabled):not([hidden])'); if (f) f.focus(); } }
}
function wireMenu() {
  const m = $('lsMenu'), b = $('lsMenuBtn'), rb = $('rdMenuBtn');
  b.addEventListener('click', (e) => setMenu(m.hidden || menuSrc !== 'head', e.detail === 0, 'head'));   /* con teclado (detail 0) entra a la primera opción */
  rb.addEventListener('click', (e) => setMenu(m.hidden || menuSrc !== 'bar', e.detail === 0, 'bar'));
  const tb = $('tbMenuBtn');
  tb.addEventListener('click', (e) => setMenu(m.hidden || menuSrc !== 'tb', e.detail === 0, 'tb'));
  tb.addEventListener('keydown', (e) => { if (e.key === 'ArrowDown' && !m.hidden) { e.preventDefault(); const f = m.querySelector('button:not(:disabled):not([hidden])'); if (f) f.focus(); } });
  $('lsListenMi').addEventListener('click', () => { if (TTS.state !== 'off') ttsStop(); else rdRunListen(); });
  rb.addEventListener('keydown', (e) => { if (e.key === 'ArrowDown' && !m.hidden) { e.preventDefault(); const f = m.querySelector('button:not(:disabled):not([hidden])'); if (f) f.focus(); } });
  m.addEventListener('click', (e) => { const it = e.target.closest('button'); if (it && !it.disabled) setMenu(false); });
  document.addEventListener('click', (e) => { if (!m.hidden && !(e.target.closest && e.target.closest('.menu'))) setMenu(false); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !m.hidden) setMenu(false); });
  b.addEventListener('keydown', (e) => { if (e.key === 'ArrowDown' && !m.hidden) { e.preventDefault(); const f = m.querySelector('button:not(:disabled):not([hidden])'); if (f) f.focus(); } });
  m.addEventListener('keydown', (e) => {
    const items = [...m.querySelectorAll('button:not(:disabled):not([hidden])')], i = items.indexOf(document.activeElement);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); const n = items.length; if (!n) return;
      const d = e.key === 'ArrowDown' ? 1 : -1; items[i < 0 ? (d > 0 ? 0 : n - 1) : (i + d + n) % n].focus();
    }
    else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); setMenu(false); (menuSrc === 'bar' ? rb : menuSrc === 'tb' ? $('tbMenuBtn') : b).focus(); }
    else if (e.key === 'Tab') setMenu(false);
  });
}
function wireLista() {
  $('lsort').addEventListener('change', () => { ls.sort = $('lsort').value; renderLista(); });
  $('lsBook').addEventListener('change', () => { ls.book = $('lsBook').value; renderLista(); });
  $('fltBtn').addEventListener('click', () => {
    const box = $('fltBox'), open = box.hidden;
    box.hidden = !open; $('fltBtn').setAttribute('aria-expanded', String(open));
  });
  $('lsOpen').addEventListener('click', () => keepPlace(placeRef(null), openAll));   /* lo que se ve se queda en su lugar */
  $('lsClose').addEventListener('click', () => keepPlace(placeRef(null), () => setAllGroups(false)));
  $('lsCopy').addEventListener('click', onCopy);
  try { localStorage.removeItem('conexiones-biblia-textos'); } catch (_) { /* sin memoria */ }   /* la elección de textos completos ya no se guarda */
  $('lsFull').addEventListener('click', () => keepPlace(placeRef(null), () => setFull(!ls.full)));
  $('lsStView').addEventListener('click', () => stViewSet(stAll() ? 'tab' : 'all'));
  $('lsView').addEventListener('click', () => {
    if (!ls.cur) return;
    ls.view = ls.mode = ls.cur.view === 'txt' && !ls.cur.cmp ? 'chips' : 'txt';   /* se queda para las búsquedas siguientes */
    renderLista(); scrollToResults();
  });
  $('lsBack').addEventListener('click', goBack);
  $('lsFwd').addEventListener('click', goForward);
  $('lsChap').addEventListener('click', openWholeChapter);
  $('lsShare').addEventListener('click', sharePassage);
  $('fltReset').addEventListener('click', resetFilters);
  wireFsh();
  wireMenu();
  wireProject();
  wireMz();
  wireQ();
  wireLp();
  wireQm();
  wirePk();
  wireTabs();
  $('listBody').addEventListener('click', onListClick);
  let rt = 0;
  window.addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(remeasure, 150); });
  if (document.fonts && document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', () => requestAnimationFrame(remeasure));
}

