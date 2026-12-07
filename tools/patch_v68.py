r"""v68 (sin publicar todavía): la versión de la aplicación es un número que sube con cada versión publicada
(la publicada antes es la 67), en lugar de la fecha («2026-12-02.1»). Se ve en las novedades y en «Reportar un error»."""
import os
W = '..'
s = open(f'{W}/index.v67_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

rep('''  id: '2026-12-02.1', fecha: '2 de diciembre de 2026',''', '''  version: 68, fecha: '2 de diciembre de 2026',         /* sube de uno en uno con cada versión publicada */''')
rep('''function showNews() {
  let seen = null;
  try { seen = localStorage.getItem(SEEN_KEY); if (!seen || seen < NOVEDADES.id) localStorage.setItem(SEEN_KEY, NOVEDADES.id); } catch (_) { /* sin memoria: se muestra cada vez */ }
  if (seen && seen >= NOVEDADES.id) return;           /* ya se vio esta versión (o una más nueva) */
  $('newsDate').textContent = NOVEDADES.fecha + ' · tres consejos:';''', '''function showNews() {
  let seen = null;
  try { seen = localStorage.getItem(SEEN_KEY); } catch (_) { /* sin memoria: se muestra cada vez */ }
  const sv = /^\\d+$/.test(seen || '') ? +seen : 0;     /* hasta la 67 se guardaba una fecha («2026-12-02.1»): cuenta como anterior */
  try { if (sv < NOVEDADES.version) localStorage.setItem(SEEN_KEY, String(NOVEDADES.version)); } catch (_) { /* ídem */ }
  if (seen && sv >= NOVEDADES.version) return;          /* ya se vio esta versión (o una más nueva) */
  $('newsDate').textContent = 'Versión ' + NOVEDADES.version + ' · ' + NOVEDADES.fecha + ' · tres consejos:';''')
rep('''    ['Versión de la aplicación', NOVEDADES.id],''', '''    ['Versión de la aplicación', String(NOVEDADES.version)],''')

assert 'NOVEDADES.id' not in s

# ---------- Estudio: los íconos (+, estudios, nota) ya no bajan de renglón ----------
rep(""".lv-h1 { display: flex; align-items: center; justify-content: space-between; gap: 10px; min-height: 28px; }
.lv-hr { font: 600 calc(13px * var(--fsr)) /1.3 var(--font-body); color: var(--ink-2); }""",
    """/* el renglón de la cita: [cita «Griego»] [+ estudios nota] … [51 ⌄]. Si no cabe, baja «Griego», no los íconos */
.lv-h1 { display: flex; align-items: flex-start; gap: 8px; min-height: 28px; }
.lv-h1 > .ls-tog { margin: -2px 0 0 auto; }
.lv-hr { display: inline-flex; align-items: center; min-height: 26px; font: 600 calc(13px * var(--fsr)) /1.3 var(--font-body); color: var(--ink-2); }""")
rep(""".lv-hl { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 8px; min-width: 0; }""",
    """.lv-hl { display: flex; flex: 0 1 auto; flex-wrap: wrap; align-items: center; gap: 4px 8px; min-width: min-content; }""")
rep("""  hl.append(el('span', 'lv-hr', refText(v, 0)), ob, ic);
  h1.append(hl, groupToggle(arr.length, boxId));""", """  hl.append(el('span', 'lv-hr', refText(v, 0)), ob);
  h1.append(hl, ic, groupToggle(arr.length, boxId));""")

# ---------- proyectar ----------
PJ_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M3 4.5h18"/><path d="M4.5 4.5v10h15v-10"/><path d="M12 14.5V18"/><path d="M8.5 21l3.5-3 3.5 3"/></svg>'
rep("""<path d="M8.2 10.8l7.6-4.1M8.2 13.2l7.6 4.1"/></svg><span>Compartir</span></button>
  </div>""", """<path d="M8.2 10.8l7.6-4.1M8.2 13.2l7.6 4.1"/></svg><span>Compartir</span></button>
    <button class="rds-i" type="button" id="rdsProj">""" + PJ_ICON + """<span>Proyectar</span></button>
  </div>""")
rep("""<path d="M5 15H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v1"/></svg><span>Copiar lista</span></button>""",
    """<path d="M5 15H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v1"/></svg><span>Copiar lista</span></button>
                  <button type="button" role="menuitem" id="lsProj">""" + PJ_ICON + """<span>Proyectar</span></button>""")
rep("""<path d="M12 6.2v13.5"/></svg><span>Ver los pasajes</span></button>""", """<path d="M12 6.2v13.5"/></svg><span>Ver los pasajes</span></button>
        <button class="btn" type="button" id="stProj">""" + PJ_ICON + """<span>Proyectar</span></button>""")
rep("""<dialog class="wd" id="wd" aria-labelledby="wdWord">""", """<dialog class="pj" id="pj" aria-label="Proyectar">
  <div class="pj-in" id="pjIn">
  <div class="pj-stage" id="pjStage" tabindex="-1">
    <div class="pj-box" id="pjBox"><div class="pj-tx" id="pjTx"></div></div>
    <p class="pj-ref" id="pjRef"></p>
  </div>
  <div class="pj-bar" id="pjBar" role="toolbar" aria-label="Controles de la proyección">
    <button class="pj-b" type="button" id="pjX" aria-label="Salir" title="Salir (Esc)"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg></button>
    <span class="pj-sep" aria-hidden="true"></span>
    <button class="pj-b" type="button" id="pjPrev" aria-label="Anterior" title="Anterior (←)"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M14.5 6l-6 6 6 6"/></svg></button>
    <span class="pj-n" id="pjN"></span>
    <button class="pj-b" type="button" id="pjNext" aria-label="Siguiente" title="Siguiente (→ o barra espaciadora)"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9.5 6l6 6-6 6"/></svg></button>
    <span class="pj-sep" aria-hidden="true"></span>
    <button class="pj-b" type="button" id="pjSm" aria-label="Letra más chica" title="Letra más chica (−)">A−</button>
    <button class="pj-b" type="button" id="pjLg" aria-label="Letra más grande" title="Letra más grande (+)">A+</button>
    <button class="pj-b" type="button" id="pjTh" aria-label="Fondo claro" title="Fondo claro (C)"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="8"/><path class="f" d="M12 4a8 8 0 0 1 0 16z"/></svg></button>
    <button class="pj-b" type="button" id="pjFs" aria-label="Pantalla completa" title="Pantalla completa (F)" hidden><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg></button>
  </div>
  <p class="sr" id="pjSay" aria-live="polite"></p>
  </div>
</dialog>
<dialog class="wd" id="wd" aria-labelledby="wdWord">""")
rep("""/* lo que dicen Dios, el Ángel de Jehová y Jesús: en rojo (se apaga en «Aa» y en el menú ⋮) */""", """/* ---------- proyectar: un versículo a la vez, en pantalla completa y con la letra tan grande como quepa ---------- */
.pj { position: fixed; inset: 0; width: 100%; height: 100%; max-width: none; max-height: none; margin: 0; padding: 0; border: 0; background: #000; color: #f4f4f4; overflow: hidden; cursor: none; user-select: none; -webkit-user-select: none; touch-action: none; --pj-wj: #ff9a92; --pj-dim: rgba(244, 244, 244, 0.62); }
.pj::backdrop { background: #000; }
.pj.claro { background: #fff; color: #141414; --pj-wj: #b3261e; --pj-dim: rgba(20, 20, 20, 0.6); }
.pj.claro::backdrop { background: #fff; }
.pj.ctl { cursor: default; }
/* lo que va en pantalla completa es esto, no la ventana: un diálogo no puede ir en pantalla completa, y la página iría encima de él */
.pj-in { position: absolute; inset: 0; background: inherit; color: inherit; }
.pj-in::backdrop { background: #000; }
.pj.claro .pj-in::backdrop { background: #fff; }
.pj-stage { position: absolute; inset: 0; display: flex; flex-direction: column; padding: max(4vh, 18px) max(6vw, 20px) max(3vh, 14px); outline: none; }
.pj-box { flex: 1 1 auto; min-height: 0; display: flex; align-items: center; justify-content: center; overflow: hidden; }
.pj-tx { max-width: 100%; font: 400 40px/1.3 var(--font-display); text-align: left; text-wrap: pretty; overflow-wrap: break-word; }
.pj-tx .wj { color: var(--pj-wj); }
:root.wj-off .pj-tx .wj { color: inherit; }
.pj-tx sup { margin-right: 0.12em; font: 600 0.5em/1 var(--font-body); color: var(--pj-dim); }
.pj-tx .pj-lb { display: block; margin: 0 0 0.15em; font: 600 0.34em/1.2 var(--font-body); letter-spacing: 0.06em; text-transform: uppercase; color: var(--pj-dim); }
.pj-tx .pj-2 { display: block; margin-top: 0.5em; }
.pj-tx.pj-ti { text-align: center; font-weight: 600; }
.pj-tx .pj-sub { display: block; margin-top: 0.45em; font: 400 0.4em/1.3 var(--font-body); color: var(--pj-dim); }
.pj-ref { flex: none; margin: 1.2vh 0 0; text-align: right; font: 600 clamp(15px, 3.4vh, 44px)/1.2 var(--font-body); color: var(--pj-dim); }
.pj.negro .pj-stage { visibility: hidden; }
.pj-bar { position: absolute; left: 50%; bottom: max(12px, env(safe-area-inset-bottom)); transform: translateX(-50%); display: flex; align-items: center; gap: 2px; max-width: calc(100% - 16px); padding: 5px; border-radius: 14px; background: #202020; color: #fff; box-shadow: 0 4px 18px rgba(0, 0, 0, 0.35); opacity: 0; pointer-events: none; transition: opacity 0.2s; }
.pj.ctl .pj-bar { opacity: 1; pointer-events: auto; }
.pj-b { flex: none; display: inline-flex; align-items: center; justify-content: center; min-width: 44px; height: 44px; padding: 0 8px; border: 0; border-radius: 10px; background: none; color: inherit; font: 600 16px/1 var(--font-body); cursor: pointer; }
.pj-b:hover { background: rgba(255, 255, 255, 0.16); }
.pj-b:disabled { opacity: 0.35; cursor: default; background: none; }
.pj-b[hidden] { display: none; }
.pj-b svg { width: 22px; height: 22px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.pj-b svg .f { fill: currentColor; stroke: none; }
.pj-n { flex: none; min-width: 64px; padding: 0 4px; text-align: center; font: 600 15px/1 var(--font-body); font-variant-numeric: tabular-nums; }
.pj-sep { flex: none; width: 1px; height: 26px; margin: 0 3px; background: rgba(255, 255, 255, 0.25); }
@media (max-width: 480px) { .pj-b { min-width: 38px; padding: 0 5px; } .pj-n { min-width: 50px; } .pj-sep { margin: 0 1px; } }
/* lo que dicen Dios, el Ángel de Jehová y Jesús: en rojo (se apaga en «Aa» y en el menú ⋮) */""")
rep("""function rdsCloseAll() { rdSheetClose(); for (const id of ['mkList', 'stList', 'stDlg', 'stPick']) stDlgHide($(id)); }""",
    """function rdsCloseAll() { rdSheetClose(); for (const id of ['mkList', 'stList', 'stDlg', 'stPick']) stDlgHide($(id)); }
/* ---------- proyectar: un versículo a la vez, en pantalla completa y con letra grande (para la iglesia o una clase) ----------
   Desde la hoja de un versículo (su capítulo, desde ese versículo), el menú ⋮ (el pasaje; en Lectura, desde el versículo que
   está arriba) o un estudio (su título y sus pasajes). Se avanza con →, ↓, Av Pág, la barra espaciadora o Intro (lo que envían
   los controles de presentaciones) y se regresa con ←, ↑ o Re Pág; en el teléfono, tocando los lados o deslizando. «B» o «.»
   deja la pantalla en negro, «F» pone o quita la pantalla completa, «C» cambia el fondo, + y − la letra, y Esc sale.
   La letra se ajusta sola para llenar la pantalla; A− y A+ (y el fondo) se recuerdan. La pantalla no se apaga mientras tanto. */
const PJ_KEY = 'conexiones-biblia-proyectar';
const pj = { slides: [], i: 0, z: 1, claro: false, lock: null, fs: false, hideT: 0, x0: null, fitQ: false };
try { const o = JSON.parse(localStorage.getItem(PJ_KEY) || '{}'); if (+o.z > 0) pj.z = Math.min(1.6, Math.max(0.5, +o.z)); pj.claro = !!o.claro; } catch (_) { /* sin memoria: lo de siempre */ }
function pjSave() { try { localStorage.setItem(PJ_KEY, JSON.stringify({ z: pj.z, claro: pj.claro })); } catch (_) { /* sin memoria */ } }
function pjRows(a, b) {                                 /* un renglón por versículo (la RV1909 a veces junta dos) */
  const out = [];
  for (let v = a; v <= b && v < TOTAL; v++) {
    const r = rowAt(v);
    if (r.text && !(out.length && out[out.length - 1].s === r.s)) out.push({ s: r.s, e: r.e });
    if (r.e > v) v = r.e;
  }
  return out;
}
function pjChapter(v) { const c = verseChap[v]; return pjRows(chapStart[c], chapStart[c] + chapVerses[c] - 1); }
function pjText(k, s, e) {                              /* sin el título de los salmos; con sus números si son varios versículos */
  const T = VT[k] || vtext, f = document.createDocumentFragment(), tl = rd.titles && rd.titles.get(s), ns = [];
  for (let i = s; i <= e; i++) if (T[i]) ns.push(i);
  for (const i of ns) {
    const t = T[i]; let off = i === s && tl ? tl[k === 'bes' ? 1 : 0] : 0;
    while (off < t.length && t[off] === ' ') off++;
    if (f.childNodes.length) f.append(' ');
    if (ns.length > 1) f.append(el('sup', null, String(i - chapStart[verseChap[i]] + 1)));
    f.append(wjNodes(k, i, [t.slice(off)], off));
  }
  return f;
}
function pjShow() {
  const s = pj.slides[pj.i], tx = $('pjTx');
  if (!s) return;
  $('pj').classList.remove('negro');
  tx.className = 'pj-tx'; tx.textContent = ''; tx.style.fontSize = '';
  let say;
  if (s.t) {                                            /* la portada de un estudio */
    tx.classList.add('pj-ti'); tx.append(s.t); if (s.sub) tx.append(el('span', 'pj-sub', s.sub));
    $('pjRef').textContent = ''; say = s.t;
  } else {
    const two = verPref === 'ambas' && !!VT.bes, ref = refText(s.s, s.e - s.s);
    if (two) tx.append(el('span', 'pj-lb', 'Reina-Valera 1909'));
    tx.append(pjText(mainVer(), s.s, s.e));
    if (two) { const b = el('span', 'pj-2'); b.append(el('span', 'pj-lb', 'Español Sencillo'), pjText('bes', s.s, s.e)); tx.append(b); }
    $('pjRef').textContent = two ? ref : ref + ' · ' + verShort();
    say = ref + '. ' + tx.textContent;
  }
  $('pjN').textContent = (pj.i + 1) + ' / ' + pj.slides.length;
  $('pjPrev').disabled = pj.i <= 0; $('pjNext').disabled = pj.i >= pj.slides.length - 1;
  $('pjSay').textContent = say;
  pjFit();
}
function pjFit() {                                      /* la letra más grande con la que cabe todo (y no más de lo razonable) */
  const box = $('pjBox'), tx = $('pjTx'), H = box.clientHeight, W = box.clientWidth;
  if (!H || !W || !tx.firstChild) return;
  const fits = (px) => { tx.style.fontSize = px + 'px'; return tx.offsetHeight <= H && tx.scrollWidth <= W; };
  const fit = (max) => {
    if (fits(max)) return max;
    let lo = 12, hi = max;
    for (let n = 0; n < 10; n++) { const m = (lo + hi) / 2; if (fits(m)) lo = m; else hi = m; }
    return lo;
  };
  const cap = Math.max(28, Math.min(H * 0.22, W * 0.12));
  tx.style.fontSize = Math.max(12, Math.floor(pj.z <= 1 ? fit(cap) * pj.z : fit(cap * pj.z))) + 'px';
}
function pjGo(n) { if (n < 0 || n >= pj.slides.length) return; pj.i = n; pjShow(); }
function pjZoom(f) { pj.z = Math.min(1.6, Math.max(0.5, Math.round(pj.z * f * 100) / 100)); pjSave(); pjFit(); pjCtl(true); }
function pjThSync() { const b = $('pjTh'), t = pj.claro ? 'Fondo oscuro' : 'Fondo claro'; b.setAttribute('aria-label', t); b.title = t + ' (C)'; }
function pjCtl(on) {                                    /* la barra: aparece al mover el ratón o al tocar en medio, y se va sola */
  const d = $('pj'), bar = $('pjBar');
  clearTimeout(pj.hideT);
  d.classList.toggle('ctl', !!on);
  if (on) pj.hideT = setTimeout(() => { if (bar.matches(':hover') || bar.contains(document.activeElement)) pjCtl(true); else d.classList.remove('ctl'); }, 3000);
}
async function pjWake(on) {                             /* que la pantalla no se apague mientras se proyecta */
  try {
    if (on) { if (!pj.lock && navigator.wakeLock) { pj.lock = await navigator.wakeLock.request('screen'); pj.lock.addEventListener('release', () => { pj.lock = null; }); } }
    else if (pj.lock) { const l = pj.lock; pj.lock = null; await l.release(); }
  } catch (_) { pj.lock = null; }                       /* sin permiso: se apaga como siempre */
}
function pjFs(on) {                                     /* en pantalla completa va el contenido de la proyección (si fuera la página, quedaría encima) */
  const w = $('pjIn');
  if (!document.fullscreenEnabled || !w.requestFullscreen) return;
  if (on && document.fullscreenElement !== w) w.requestFullscreen({ navigationUI: 'hide' }).then(() => { pj.fs = true; }, () => { /* no se pudo: ocupa la ventana */ });
  else if (!on && document.fullscreenElement) document.exitFullscreen().catch(() => { /* ya había salido */ });
}
const pjFsOn = () => document.fullscreenElement === $('pjIn');
/* make: arma las diapositivas cuando ya está el texto; start: el versículo con el que empieza (o null: la primera) */
function pjOpen(make, start) {
  const d = $('pj');
  d.classList.toggle('claro', pj.claro); d.classList.remove('negro', 'ctl');
  pj.slides = []; pj.i = 0;
  $('pjTx').className = 'pj-tx'; $('pjTx').textContent = ''; $('pjRef').textContent = ''; $('pjN').textContent = '';
  if (!d.open) d.showModal();
  $('pjStage').focus({ preventScroll: true });
  $('pjFs').hidden = !document.fullscreenEnabled;
  pjThSync(); pjFs(true); pjWake(true); pjCtl(true);
  const go = () => {
    if (!d.open) return;
    if (!rd.poem) rdInit();
    pj.slides = (vstate === 'ready' && make()) || [];
    if (!pj.slides.length) { $('pjTx').textContent = 'No se pudo cargar el texto.'; return; }
    pj.i = start == null ? 0 : Math.max(0, pj.slides.findIndex((x) => !x.t && x.s <= start && start <= x.e));
    pjShow();
  };
  const need = [];
  if (vstate !== 'ready') need.push(loadVerseText());
  if (verPref === 'ambas' && !VT.bes) need.push(loadText('bes').catch(() => null));
  if (need.length) { $('pjTx').textContent = 'Cargando…'; Promise.all(need).then(go, go); } else go();
}
function wireProject() {
  const d = $('pj'), stage = $('pjStage');
  $('pjX').addEventListener('click', () => { if (pjFsOn()) document.exitFullscreen().catch(() => { /* ya había salido */ }); d.close(); });
  $('pjPrev').addEventListener('click', () => pjGo(pj.i - 1));
  $('pjNext').addEventListener('click', () => pjGo(pj.i + 1));
  $('pjSm').addEventListener('click', () => pjZoom(1 / 1.15));
  $('pjLg').addEventListener('click', () => pjZoom(1.15));
  $('pjTh').addEventListener('click', () => { pj.claro = !pj.claro; d.classList.toggle('claro', pj.claro); pjThSync(); pjSave(); });
  $('pjFs').addEventListener('click', () => pjFs(!pjFsOn()));
  $('pjBar').addEventListener('click', (e) => { if (e.detail) stage.focus({ preventScroll: true }); pjCtl(true); });   /* con el dedo o el ratón: las teclas siguen funcionando */
  d.addEventListener('keydown', (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    const k = e.key;
    if ((k === ' ' || k === 'Enter') && e.target.closest && e.target.closest('.pj-bar button')) return;   /* un botón de la barra, con el teclado */
    let ok = true;
    if (['ArrowRight', 'ArrowDown', 'PageDown', ' ', 'Enter', 'n', 'N'].includes(k)) pjGo(pj.i + 1);
    else if (['ArrowLeft', 'ArrowUp', 'PageUp', 'Backspace', 'p', 'P'].includes(k)) pjGo(pj.i - 1);
    else if (k === 'Home') pjGo(0);
    else if (k === 'End') pjGo(pj.slides.length - 1);
    else if (k === 'b' || k === 'B' || k === '.') d.classList.toggle('negro');
    else if (k === 'f' || k === 'F') pjFs(!pjFsOn());
    else if (k === 'F5') pjFs(true);                     /* el botón de «iniciar presentación» de algunos controles: pantalla completa, sin recargar la página */
    else if (k === 'c' || k === 'C') $('pjTh').click();
    else if (k === '+' || k === '=') pjZoom(1.15);
    else if (k === '-' || k === '_') pjZoom(1 / 1.15);
    else if (k === 'Tab') { pjCtl(true); ok = false; }
    else ok = false;
    if (ok) e.preventDefault();
  });
  d.addEventListener('pointerdown', (e) => { pj.x0 = e.target.closest('.pj-bar') ? null : { x: e.clientX, y: e.clientY }; });
  d.addEventListener('pointerup', (e) => {                /* tocar los lados: anterior y siguiente; en medio, la barra; deslizar también cambia */
    const s = pj.x0; pj.x0 = null;
    if (!s || e.target.closest('.pj-bar')) return;
    const dx = e.clientX - s.x, dy = e.clientY - s.y;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.5) { pjGo(pj.i + (dx < 0 ? 1 : -1)); return; }
    if (Math.abs(dx) > 12 || Math.abs(dy) > 12) return;
    if (d.classList.contains('negro')) { d.classList.remove('negro'); return; }
    const w = window.innerWidth;
    if (e.clientX < w * 0.3) pjGo(pj.i - 1); else if (e.clientX > w * 0.7) pjGo(pj.i + 1); else pjCtl(!d.classList.contains('ctl'));
  });
  d.addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse' && e.buttons === 0) pjCtl(true); });
  d.addEventListener('close', () => { clearTimeout(pj.hideT); pjWake(false); if (pj.fs) { pj.fs = false; if (document.fullscreenElement) document.exitFullscreen().catch(() => { /* ya había salido */ }); } d.classList.remove('ctl', 'negro'); });
  document.addEventListener('fullscreenchange', () => { if (!pjFsOn()) pj.fs = false; });
  window.addEventListener('resize', () => { if (d.open && !pj.fitQ) { pj.fitQ = true; requestAnimationFrame(() => { pj.fitQ = false; pjFit(); }); } });
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible' && d.open) pjWake(true); });
  /* los botones que lo abren */
  $('rdsProj').addEventListener('click', () => { const c = rdsCur; if (!c) return; const v = c.v; rdsCloseAll(); pjOpen(() => pjChapter(v), v); });
  $('lsProj').addEventListener('click', () => {
    const bl = pas.blocks.slice(); if (!bl.length) return;
    let start = bl[0].v0;
    const cur = rdRunCur(), cv = cur && cur.dataset && cur.dataset.v ? +cur.dataset.v : -1;   /* desde el versículo que va arriba (el de la barra) */
    if (bl.some((b) => b.v0 <= cv && cv <= b.v1)) start = cv;
    pjOpen(() => { let rows = []; for (const b of bl) rows = rows.concat(pjRows(b.v0, b.v1)); return rows.length === 1 ? pjChapter(rows[0].s) : rows; }, start);
  });
  $('stProj').addEventListener('click', () => {
    const x = stCur; if (!x || !x.it.length) return;
    const its = x.it.map((p) => [p.v, p.x]), ti = stTitle(x);
    pjOpen(() => { let rows = [{ t: ti, sub: plural(its.length, 'pasaje', 'pasajes') }]; for (const [v, n] of its) rows = rows.concat(pjRows(v, v + n)); return rows; }, null);
  });
}""")
rep("""  wireMenu();
  $('listBody').addEventListener('click', onListClick);""", """  wireMenu();
  wireProject();
  $('listBody').addEventListener('click', onListClick);""")
rep("""  $('lsStAdd').hidden = words || !pas.blocks.length;""", """  $('lsStAdd').hidden = words || !pas.blocks.length;
  $('lsProj').hidden = words || !pas.blocks.length;""")
rep("""  for (const id of ['stShare', 'stRead', 'stCopy']) $(id).disabled = !x.it.length;""", """  for (const id of ['stShare', 'stRead', 'stCopy', 'stProj']) $(id).disabled = !x.it.length;""")

# ---------- la hoja: cinco botones a 360 px sin partir palabras («Compar-tir») ----------
rep(""".rds-i span { max-width: 100%; text-align: center; overflow-wrap: break-word; }   /* si no cabe, en dos renglones («Leer / capítulo») */""",
    """.rds-i span { max-width: 100%; text-align: center; overflow-wrap: break-word; }   /* si no cabe, en dos renglones («Leer / capítulo») */
/* con cinco botones en un teléfono angosto, el nombre se achica un poco para que quepa su palabra más larga («Compartir», 4.9 veces el tamaño de la letra) */
.rds-i { container-type: inline-size; }
.rds-i span { font-size: clamp(9.5px, 19.5cqi, 12.5px); }""")

# ---------- novedades ----------
rep("""    ['Nuevo: palabras de Dios en rojo.', ' Lo que dicen Dios, el Ángel de Jehová y Jesús va en rojo, en las dos versiones. Si lo prefieres sin color, apágalo en «Aa».'],
    ['Toca un versículo o una cita.', ' Se abre su hoja: «Ver sus conexiones», leer su capítulo, escuchar, copiar, compartir, color, nota y estudio.'],""",
    """    ['Nuevo: proyectar.', ' En la hoja de un versículo, en el menú ⋮ o en un estudio, «Proyectar» lo muestra en pantalla completa, un versículo a la vez y con la letra tan grande como quepa. Avanza con las flechas, la barra espaciadora o un control de presentaciones; en el teléfono, tocando los lados.'],
    ['Palabras de Dios en rojo.', ' Lo que dicen Dios, el Ángel de Jehová y Jesús va en rojo, en las dos versiones. Si lo prefieres sin color, apágalo en «Aa».'],""")
rep("""' en Estudio, junto a «Griego», el lápiz muestra tu nota y el ícono de estudio, en cuáles está el versículo;""",
    """' en Estudio, junto a la cita, el lápiz muestra tu nota y el ícono de estudio, en cuáles está el versículo;""")
open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
