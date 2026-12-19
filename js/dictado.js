'use strict';
/* ---- decirlo en voz alta: el reconocimiento de voz del navegador escucha, y lo dicho se compara con el texto (sin la cita,
   sin acentos ni signos, y con una letra de diferencia permitida en las palabras largas). Se ve la precisión y las palabras que
   fallaron; tocar una en rosa la da por dicha. «Calificar» cuenta el repaso como lo escrito de memoria ---- */
const MZ_SR = window.SpeechRecognition || window.webkitSpeechRecognition;
function mzNear(a, b) {
  if (a === b) return true;
  if (a.length < 5 || b.length < 5 || Math.abs(a.length - b.length) > 1) return false;
  let i = 0; while (i < a.length && i < b.length && a[i] === b[i]) i++;
  return a.length === b.length ? a.slice(i + 1) === b.slice(i + 1) : a.length > b.length ? a.slice(i + 1) === b.slice(i) : b.slice(i + 1) === a.slice(i);
}
const MZ_NW = { cero: 0, uno: 1, un: 1, una: 1, dos: 2, tres: 3, cuatro: 4, cinco: 5, seis: 6, siete: 7, ocho: 8, nueve: 9, diez: 10, once: 11, doce: 12, trece: 13, catorce: 14, quince: 15, dieciseis: 16, diecisiete: 17, dieciocho: 18, diecinueve: 19, veinte: 20, veintiuno: 21, veintiun: 21, veintidos: 22, veintitres: 23, veinticuatro: 24, veinticinco: 25, veintiseis: 26, veintisiete: 27, veintiocho: 28, veintinueve: 29, treinta: 30, cuarenta: 40, cincuenta: 50, sesenta: 60, setenta: 70, ochenta: 80, noventa: 90, cien: 100, ciento: 100, doscientos: 200, trescientos: 300, cuatrocientos: 400, quinientos: 500, seiscientos: 600, setecientos: 700, ochocientos: 800, novecientos: 900 };
const MZ_ORD = { primera: 1, primero: 1, segunda: 2, segundo: 2, tercera: 3, tercero: 3 };
function mzNums(T) {                                    /* «tres», «treinta y siete», «ciento cinco» → 3, 37, 105 (solo para leer la cita dicha) */
  const out = []; let cur = null;
  const flush = () => { if (cur) { out.push(String(cur.v)); cur = null; } };
  for (let k = 0; k < T.length; k++) {
    const w = T[k], n = MZ_NW[w];
    if (/^\d+$/.test(w)) { flush(); out.push(w); continue; }
    if (MZ_ORD[w]) { flush(); out.push(String(MZ_ORD[w])); continue; }
    if (w === 'y' && cur && cur.t && !cur.u && MZ_NW[T[k + 1]] > 0 && MZ_NW[T[k + 1]] < 10) continue;
    if (n === undefined) { flush(); out.push(w); continue; }
    const kind = n >= 100 ? 'h' : (n >= 20 && n % 10 === 0) ? 't' : 'u';
    let can = !cur;
    if (cur) {
      if (kind === 'h') can = !cur.h && !cur.t && !cur.u;
      else if (kind === 't') can = !cur.t && !cur.u;
      else can = !cur.u && n > 0 && (!cur.t || n < 10);
    }
    if (!can) flush();
    if (!cur) cur = { v: 0, h: 0, t: 0, u: 0 };
    cur.v += n; cur[kind] = 1;
  }
  flush();
  return out;
}
function mzLcs(A, B) {                                  /* las palabras de A que están en B, en orden, y hasta dónde llegó B */
  const n = A.length, m = B.length, d = [];
  for (let i = 0; i <= n; i++) d.push(new Array(m + 1).fill(0));
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) d[i][j] = mzNear(A[i], B[j]) ? d[i + 1][j + 1] + 1 : Math.max(d[i + 1][j], d[i][j + 1]);
  const ok = new Set(); let i = 0, j = 0, end = 0;
  while (i < n && j < m) { if (mzNear(A[i], B[j])) { ok.add(i); i++; j++; end = j; } else if (d[i + 1][j] >= d[i][j + 1]) i++; else j++; }
  return { ok, end };
}
function mzScore(spoken) {                              /* las palabras del texto que sí se dijeron, en orden */
  const S = mzFold(spoken).match(/[a-z0-9]+/g) || [], body = [], cite = [];
  mz.ws.forEach((w, i) => (w.e.closest('.mz-ct') ? cite : body).push({ i, t: mzFold(w.e.textContent) }));
  const b = mzLcs(body.map((x) => x.t), S), ok = new Set();
  for (const k of b.ok) ok.add(body[k].i);
  let extra = Math.max(0, b.end - b.ok.size), citeBad = false;
  if (!cite.length) extra += S.length - b.end;
  else {                                                /* la cita, al final: «tres siete», «37» y «3:7» valen lo mismo; los números se comparan cifra por cifra */
    const T0 = S.slice(b.end), T = [];
    T0.forEach((w, k) => { if (/^(capitulos?|versiculos?|puntos?)$/.test(w) || (w === 'dos' && T0[k + 1] === 'puntos')) return; T.push(w); });
    const Q = []; for (const w of mzNums(T)) { if (/^\d+$/.test(w)) Q.push(...w.split('')); else Q.push(w); }
    {                                                   /* ¿la cita, claramente equivocada? Ya dicho todo el texto, las cifras dichas (todas las que lleva la
                                                           cita, o más) no empiezan como las de la cita: «tres diecisiete» para 3:16. Con menos cifras, aún no se sabe */
      const exp = cite.map((x) => (x.t.match(/\d+/g) || []).join('')).join(''), said = Q.filter((x) => /^\d$/.test(x)).join('');
      const bodyDone = !body.length || b.ok.has(body.length - 1);
      citeBad = !!exp && bodyDone && said.length >= exp.length && said.slice(0, exp.length) !== exp;
    }
    const P = [], own = [];
    for (const c of cite) for (const p of (c.t.match(/[a-z0-9]+/g) || [])) { if (/^\d+$/.test(p)) for (const ch of p) { P.push(ch); own.push(c.i); } else { P.push(p); own.push(c.i); } }
    const c = mzLcs(P, Q), need = {}, got = {};
    own.forEach((i, k) => { need[i] = (need[i] || 0) + 1; if (c.ok.has(k)) got[i] = (got[i] || 0) + 1; });
    for (const i in need) if (got[i] === need[i] && !(citeBad && /\d/.test(mz.ws[+i].e.textContent))) ok.add(+i);   /* (cita equivocada: sus números, en rosa) */
    extra += Q.length - c.ok.size;
  }
  return { n: mz.ws.length, ok, extra, citeBad };
}
function mzVozUi() {
  const v = mz.voz, st = v ? v.state : 'idle', mic = $('mzMic');
  $('mzType').classList.toggle('mz-vz', st !== 'idle');
  mic.hidden = st === 'review'; mic.classList.toggle('on', st === 'on');
  $('mzMicI').innerHTML = st === 'on' ? '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="7" y="7" width="10" height="10" rx="1.5"/></svg>' : '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="9" y="3.5" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3"/></svg>';
  { const t = st === 'on' ? (v && v.mode === 'mark' ? 'Terminar' : 'Terminar y calificar') : 'Decirlo en voz alta'; mic.setAttribute('aria-label', t); mic.title = t; }
  const vr = st === 'review' && !!v && v.mode === 'mark';
  $('mzVozB').hidden = st !== 'review' || vr; $('mzVozOk').hidden = !!v && v.mode === 'mark'; $('mzVr').hidden = !vr; $('mzTx').classList.toggle('mz-dic', !!v); mzTipSync();
  if (st === 'idle' && !(v && v.msg)) $('mzVozT').textContent = '';
  if (mzFocusOn()) requestAnimationFrame(() => mzFit());
}
function mzVozClear() {
  for (const w of mz.ws) w.e.classList.remove('v', 'ok', 'mal', 'pista', 'cur');
  if (mz.p === 'memoria' && !mz.done && mz.ws[mz.pos]) mz.ws[mz.pos].e.classList.add('cur');   /* (de memoria, la palabra de ahora) */
}
function mzVozLive(v) {                                 /* mientras se dicta: cada palabra dicha se escribe en el versículo, en verde (correcta) o rosa (no entendida) */
  const text = (v.fin + ' ' + v.live).trim(); if (!text) return;
  const sc = mzScore(text); let last = -1; for (const i of sc.ok) if (i > last) last = i;
  mz.ws.forEach((w, i) => {
    w.e.classList.remove('cur', 'pista');
    if (i <= last) { w.e.classList.add('v'); w.e.classList.toggle('ok', sc.ok.has(i)); w.e.classList.toggle('mal', !sc.ok.has(i)); }
    else w.e.classList.remove('v', 'ok', 'mal');
  });
  mzVozHintPaint(v);                                    /* (las pistas pedidas siguen a la vista) */
  const lw = last >= 0 && mz.ws[last]; if (lw) mzSee(lw.e);
  if (!v.auto && last === mz.ws.length - 1 && sc.ok.has(last)) { v.auto = true; setTimeout(() => mzVozEnd(v), 700); }   /* dijo la última palabra: se pausa solo y pasa a revisar */
  else if (!v.auto && v.fin && mzScore(v.fin).citeBad) { v.auto = true; setTimeout(() => mzVozEnd(v), 300); }   /* la cita con otro número (solo con lo ya confirmado por el navegador): termina, y la cita queda en rosa */
}
function mzVozHint() {                                  /* dictando de memoria: la palabra que sigue, en amarillo; el micrófono sigue escuchando */
  const v = mz.voz; if (!v || v.state !== 'on') return;
  const text = (v.fin + ' ' + v.live).trim(), ok = text ? mzScore(text).ok : new Set();
  v.hints = v.hints || new Set();
  const i = mz.ws.findIndex((w, k) => !ok.has(k) && !v.hints.has(k)); if (i < 0) return;
  v.hints.add(i); mzVozHintPaint(v); mzSee(mz.ws[i].e);
}
function mzVozHintPaint(v) { if (v.hints) for (const i of v.hints) { const e = mz.ws[i].e; e.classList.remove('ok', 'mal'); e.classList.add('v', 'pista'); } }
function mzVozAbort() {                                 /* se calla el micrófono (y se quita lo marcado) */
  const v = mz.voz; if (!v) return;
  mz.voz = null;
  try { v.rec.abort(); } catch (_) { /* nada */ }
  mzVozClear();
  mzVozUi();
}
function mzVozShow() {                                  /* la precisión, con lo marcado */
  const v = mz.voz; if (!v) return;
  const pct = v.n ? Math.round(v.ok.size / v.n * 100) : 0, bad = v.n - v.ok.size;
  mz.ws.forEach((w, i) => { const h = !!v.hints && v.hints.has(i); w.e.classList.remove('cur'); w.e.classList.toggle('pista', h); w.e.classList.add('v'); w.e.classList.toggle('ok', v.ok.has(i)); w.e.classList.toggle('mal', !v.ok.has(i) && !h); });
  if (v.mode === 'mark') {                              /* Ocultar e Iniciales: en la tarjeta, como De memoria */
    const ok = bad <= Math.floor(v.n / 20), i = MZ_STEPS.indexOf(mz.p), nx = $('mzVrNx'), nn = MZ_STEPS[i + 1];
    $('mzVozT').textContent = '';
    $('mzVrT').textContent = mzPraise(!bad ? 100 : Math.min(99, pct));
    $('mzVrS').textContent = pct + ' %' + (bad ? ' · ' + plural(bad, 'palabra', 'palabras') + ' sin acertar' : ' · completo') + (v.extra ? ' · ' + plural(v.extra, 'palabra', 'palabras') + ' de más' : '');
    $('mzVr').classList.toggle('mz-bad', !ok);
    $('mzVrRing').firstChild.innerHTML = ok ? '<path d="M5 12.5l4.5 4.5L19 7.5"/>' : '<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/>';
    nx.querySelector('span').textContent = nn ? MZ_NAME[nn][0] : 'Siguiente';
    { const t = nn ? 'Siguiente nivel: ' + MZ_NAME[nn][1] : 'Siguiente'; nx.setAttribute('aria-label', t); nx.title = t; }
    hintDone('mzt-' + mz.p);
    return;
  }
  $('mzVozT').textContent = 'Precisión: ' + pct + ' %' + (bad ? ' · ' + plural(bad, 'palabra', 'palabras') + ' sin acertar' : ' · ¡completo!') + (v.extra ? ' · ' + plural(v.extra, 'palabra', 'palabras') + ' de más' : '') + '.' + (bad && v.mode !== 'mark' ? ' Si dijiste una en rosa y no la entendió, tócala.' : '');
}
function mzVozReview(err) {
  const v = mz.voz; if (!v) return;
  const text = (v.fin + ' ' + v.live).trim(), fail = (m) => { v.state = 'idle'; v.msg = m; mzVozClear(); mzVozUi(); $('mzVozT').textContent = m; };
  if (err === 'not-allowed' || err === 'service-not-allowed') return fail('No hay permiso para usar el micrófono. Actívalo en la configuración del navegador.');
  if (err === 'network') return fail('No se pudo reconocer la voz: revisa la conexión a internet.');
  if (!text) return fail('No se escuchó nada. Revisa el micrófono e inténtalo otra vez.');
  const sc = mzScore(text); v.state = 'review'; v.n = sc.n; v.ok = sc.ok; v.extra = sc.extra;
  if (v.hints) for (const i of v.hints) v.ok.delete(i);  /* lo que se pidió como pista no cuenta como acertado */
  mzVozUi(); mzVozShow();
}
function mzVozEnd(v) {                                  /* terminar de escuchar y revisar lo dicho (si el navegador no termina solo, se termina igual) */
  if (mz.voz !== v || v.state !== 'on') return;
  v.stop = true;
  try { v.rec.stop(); } catch (_) { mzVozReview(); return; }
  setTimeout(() => { if (mz.voz === v && v.state === 'on') { try { v.rec.abort(); } catch (_) { /* nada */ } mzVozReview(); } }, 1500);
}
function mzVozStart() {
  if (!MZ_SR || !['ocultar', 'letras', 'memoria', 'voz'].includes(mz.p) || mz.done) return;
  if (mz.p === 'memoria' && mz.pos > 0) mzRound();       /* dictarlo de memoria empieza desde cero (lo escrito se quita) */
  mzHush();                                             /* (calla la voz de la bocina y cualquier escucha anterior) */
  const v = mz.voz = { state: 'on', mode: mz.p === 'voz' || mz.p === 'memoria' ? 'grade' : 'mark', fin: '', live: '', base: '', tries: 0, stop: false, rec: null, msg: '' }, r = new MZ_SR();
  v.rec = r; r.lang = /^es/i.test(navigator.language || '') ? navigator.language : 'es-MX'; r.continuous = true; r.interimResults = true;
  r.onresult = (e) => {                                 /* (Android repite lo ya dicho en cada resultado final: se queda el más largo) */
    const F = []; let l = '';
    for (let i = 0; i < e.results.length; i++) {
      const t = String(e.results[i][0].transcript || '').trim(); if (!t) continue;
      if (!e.results[i].isFinal) { l += ' ' + t; continue; }
      if (F.length && t.startsWith(F[F.length - 1])) F[F.length - 1] = t; else F.push(t);
    }
    v.fin = (v.base + ' ' + F.join(' ')).trim(); v.live = l.trim();
    if (mz.voz === v) mzVozLive(v);
  };
  r.onerror = (e) => { v.err = e.error; };
  r.onstart = r.onaudiostart = () => { v.live0 = true; };
  setTimeout(() => {                                    /* el micrófono no arrancó (permiso bloqueado o la página dentro de otra): se avisa */
    if (mz.voz !== v || v.state !== 'on' || v.live0) return;
    try { r.abort(); } catch (_) { /* nada */ }
    v.state = 'idle'; v.msg = 'El micrófono no respondió. Revisa su permiso o abre la app en su propia página.'; mzVozClear(); mzVozUi(); $('mzVozT').textContent = v.msg;
  }, 6000);
  r.onend = () => {                                     /* el navegador corta tras un silencio: se sigue escuchando hasta «Terminar» */
    if (mz.voz !== v || v.state !== 'on') return;
    const said = (v.fin + ' ' + v.live).trim();
    if (!v.stop && (!v.err || v.err === 'no-speech') && v.tries < 8 && (said || v.tries < 2)) {
      v.tries++; v.base = said; v.fin = said; v.live = ''; v.err = '';
      try { r.start(); return; } catch (_) { /* no se pudo: se califica lo dicho */ }
    }
    mzVozReview(v.err === 'no-speech' ? '' : v.err);
  };
  $('mzIn').blur();
  try { r.start(); } catch (_) { mz.voz = null; mzVozUi(); $('mzVozT').textContent = 'No se pudo usar el micrófono.'; return; }
  mzVozUi(); $('mzVozT').textContent = '';
  if (mzFocusOn()) mzWake();
}
function mzVozGrade() {
  const v = mz.voz; if (!v || v.state !== 'review' || mz.done) return;
  const n = v.n, bad = n - v.ok.size, pct = n ? Math.round(v.ok.size / n * 100) : 0;
  const nh = v.hints ? v.hints.size : 0;
  mz.pos = mz.ws.length; mz.err = bad - nh; mz.hint = nh;
  mz.voz = null; mzVozUi();
  mzFinish({ n, bad, pct });
}
function mzHush() { mz.gen++; mzVozAbort(); if (mz.talk) { mz.talk = false; try { speechSynthesis.cancel(); } catch (_) { /* nada */ } } mzListenUi(); }
function mzSpeak() {
  if (!TTS_OK || !mz.it) return;
  if (mz.talk) { mzHush(); return; }
  if (TTS.state !== 'off') ttsStop();
  if (!TTS.voice) ttsPickVoice();
  mzSay([...ttsChunks(mz.plain), ttsRef(mz.it.v, mz.it.x) + '.'], 0);   /* el texto y, al final, la cita */
}
function mzSay(parts, from) {                           /* decir parts desde from, con la velocidad de ahora */
  const g = ++mz.gen;
  let i = from;
  mz.parts = parts;
  const say = () => {
    if (g !== mz.gen) return;
    if (i >= parts.length) { mz.talk = false; mzListenUi(); return; }
    mz.at = i;
    const u = new SpeechSynthesisUtterance(parts[i++]);
    if (TTS.voice) { u.voice = TTS.voice; u.lang = TTS.voice.lang; } else u.lang = 'es-MX';
    u.rate = Math.round(TTS.rate * TTS_BASE * 100) / 100;
    u.onend = say;
    u.onerror = () => { if (g === mz.gen) { mz.talk = false; mzListenUi(); } };
    try { speechSynthesis.speak(u); } catch (_) { mz.talk = false; mzListenUi(); }
  };
  mz.talk = true; mzListenUi();
  try { speechSynthesis.cancel(); } catch (_) { /* nada */ }
  setTimeout(say, 60);                                  /* tras cortar otra frase, Chrome necesita un momento */
}
/* abrir un versículo para practicar. o.queue: los que siguen en el repaso; o.msg: un aviso arriba */
function mzOpen(it, o = {}) {                            /* o.keep: lo tocado (− o +), que se queda en su lugar */
  hintDone('mz');
  const kp = o.keep || null;
  mzHush(); mzRateMenu(false);
  mz.it = it; mz.queue = o.queue || []; mz.lv = 1; mz.ws = []; mz.last = null; mz.done = false; mz.pend = null;
  if (acct) linkShort('m', mzHash(it).slice(11), 0);   /* su enlace corto, listo para compartir */
  const d = $('mzDlg'), fresh = !d.open;
  $('mzTitle').textContent = mzLabel(it);
  $('mzTx').className = 'mz-tx'; $('mzTx').textContent = 'Cargando…';
  $('mzFoot').hidden = true;
  $('mzTip').textContent = '';
  mzMeta(o.msg);
  mzEdClose(); $('mzOpts').hidden = true; mz.cite = mzCiteGet(); $('mzDelQ').hidden = true; $('mzDel').parentNode.hidden = false; if (TS.b === $('mzDel')) trashReset();
  stDlgShow(d); if (!kp) { d.scrollTop = 0; $('mzBox').scrollTop = 0; }
  if (fresh) { mz.manual = false; mzFocus(true); fsWant('mz', true); if (o.msg) mzToast(o.msg); }   /* al empezar a memorizar: sin distracciones (el aviso, arriba) */
  if (!o.msg && it.nt && mzFocusOn()) mzToast(it.nt);   /* su nota («Jóvenes»), unos segundos arriba */
  const go = () => {
    if (!d.open || mz.it !== it) return;
    mzBuild(); mzOptsSync(); mzStep(o.step || 'leer'); mzFit(); mzKeepTo(kp);   /* al abrir un pasaje, siempre el primer paso */
    if (document.fonts && document.fonts.status !== 'loaded') document.fonts.ready.then(() => { if (mz.it === it) { mzFit(); mzCtlFit(); } });
  };
  const need = [];
  if (!mzHas(it)) need.push(loadBooks(it.k, booksOf(it.v, it.v + it.x), true));   /* solo sus libros: lo demás, después */
  if (!WJ[it.k]) need.push(wjLoad().catch(() => null));
  if (need.length) waitFirst(Promise.all(need)).then(go, () => { if (d.open && mz.it === it) $('mzTx').textContent = 'No se pudo cargar el texto. Revisa la conexión.'; });
  else go();
}
/* ---- compartir: el texto (el suyo, si lo cambió por el de otra versión) y un enlace #memorizar=… que, al abrirlo, lo
   agrega a «Memorizar» del otro teléfono y lo abre para practicarlo ---- */
