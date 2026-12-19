'use strict';
/* ---------- enlaces que agregan (escritos a mano; por ejemplo, en la guía de estudio) ----------
     …#agregar-estudio/El-título/juan-3:16,romanos-5:8=Una-nota
     …#agregar-memorizar/El-grupo/juan-3:16=Jóvenes,salmos-23:1-3=Adultos   (sin grupo: …#agregar-memorizar/juan-3:16)
   Los pasajes se escriben como en los demás enlaces (libro-capítulo:versículos), separados con comas. En el título, el grupo
   y las notas, «-» y «+» son espacios. Seguridad: antes de agregar, siempre se muestra lo que trae y se pregunta; solo
   agrega (no borra nada ni cambia lo que ya hay), con límites (de largo, de pasajes y de versículos), como texto simple, y
   el enlace se quita de la dirección al abrirlo (al recargar, no vuelve a preguntar). */
const ADD_RE = /^#agregar-(estudio|memorizar)(?=\/|$)/, ADD_MAX = 4000, ADD_MAXP = { estudio: ST_MAXP, memorizar: 40 };
let addGo = null;
function addWords(s) { const t = String(s || '').replace(/[-+_]/g, ' '); try { return decodeURIComponent(t); } catch (_) { return t; } }
function addRef(s) {                                    /* «juan-3:16», «1-corintios-13:4-7» → «juan 3:16», «1 corintios 13:4-7» */
  let t = String(s || ''); try { t = decodeURIComponent(t); } catch (_) { /* tal cual */ }
  t = t.replace(/[+_]/g, ' ').replace(/\s+/g, ' ').trim();
  const m = /^(.*?[^\d\s-])[-\s]+(\d[\d:.\s-]*)$/u.exec(t);
  return m ? m[1].replace(/-/g, ' ') + ' ' + m[2].replace(/\s/g, '') : t.replace(/-/g, ' ');
}
function addParse(h) {                                  /* { kind, name, items: [{ v, x, nt, label }], errors } o null */
  const m = ADD_RE.exec(h); if (!m) return null;
  const kind = m[1], r = { kind, name: '', items: [], errors: [] };
  if (h.length > ADD_MAX) { r.errors.push('el enlace es demasiado largo.'); return r; }
  const segs = h.slice(m[0].length).split('/').filter((x) => x !== '');
  let list = segs[0] || '';
  if (segs.length >= 2) { r.name = addWords(segs[0]); list = segs.slice(1).join(','); }
  r.name = mzTxt(r.name, kind === 'estudio' ? 120 : MZ_GMAX);
  const max = ADD_MAXP[kind], nmax = kind === 'estudio' ? 300 : MZ_NMAX;
  let cut = false;
  for (const raw of list.split(/[,;]/)) {
    if (cut || !raw.trim()) continue;
    const i = raw.indexOf('='), q = addRef(i < 0 ? raw : raw.slice(0, i)), nt = i < 0 ? '' : mzTxt(addWords(raw.slice(i + 1)), nmax);
    const p = parsePassages(q);
    if (!p.blocks.length) { r.errors.push(...(p.errors.length ? p.errors : ['No se entendió «' + q + '».'])); continue; }
    for (const b of p.blocks) {
      const x = b.v1 - b.v0;
      if (kind === 'memorizar' && x >= MZ_MAXV) { r.errors.push('Para memorizar, elige hasta ' + MZ_MAXV + ' versículos (' + refText(b.v0, x) + ' tiene más).'); continue; }
      if (r.items.some((y) => y.v === b.v0 && y.x === x)) continue;
      if (r.items.length >= max) { cut = true; break; }
      r.items.push({ v: b.v0, x, nt, label: refText(b.v0, x) });
    }
  }
  if (cut) r.errors.push('Solo se toman los primeros ' + max + ' pasajes.');
  return r;
}
function addAsk(o) {                                    /* o: { title, lead, rows: [[texto, nota]], warn, ok, go } */
  const d = $('addDlg'), ul = $('addUl'), w = $('addWarn');
  $('addTitle').textContent = o.title; $('addLead').textContent = o.lead;
  ul.textContent = '';
  for (const [t, nt] of o.rows) { const li = el('li', null, t); if (nt) li.append(' ', el('span', 'mzl-nt', nt)); ul.append(li); }
  w.textContent = (o.warn || []).join(' '); w.hidden = !w.textContent;
  $('addOk').textContent = o.ok || 'Agregar';
  addGo = o.go;
  stDlgShow(d); d.scrollTop = 0; ul.scrollTop = 0;
}
function addOpen() {                                    /* al abrir un enlace que agrega */
  const r = addParse(location.hash);
  if (!r) return;
  setHash(curHash() || location.pathname + location.search, false);   /* el enlace se quita de la dirección */
  if (!r.items.length) { toast('No se pudo leer el enlace' + (r.errors.length ? ': ' + r.errors[0] : '.')); return; }
  const rows = r.items.map((y) => [y.label, y.nt]);
  if (r.kind === 'estudio') {
    const ti = r.name || r.items.map((y) => y.label).join('; ').slice(0, 120);
    addAsk({ title: 'Agregar un estudio', lead: 'Este enlace agrega a «Mis estudios» el estudio «' + ti + '», con ' + plural(r.items.length, 'pasaje', 'pasajes') + ':',
      rows, warn: r.errors, ok: 'Agregar', go: () => addStudy(ti, r.items) });
  } else {
    const k = mainVer(), n = r.items.length;
    addAsk({ title: 'Agregar versículos de memoria', lead: (r.name ? 'Este enlace agrega al grupo «' + r.name + '» de tus versículos de memoria ' : 'Este enlace agrega a tus versículos de memoria ')
      + (n === 1 ? 'este pasaje' : 'estos ' + n + ' pasajes') + ' (en la ' + VERS[k].short + '):', rows, warn: r.errors, ok: 'Agregar',
      go: () => { const msg = mzImport(r.name, r.items.map((y) => ({ v: y.v, x: y.x, k, nt: y.nt }))); mzListOpen(); mzListMsg(msg); if (r.name) mzGFocus(r.name, '.mzg-t'); } });
  }
}
function addStudy(ti, items) {                          /* el estudio (si ya estaba igual, ese) y se abre */
  const its = items.map((y) => ({ v: y.v, x: y.x, n: y.nt || '' }));
  const had = stLoad().find((x) => x.ti === ti && x.it.length === its.length && x.it.every((p, i) => p.v === its[i].v && p.x === its[i].x));
  if (had) { stOpen(had, false, 'Ya tenías este estudio en «Mis estudios».'); return; }
  const x = { id: stNewId(), t: Date.now(), ti, de: '', it: its, rec: 1 };
  stLoad().unshift(x);
  if (stStore()) stOpen(x, false, 'Se agregó a «Mis estudios».');
}
function wireAdd() {
  const d = $('addDlg'), no = () => stDlgHide(d);
  $('addX').addEventListener('click', no); $('addNo').addEventListener('click', no);
  d.addEventListener('click', (e) => { if (e.target === d) no(); });     /* clic en el fondo */
  d.addEventListener('close', () => { addGo = null; });
  $('addOk').addEventListener('click', () => { const f = addGo; addGo = null; stDlgHide(d); if (f) f(); });
}
/* ---------- Lectura o Estudio en el enlace: …#juan-3/lectura, …#juan-3:16,romanos-5:8/estudio (los que se comparten lo llevan) ---------- */
function hashMode() { let h = location.hash || ''; try { h = decodeURIComponent(h); } catch (_) { /* tal cual */ } const m = /\/(lectura|estudio)$/i.exec(h); return m ? m[1].toLowerCase() : ''; }
const modeSfx = () => (rd.on ? '/lectura' : '/estudio');
/* ---------- arranque ---------- */
let pending = null;                                     /* búsqueda hecha mientras cargaban los datos */
function init() {
  buildStaticUi();
  try { buildStructure(); } catch (err) {
    $('jumpMsg').classList.add('err');
    $('jumpMsg').textContent = 'No se pudieron cargar los datos. Recarga la página (' + err.message + ').';
    return;
  }
  readTokens();
  wireCites();
  wireWord();
  wireNoteSwipe(); wireOgHold();
  try { history.scrollRestoration = 'manual'; } catch (_) { /* el navegador decide */ }   /* al ir y volver, el lugar en la lista lo pone la página */
  /* con un enlace a un pasaje (#juan-3, #juan-1:1-5,hechos-5:14 o los de antes) se muestra; sin enlace, solo la búsqueda */
  const wantSrc = location.hash === '#fuentes';
  const fromHash = pasHashText(), wq0 = fromHash ? wordQuery(fromHash) : null, sq0 = fromHash && !wq0 ? textQuery(fromHash) : null;
  if (fromHash) { const hm = hashMode(); if (hm) setMode(hm === 'lectura', false); }   /* …/lectura o …/estudio: así se abre (sin cambiar lo que se eligió) */
  const pr = fromHash && !sq0 && !wq0 ? parsePassages(fromHash, true) : { blocks: [], errors: [] };
  if (fromHash && pr.errors.length) { $('jumpMsg').textContent = pr.errors.join(' '); $('jumpMsg').classList.add('err'); }
  pas.blocks = pr.blocks; pas.text = pasLabel(pr.blocks); pas.focus = !!rd.on;
  if (sq0) { pas.search = sq0; pas.text = '«' + sq0 + '»'; $('jump').value = sq0; syncClear(); }   /* enlace a una búsqueda de palabras */
  if (wq0) { pas.word = { s: wq0 }; pas.text = wq0; $('jump').value = wq0; syncClear(); }           /* enlace a una concordancia */
  if (pas.blocks.length) state.sel = verseChap[pas.blocks[0].v0];
  ready = true;
  renderPlotHead(); renderLegend(); renderLista();
  if (pending !== null) { const t = pending; pending = null; if (runPassages(t, { clearNav: true })) { addRecent(pas.text); $('jump').blur(); } }
  if (location.hash && !wantSrc) syncHash();          /* deja el enlace en su forma corta */
  tabSync();
  if (!pas.text && !wantSrc && !/^#((estudio|memorizar|e|m)=|agregar-)/.test(location.hash)) startLast();   /* sin enlace: Lectura, en el último pasaje */
  if (/^#estudio=/.test(location.hash)) stFromHash();  /* un estudio compartido */
  if (/^#memorizar=/.test(location.hash)) mzFromHash();   /* un versículo de memoria (o un grupo) compartido */
  if (ADD_RE.test(location.hash)) addOpen();            /* un enlace que agrega (un estudio o versículos de memoria) */
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden') lastSave(); });
  window.addEventListener('pagehide', lastSave);
  if (wantSrc) openSources();
  const retheme = () => { readTokens(); renderLegend(); renderLista(); };
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change', retheme);
  new MutationObserver(retheme).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  window.addEventListener('hashchange', onHashChange);
  acctInit();
  rsInit();
  if (FB_ON) delInit();
  if (/^#[me]=/.test(location.hash)) linkOpen();        /* un enlace corto (de un versículo de memoria o de un estudio) */
  prefetchVerseText();
}
/* Después de lo que se ve al abrir (en Lectura, el libro del pasaje), en segundo plano: el resto del texto y luego las
   conexiones; no en ahorro de datos ni en redes 2G (ahí se baja cada cosa al usarla). bgDone: cuando terminó (o falló). */
let bgDone = null;
function prefetchVerseText() {
  const nc = navigator.connection;
  if (nc && (nc.saveData || /(^|-)2g$/.test(nc.effectiveType || ''))) return;
  bgStarted = true;
  bgDone = Promise.all(firstWaits).then(() => new Promise((ok) => setTimeout(ok, 300)))
    .then(() => loadVerseText())
    .then(() => (refsState === 'ready' ? null : loadRefs(false)))
    .catch(() => null);
}
/* Instalable como app: sw.js guarda la página y los datos para abrirla sin conexión. Se registra cuando la página ya bajó
   el texto y las conexiones (están en la caché del navegador), para no bajarlos dos veces; a más tardar, en medio minuto. */
function registerOffline() {
  if (!('serviceWorker' in navigator) || !window.isSecureContext) return;
  try { navigator.serviceWorker.register('sw.js').catch(() => {}); } catch (_) { /* sin permiso (dentro de un marco, por ejemplo): la página funciona igual */ }
}
window.addEventListener('load', () => setTimeout(() => {
  Promise.race([bgDone || Promise.resolve(), new Promise((ok) => setTimeout(ok, 30000))]).then(registerOffline);
}, 4000));
init();
