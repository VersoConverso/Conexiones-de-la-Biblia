"""v97 (e): los estados, como línea de tiempo vertical con íconos (Nuevo, Aprendiendo, En repaso, Memorizado) y un
interruptor «En pausa» aparte; la versión, en una lista que se arma con las versiones que haya; y «Decirlo en voz alta»
en De memoria: el reconocimiento de voz del navegador, comparado con el texto, con su precisión."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)
def cut(a, b, new):                                      # reemplaza desde a hasta b (sin incluir b)
    global s
    assert s.count(a) == 1 and s.count(b) == 1, (s.count(a), s.count(b), a[:60], b[:60])
    i, j = s.index(a), s.index(b); assert i < j
    s = s[:i] + new + s[j:]

IC = {
 'nuevo': '<path d="M12 3.5l1.9 5.1 5.1 1.9-5.1 1.9L12 17.5l-1.9-5.1L5 10.5l5.1-1.9z"/>',
 'apr': '<path d="M8 5.5v13l10-6.5z"/>',
 'rep': '<path d="M17.5 8a6.5 6.5 0 0 0-11 2"/><path d="M6.5 5.5V10H11"/><path d="M6.5 16a6.5 6.5 0 0 0 11-2"/><path d="M17.5 18.5V14H13"/>',
 'mem': '<path d="M5.5 12.5l4.2 4.2 8.8-9.4"/>',
 'pausa': '<path d="M9 6v12M15 6v12"/>',
 'mic': '<rect x="9" y="3.5" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3"/>',
 'stop': '<rect x="7" y="7" width="10" height="10" rx="1.5"/>',
}
def svg(k, cls=''): return '<svg' + (' class="' + cls + '"' if cls else '') + ' viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + IC[k] + '</svg>'

# ---------- 1. el estado: línea de tiempo + pausa ----------
STEPS = [('nuevo', 'Nuevo', 'Todavía sin practicar'), ('apr', 'Aprendiendo', 'Se repasa cada día o dos'),
         ('rep', 'En repaso', 'Se repasa cada 4 a 15 días'), ('mem', 'Memorizado', 'Se repasa cada 30 a 120 días')]
tl = '        <ol class="mz-tl" id="mzSts" role="radiogroup" aria-label="Etapa del pasaje">\n' + ''.join(
  '          <li><button type="button" role="radio" aria-checked="false" data-s="%s"><span class="mz-dot">%s</span><span class="mz-tl-t"><b>%s</b><small>%s</small></span></button></li>\n' % (k, svg(k), n, d) for k, n, d in STEPS) + '        </ol>\n' \
  '        <label class="cfg-sw mz-pause"><span><b>' + svg('pausa', 'mz-pi') + 'En pausa</b><small>No sale en «Repasar los de hoy» y no pierdes lo que llevas</small></span><input type="checkbox" role="switch" id="mzPause"></label>\n'
cut('        <div class="mz-sts" id="mzSts" role="group" aria-label="Estado del pasaje">', '        <p class="mz-sth" id="mzStH" aria-live="polite"></p>', tl)
rep('<h3 class="std-h">Estado</h3>', '<h3 class="std-h">Etapa</h3>')

cut('.mz-sts { display: flex;', '.mz-sth {',
 '.mz-tl { list-style: none; margin: 4px 0 0; padding: 0; }\n'
 '.mz-tl li { position: relative; }\n'
 '.mz-tl li:not(:last-child)::after { content: ""; position: absolute; left: 20px; top: 46px; bottom: -4px; width: 2px; border-radius: 1px; background: var(--grid); }\n'
 '.mz-tl li.done::after { background: var(--ink); }\n'
 '.mz-tl button { display: flex; align-items: center; gap: 12px; width: 100%; min-height: 56px; padding: 6px 4px; border: 0; border-radius: 10px; background: none; color: var(--ink); text-align: left; font: inherit; cursor: pointer; }\n'
 '.mz-tl button:hover { background: var(--grid); }\n'
 '.mz-tl button:focus-visible { outline: 2px solid var(--focus); outline-offset: 1px; }\n'
 '.mz-dot { flex: none; display: grid; place-items: center; width: 34px; height: 34px; margin-left: 3px; border: 2px solid var(--axis); border-radius: 50%; background: var(--surface); color: var(--ink-2); }\n'
 '.mz-dot svg { width: 17px; height: 17px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }\n'
 '.mz-tl li.done .mz-dot { border-color: var(--ink); color: var(--ink); }\n'
 '.mz-tl li.cur .mz-dot { border-color: var(--ink); background: var(--ink); color: var(--surface); }\n'
 '.mz-tl-t b { display: block; font-size: 15px; font-weight: 600; }\n'
 '.mz-tl-t small { display: block; margin-top: 1px; color: var(--ink-2); font-size: 12.5px; }\n'
 '.mz-tl li:not(.cur):not(.done) .mz-tl-t b { color: var(--ink-2); }\n'
 '.mz-tl.paused li.cur .mz-dot { border-style: dashed; background: var(--grid); color: var(--ink); }\n'
 '.mz-tl.paused li.cur .mz-tl-t b::after { content: " · en pausa"; font-weight: 500; color: var(--ink-2); }\n'
 '.mz-pause b { display: flex; align-items: center; gap: 8px; }\n'
 '.mz-pi { flex: none; width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; }\n')

# la etapa sale del avance; la pausa es aparte (pa) y no la cambia
rep("const mzStage = (it) => (it.pa ? 'pausa' : it.b >= MZ_SABE ? 'mem' : it.b >= MZ_REP ? 'rep' : it.b || it.n || it.f >= 0 ? 'apr' : 'nuevo');",
    "const mzStep0 = (it) => (it.b >= MZ_SABE ? 'mem' : it.b >= MZ_REP ? 'rep' : it.b || it.n || it.f >= 0 ? 'apr' : 'nuevo');   /* la etapa, sin la pausa */\n"
    "const mzStage = (it) => (it.pa ? 'pausa' : mzStep0(it));")
cut('const MZ_STH = {', 'function mzVerSync() {',
 """const MZ_STH = {
  nuevo: 'Todavía no lo has practicado.',
  apr: 'Lo practicas seguido (cada día o dos) hasta que te salga bien.',
  rep: 'Ya te sale: se repasa cada 4 a 15 días.',
  mem: 'Lo sabes de memoria: se repasa muy de vez en cuando (cada 30 a 120 días).'
};
const MZ_TLS = ['nuevo', 'apr', 'rep', 'mem'];
function mzStageSet(it, s) {                            /* elegir la etapa a mano: el avance se acomoda a ella (la pausa no cambia) */
  const t = mzToday(), was = mzStep0(it);
  if (s === was) return false;
  const b0 = it.b;
  if (s === 'nuevo') { it.b = 0; it.n = 0; it.r = -1; it.f = -1; it.d = t; return true; }   /* empezar de cero */
  const [lo, hi] = s === 'apr' ? [1, MZ_REP - 1] : s === 'rep' ? [MZ_REP, MZ_SABE - 1] : [MZ_SABE, MZ_IV.length - 1];
  it.b = Math.min(hi, Math.max(lo, it.b));
  if (it.b < b0) it.d = t;                              /* bajó: se repasa hoy */
  else if (s !== 'apr') it.d = t + MZ_IV[it.b];         /* subió: el repaso, más espaciado */
  return true;
}
function mzStSync(note) {
  const it = mz.it, w = $('mzStW'); if (!it || !w) return;
  w.hidden = !mzLoad().includes(it); if (w.hidden) return;
  const s = mzStep0(it), h = $('mzStH'), ci = MZ_TLS.indexOf(s);
  $('mzSts').classList.toggle('paused', !!it.pa);
  $('mzSts').querySelectorAll('li').forEach((li, i) => {
    const b = li.querySelector('button');
    li.classList.toggle('done', i < ci); li.classList.toggle('cur', i === ci);
    b.setAttribute('aria-checked', String(i === ci)); b.tabIndex = i === ci ? 0 : -1;
  });
  $('mzPause').checked = !!it.pa;
  h.textContent = (note ? note + ' ' : '') + (it.pa ? 'En pausa: no sale en «Repasar los de hoy». ' : '') + MZ_STH[s] + (it.pa ? '' : ' ' + (mzDue(it) ? 'Le toca hoy.' : 'Próximo repaso: ' + mzWhen(it.d) + '.'));
}
""")

rep("""  $('mzSts').addEventListener('click', (e) => {
    const b = e.target.closest('button[data-s]'), it = mz.it; if (!b || !it || !mzLoad().includes(it)) return;
    const old = { b: it.b, n: it.n, r: it.r, f: it.f, d: it.d, pa: it.pa };
    if (!mzStageSet(it, b.dataset.s)) return;""", """  $('mzPause').addEventListener('change', () => {
    const it = mz.it; if (!it || !mzLoad().includes(it)) return;
    if ($('mzPause').checked) it.pa = 1; else delete it.pa;
    mzStore(); mzMeta(); mzStSync(); if ($('mzList').open) mzListRender();
  });
  $('mzSts').addEventListener('keydown', (e) => {         /* flechas: otra etapa de la línea */
    const k = e.key, d = k === 'ArrowDown' || k === 'ArrowRight' ? 1 : k === 'ArrowUp' || k === 'ArrowLeft' ? -1 : 0; if (!d) return;
    const bs = [...$('mzSts').querySelectorAll('button')], i = bs.indexOf(document.activeElement); if (i < 0) return;
    e.preventDefault(); const n = bs[Math.max(0, Math.min(bs.length - 1, i + d))]; n.focus();
  });
  $('mzSts').addEventListener('click', (e) => {
    const b = e.target.closest('button[data-s]'), it = mz.it; if (!b || !it || !mzLoad().includes(it)) return;
    const old = { b: it.b, n: it.n, r: it.r, f: it.f, d: it.d, pa: it.pa };
    if (!mzStageSet(it, b.dataset.s)) return;""")
rep("const s0 = $('mzSts').querySelector('[aria-pressed=\"true\"]'); if (s0) s0.focus();", "const s0 = $('mzSts').querySelector('[aria-checked=\"true\"]'); if (s0) s0.focus();")

# ---------- 2. la versión: una lista con todas las que haya ----------
cut('      <div class="seg mz-vseg" id="mzVerSeg"', '      <div id="mzStW" hidden>',
    '      <select class="mz-vsel" id="mzVerSel" aria-label="Versión que se memoriza"></select>\n')
cut(".mz-opts .mz-vseg { display: grid;", ".mz-tl {",
    '.mz-opts .mz-vsel { display: block; width: 100%; height: 44px; margin-top: 4px; padding: 0 11px; border: 1px solid var(--axis); border-radius: 8px; background: var(--surface); color: var(--ink); font: 400 16px/1.4 var(--font-body); }\n'
    '.mz-opts .mz-vsel:focus { outline: 2px solid var(--focus); outline-offset: 1px; }\n')
cut('function mzVerSync() {', 'function mzVerSet(k, from) {',
 "function mzVerSync() {\n  const it = mz.it, sel = $('mzVerSel'); if (!it) return;\n"
 "  if (!sel.options.length) for (const k of Object.keys(VERS)) { const o = el('option', '', VERS[k].name + ' (' + VERS[k].short + ')'); o.value = k; sel.append(o); }   /* las que haya */\n"
 "  sel.value = it.k;\n}\n")
rep("  $('mzVerSeg').addEventListener('click', (e) => { const b = e.target.closest('button[data-k]'); if (b) mzVerSet(b.dataset.k, b); });",
    "  $('mzVerSel').addEventListener('change', () => mzVerSet($('mzVerSel').value, $('mzVerSel')));")
rep("k = o.k === 'bes' || o.k === 'rv' ? o.k : null;", "k = Object.prototype.hasOwnProperty.call(VERS, o.k) ? o.k : null;   /* cualquiera de las versiones que haya */")

# ---------- 3. decirlo en voz alta ----------
rep("""          <div class="mz-row"><button class="btn" type="button" id="mzHint">Pista</button><span class="mz-prog" id="mzProg" aria-live="polite"></span></div>
""", """          <div class="mz-row"><button class="btn" type="button" id="mzHint">Pista</button><span class="mz-prog" id="mzProg" aria-live="polite"></span></div>
          <div class="mz-voz" id="mzVoz" hidden>
            <button class="btn mz-mic" type="button" id="mzMic"><span id="mzMicI">""" + svg('mic') + """</span><span id="mzMicT">Decirlo en voz alta</span></button>
            <p class="mz-voz-t" id="mzVozT" aria-live="polite"></p>
            <div class="mz-row" id="mzVozB" hidden><button class="btn" type="button" id="mzVozAg">Otra vez</button><button class="btn pri" type="button" id="mzVozOk">Calificar</button></div>
            <p class="mz-voz-n" id="mzVozN">Usa el reconocimiento de voz del navegador, que puede mandar el audio a un servicio en internet.</p>
          </div>
""")
rep('.mz-prog { flex: 1 1 auto;',
    '.mz-voz { margin-top: 12px; padding-top: 10px; border-top: 1px solid var(--grid); }\n'
    '.mz-voz[hidden], #mzVozB[hidden], .mz-mic[hidden] { display: none; }\n'
    '.mz-mic { display: flex; align-items: center; justify-content: center; gap: 8px; width: 100%; height: 44px; border-radius: 10px; font-weight: 600; }\n'
    '.mz-mic svg { width: 19px; height: 19px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }\n'
    '.mz-mic.on { border-color: var(--danger); background: var(--danger-bg); color: var(--danger); }\n'
    '.mz-mic.on svg { fill: currentColor; animation: mzpulse 1.1s ease-in-out infinite; }\n'
    '@keyframes mzpulse { 50% { opacity: 0.35; } }\n'
    '@media (prefers-reduced-motion: reduce) { .mz-mic.on svg { animation: none; } }\n'
    '.mz-voz-t { margin: 8px 2px 0; font-size: 14px; line-height: 1.4; }\n'
    '.mz-voz-t:empty { display: none; }\n'
    '.mz-voz-n { margin: 8px 2px 0; color: var(--ink-2); font-size: 12.5px; line-height: 1.4; }\n'
    '#mzType.mz-vz > .mz-in, #mzType.mz-vz > .mz-row, #mzType.mz-vz .mz-voz-n { display: none; }\n'
    '#mzType.mz-vz .mz-voz { margin-top: 0; padding-top: 0; border-top: 0; }\n'
    '.mz-tx.p-memoria .mz-w.ok { background: none; }\n'
    '.mz-prog { flex: 1 1 auto;')

JS = r"""/* ---- decirlo en voz alta: el reconocimiento de voz del navegador escucha, y lo dicho se compara con el texto (sin la cita,
   sin acentos ni signos, y con una letra de diferencia permitida en las palabras largas). Se ve la precisión y las palabras que
   fallaron; tocar una en rosa la da por dicha. «Calificar» cuenta el repaso como lo escrito de memoria ---- */
const MZ_SR = window.SpeechRecognition || window.webkitSpeechRecognition;
function mzNear(a, b) {
  if (a === b) return true;
  if (a.length < 5 || b.length < 5 || Math.abs(a.length - b.length) > 1) return false;
  let i = 0; while (i < a.length && i < b.length && a[i] === b[i]) i++;
  return a.length === b.length ? a.slice(i + 1) === b.slice(i + 1) : a.length > b.length ? a.slice(i + 1) === b.slice(i) : b.slice(i + 1) === a.slice(i);
}
function mzScore(spoken) {                              /* las palabras del texto que sí se dijeron, en orden */
  const E = [], S = mzFold(spoken).match(/[a-z0-9]+/g) || [];
  mz.ws.forEach((w, i) => { if (!w.e.closest('.mz-ct')) E.push({ i, t: mzFold(w.e.textContent) }); });
  const n = E.length, m = S.length, d = [];
  for (let i = 0; i <= n; i++) d.push(new Array(m + 1).fill(0));
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) d[i][j] = mzNear(E[i].t, S[j]) ? d[i + 1][j + 1] + 1 : Math.max(d[i + 1][j], d[i][j + 1]);
  const ok = new Set(); let i = 0, j = 0;
  while (i < n && j < m) { if (mzNear(E[i].t, S[j])) { ok.add(E[i].i); i++; j++; } else if (d[i + 1][j] >= d[i][j + 1]) i++; else j++; }
  return { n, ok, extra: Math.max(0, m - ok.size) };
}
function mzVozUi() {
  const v = mz.voz, st = v ? v.state : 'idle', mic = $('mzMic');
  $('mzType').classList.toggle('mz-vz', st !== 'idle');
  mic.hidden = st === 'review'; mic.classList.toggle('on', st === 'on');
  $('mzMicI').innerHTML = st === 'on' ? '""" + svg('stop') + r"""' : '""" + svg('mic') + r"""';
  $('mzMicT').textContent = st === 'on' ? 'Terminar y calificar' : 'Decirlo en voz alta';
  $('mzVozB').hidden = st !== 'review';
  if (st === 'idle' && !(v && v.msg)) $('mzVozT').textContent = '';
  if (mzFocusOn()) requestAnimationFrame(() => mzFit());
}
function mzVozAbort() {                                 /* se calla el micrófono (y se quita lo marcado) */
  const v = mz.voz; if (!v) return;
  mz.voz = null;
  try { v.rec.abort(); } catch (_) { /* nada */ }
  if (v.state === 'review') for (const w of mz.ws) w.e.classList.remove('v', 'ok', 'mal', 'pista', 'cur');
  mzVozUi();
}
function mzVozShow() {                                  /* la precisión, con lo marcado */
  const v = mz.voz; if (!v) return;
  const pct = v.n ? Math.round(v.ok.size / v.n * 100) : 0, bad = v.n - v.ok.size;
  mz.ws.forEach((w, i) => { if (w.e.closest('.mz-ct')) { w.e.classList.add('v'); return; } w.e.classList.remove('cur', 'pista'); w.e.classList.add('v'); w.e.classList.toggle('ok', v.ok.has(i)); w.e.classList.toggle('mal', !v.ok.has(i)); });
  $('mzVozT').textContent = 'Precisión: ' + pct + ' %' + (bad ? ' · ' + plural(bad, 'palabra', 'palabras') + ' sin acertar' : ' · ¡completo!') + (v.extra ? ' · ' + plural(v.extra, 'palabra', 'palabras') + ' de más' : '') + '.' + (bad ? ' Si dijiste una en rosa y no la entendió, tócala.' : '');
}
function mzVozReview(err) {
  const v = mz.voz; if (!v) return;
  const text = (v.fin + ' ' + v.live).trim(), fail = (m) => { v.state = 'idle'; v.msg = m; mzVozUi(); $('mzVozT').textContent = m; };
  if (err === 'not-allowed' || err === 'service-not-allowed') return fail('No hay permiso para usar el micrófono. Actívalo en la configuración del navegador.');
  if (err === 'network') return fail('No se pudo reconocer la voz: revisa la conexión a internet.');
  if (!text) return fail('No se escuchó nada. Revisa el micrófono e inténtalo otra vez.');
  const sc = mzScore(text); v.state = 'review'; v.n = sc.n; v.ok = sc.ok; v.extra = sc.extra;
  mzVozUi(); mzVozShow();
}
function mzVozStart() {
  if (!MZ_SR || mz.p !== 'memoria' || mz.done) return;
  mzHush();                                             /* (calla la voz de la bocina y cualquier escucha anterior) */
  const v = mz.voz = { state: 'on', fin: '', live: '', rec: null, msg: '' }, r = new MZ_SR();
  v.rec = r; r.lang = /^es/i.test(navigator.language || '') ? navigator.language : 'es-MX'; r.continuous = true; r.interimResults = true;
  r.onresult = (e) => {
    let f = '', l = '';
    for (let i = 0; i < e.results.length; i++) { const t = e.results[i][0].transcript; if (e.results[i].isFinal) f += ' ' + t; else l += ' ' + t; }
    v.fin = f; v.live = l; if (mz.voz === v) $('mzVozT').textContent = (f + l).trim() || 'Te escucho…';
  };
  r.onerror = (e) => { v.err = e.error; };
  r.onend = () => { if (mz.voz === v && v.state === 'on') mzVozReview(v.err); };
  $('mzIn').blur();
  try { r.start(); } catch (_) { mz.voz = null; mzVozUi(); $('mzVozT').textContent = 'No se pudo usar el micrófono.'; return; }
  mzVozUi(); $('mzVozT').textContent = 'Te escucho… di el pasaje completo y toca «Terminar y calificar».';
  if (mzFocusOn()) mzWake();
}
function mzVozGrade() {
  const v = mz.voz; if (!v || v.state !== 'review' || mz.done) return;
  const n = v.n, bad = n - v.ok.size, pct = n ? Math.round(v.ok.size / n * 100) : 0;
  mz.pos = mz.ws.length; mz.err = bad; mz.hint = 0;
  mz.voz = null; mzVozUi();
  mzFinish({ n, bad, pct });
}
"""
rep("function mzHush() { mz.gen++;", JS + "function mzHush() { mz.gen++; mzVozAbort();")
rep("function mzRound() {                                    /* De memoria: otra vez desde la primera palabra */\n",
    "function mzRound() {                                    /* De memoria: otra vez desde la primera palabra */\n  mzVozAbort();\n")
rep("  if (mz.p !== 'memoria' || mz.done) return;\n  const c = mzFold(ch);", "  if (mz.p !== 'memoria' || mz.done || mz.voz) return;\n  const c = mzFold(ch);")
rep("const it = mzFind(mz.it.v, mz.it.x, mz.it.k) || mz.it, n = mz.ws.length, bad = mz.err + mz.hint, ok = bad <= Math.floor(n / 20), mine = mzLoad().includes(it);",
    "const it = mzFind(mz.it.v, mz.it.x, mz.it.k) || mz.it, n = vz ? vz.n : mz.ws.length, bad = vz ? vz.bad : mz.err + mz.hint, ok = bad <= Math.floor(n / 20), mine = mzLoad().includes(it);")
rep("function mzFinish() {", "function mzFinish(vz) {                                /* vz: lo dicho en voz alta { n, bad, pct } */")
rep("""  const of = ' en ' + plural(n, 'palabra', 'palabras') + '.';
  $('mzRt').textContent = !bad ?""", """  const of = ' en ' + plural(n, 'palabra', 'palabras') + '.';
  if (vz) $('mzRt').textContent = 'Precisión: ' + vz.pct + ' %. ' + (!bad ? '¡Perfecto! Lo dijiste completo.' : (ok ? '¡Muy bien! ' : 'Sigue practicando: ') + plural(bad, 'palabra', 'palabras') + ' sin acertar' + of);
  else $('mzRt').textContent = !bad ?""")
rep("    if (mz.p === 'memoria') { if (!mz.done) inp.focus(); return; }   /* tocar el texto: el teclado */",
    """    if (mz.p === 'memoria' && mz.voz) {                  /* en lo dicho en voz alta, una palabra en rosa se da por dicha (y al revés) */
      const w = e.target.closest && e.target.closest('.mz-w'), v = mz.voz; if (!w || v.state !== 'review' || w.closest('.mz-ct')) return;
      const i = mz.ws.findIndex((x) => x.e === w); if (v.ok.has(i)) v.ok.delete(i); else v.ok.add(i);
      mzVozShow(); return;
    }
    if (mz.p === 'memoria') { if (!mz.done) inp.focus(); return; }   /* tocar el texto: el teclado */""")
rep("  $('mzAgain').addEventListener('click', () => { if (mz.ws.length) mzStep('memoria'); });",
    """  $('mzAgain').addEventListener('click', () => { if (mz.ws.length) mzStep('memoria'); });
  $('mzVoz').hidden = !MZ_SR;                           /* sin reconocimiento de voz (Firefox), no se ofrece */
  $('mzMic').addEventListener('click', () => { if (mz.voz && mz.voz.state === 'on') { try { mz.voz.rec.stop(); } catch (_) { mzVozReview(); } } else mzVozStart(); });
  $('mzVozAg').addEventListener('click', () => { if (mz.ws.length) mzStep('memoria'); });
  $('mzVozOk').addEventListener('click', mzVozGrade);""")

# consejos de la versión
cut("    ['Estado de cada pasaje:'", "  ]\n};\nconst SEEN_KEY",
 """    ['Etapa de cada pasaje:', ' en la configuración de un pasaje de Memorizar, una línea de tiempo (Nuevo, Aprendiendo, En repaso, Memorizado) con su ícono; toca una etapa para cambiarla, y «En pausa» lo saca de los repasos de hoy sin perder nada.'],
    ['Versión del pasaje:', ' ahora es una lista, lista para más versiones; el pasaje conserva lo que llevas.'],
    ['Decirlo en voz alta:', ' en «De memoria», el micrófono escucha el pasaje y te dice la precisión y las palabras que fallaron.']
""")
open(out, 'w', encoding='utf-8').write(s)
print('ok')