const mzHash = (it) => '#memorizar=' + stB64(JSON.stringify({ v: 1, p: [it.v, it.x, it.k], ...(it.c ? { c: it.c, cv: it.cv || '' } : {}) }));
function mzFullText(it) {                               /* todo lo que se memoriza (sin la cita) */
  if (it.c) return it.c;
  if (!mzHas(it)) return '';
  if (!rd.poem) rdInit();
  return mzRows(it.k, it.v, it.x).map((r) => { const [t, off] = mzRowText(it.k, r); return t.slice(off); }).join(' ').replace(/\s+/g, ' ').trim();
}
function mzNote(msg) {                                  /* el aviso, en la ventana que está abierta */
  if ($('mzDlg').open) mzMeta(msg);
  else if ($('mzList').open) { const m = $('mzMsg'); m.classList.remove('err'); m.textContent = msg; }
  else toast(msg);
}
async function mzShare(it) {
  if (!it) return;
  const ref = mzLabel(it), tx = mzFullText(it), out = [ref], h = mzHash(it);
  const id = await linkShort('m', h.slice(11), 1500);  /* con la sesión iniciada, el enlace corto (casi siempre ya hecho al abrirlo) */
  if (tx) out.push(tx);
  out.push('', 'Apréndelo de memoria en Conexiones de la Biblia:', SITE + (id ? '#m=' + id : h));
  const text = out.join('\n'), data = { title: ref + ' · Conexiones de la Biblia', text };
  let can = false;
  try { can = !!navigator.share && (!navigator.canShare || navigator.canShare(data)); } catch (_) { can = false; }
  if (can) {
    try { await navigator.share(data); return; }        /* en el mismo toque, sin esperar antes */
    catch (e) { if (e && e.name === 'AbortError') return; }
  }
  const ok = await copyText(text);
  mzNote(ok ? 'Se copió el mensaje con el enlace: pégalo donde quieras compartirlo.' : 'No se pudo compartir.');
}
function mzUnhash() { if (/^#(memorizar|m)=/.test(location.hash)) setHash(curHash() || location.pathname + location.search, false); }
function mzFromHash(raw) {                              /* raw: lo que va después de «#memorizar=» (de un enlace corto) */
  let o = null;
  try { o = JSON.parse(stUnB64(decodeURIComponent(raw != null ? raw : location.hash.slice(11)))); } catch (_) { o = null; }
  if (o && typeof o.G === 'string' && Array.isArray(o.it)) { mzUnhash(); mzGAsk(o); return; }   /* un grupo */
  const p = o && Array.isArray(o.p) ? o.p : null, n = p ? mzClean({ v: p[0], x: p[1], k: p[2], c: o.c, cv: o.cv }) : null;
  mzUnhash();
  if (!n) { toast('No se pudo abrir el pasaje: el enlace está incompleto.'); return; }
  let it = mzFind(n.v, n.x, n.k), msg = 'Ya estaba en «Memorizar».';
  if (!it) {
    const L = mzLoad();
    if (L.length >= MZ_MAXN) { toast('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.'); return; }
    it = { v: n.v, x: n.x, k: n.k, t: Date.now(), b: 0, d: mzToday(), r: -1, f: -1, n: 0, ...(n.c ? { c: n.c, cv: n.cv } : {}) };
    L.push(it); mzStore(); tabSync();
    msg = 'Te compartieron este pasaje y se agregó a «Memorizar».';
  }
  mzOpen(it, { msg });
}
/* desde la hoja o el menú ⋮: lo agrega (si no está) y lo abre */
function mzFrom(v, x) {
  const k = mainVer(), [it, isNew] = mzAdd(v, x, k);
  if (!it) { toast('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.'); return; }
  mzOpen(it, { msg: isNew ? 'Se agregó a «Memorizar».' : '' });
}
/* ---- la lista ---- */
