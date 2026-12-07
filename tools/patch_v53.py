r"""v53: estudios.
Una lista de pasajes con título, descripción y una nota en cada pasaje, para una clase, un sermón o un estudio bíblico.
- «Mis estudios» (menú ⋮ y al abrir la página): crear, ver, editar (título, descripción, pasajes en orden con su nota,
  subir, bajar y quitar con «Deshacer») y eliminar.
- «Agregar a un estudio»: en el menú ⋮ (el pasaje que se ve) y en la hoja de un versículo.
- Ver un estudio: sus pasajes con el texto y las notas; tocar uno lo abre, y arriba de la lista queda una barra con el
  estudio («2 de 5») para pasar al anterior o al siguiente. «Ver los pasajes» los abre todos juntos.
- Compartir con un enlace que lleva todo el estudio (#estudio=…): quien lo abre lo ve y queda en sus estudios.
  «Copiar el texto»: el estudio con el texto de cada pasaje y sus notas.
- La copia de seguridad (Guardar copia / Recuperar copia) guarda también los estudios."""
import os
W = '..'
s = open(f'{W}/index.v52_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

NOTEBOOK = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="5" y="3.5" width="14" height="17" rx="2"/><path d="M9 8.5h6M9 12h6M9 15.5h3.5"/></svg>'
ADDLIST = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 6.5h11M4 11.5h11M4 16.5h6.5"/><path d="M17.5 13.5v7M14 17h7"/></svg>'
SHARE = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="18" cy="5.5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="18.5" r="2.5"/><path d="M8.2 10.8l7.6-4.1M8.2 13.2l7.6 4.1"/></svg>'
COPY = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v1"/></svg>'
BOOK = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 5.5C6.5 4.5 9.5 4.6 12 6.2c2.5-1.6 5.5-1.7 8-.7V19c-2.5-1-5.5-.9-8 .7-2.5-1.6-5.5-1.7-8-.7z"/><path d="M12 6.2v13.5"/></svg>'
PENCIL = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 20l4.2-1 10-10-3.2-3.2-10 10z"/><path d="M13.6 6.2l3.2 3.2"/></svg>'
PLUS = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 5v14M5 12h14"/></svg>'
ARROW = '<svg class="rs-a" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 5l7 7-7 7"/></svg>'

# ---------- estilos ----------
rep('''.mkl-bk .btn { display: inline-flex; align-items: center; gap: 7px; height: 40px; margin: 6px 8px 0 0; font-weight: 600; }''',
    '''.mkl-bk .btn { display: inline-flex; align-items: center; gap: 7px; height: 40px; margin: 6px 8px 0 0; font-weight: 600; }
.mk-acts { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }
.mk-acts .mk-nb { margin-top: 0; }
/* ---------- estudios ---------- */
.btn.pri { background: var(--ink); border-color: var(--ink); color: var(--surface); }
.btn.pri:hover { background: var(--ink); opacity: 0.88; }
.stl .src-body, .std .src-body, .stp .src-body { padding-top: 12px; }
.stl-new, .std-acts .btn, .std-foot .btn { display: inline-flex; align-items: center; gap: 7px; height: 42px; border-radius: 10px; font-weight: 600; }
.stl-new svg, .std-acts svg, .st-bt svg, .std-ref svg { flex: none; width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linejoin: round; stroke-linecap: round; }
.src-body .stl-list { margin: 12px 0 0; padding: 0; list-style: none; }
.src-body .stl-list > li { margin: 0; border-top: 1px solid var(--grid); }
.stl-it { display: block; width: 100%; padding: 11px 6px; border: 0; border-radius: 6px; background: none; color: var(--ink); font: inherit; text-align: left; cursor: pointer; }
.stl-it:hover { background: var(--grid); }
.stl-t { display: block; font: 600 17px/1.3 var(--font-display); overflow-wrap: anywhere; }
.stl-m { display: block; margin-top: 2px; color: var(--ink-2); font-size: 13px; }
.src-body .stl-list > .stl-empty { margin: 12px 0; color: var(--ink-2); font-size: 14px; border: 0; }
.std-meta { margin: 0 0 4px; color: var(--ink-2); font-size: 13px; }
.src-body .std-de { margin: 6px 0 10px; font-size: 15px; line-height: 1.5; white-space: pre-wrap; overflow-wrap: anywhere; }
.std-acts { display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0 2px; }
.src-body .std-st { min-height: 1.3em; margin: 6px 2px 0; color: var(--ink-2); font-size: 13px; }
.src-body .std-list { margin: 6px 0 0; padding: 0; list-style: none; }
.src-body .std-list > li { margin: 0; padding: 12px 0; border-top: 1px solid var(--grid); }
.std-ref { display: flex; align-items: center; gap: 10px; color: var(--ink); text-decoration: none; font-size: 16px; border-radius: 6px; }
.std-ref:hover b { text-decoration: underline; }
.std-ref b { flex: 1 1 auto; min-width: 0; }
.std-ref svg { color: var(--ink-2); }
.std-n { flex: none; display: grid; place-items: center; min-width: 26px; height: 26px; padding: 0 6px; border-radius: 13px; background: var(--grid); color: var(--ink); font: 600 13px/1 var(--font-body); font-variant-numeric: tabular-nums; }
.src-body .std-tx { display: -webkit-box; -webkit-line-clamp: 4; -webkit-box-orient: vertical; overflow: hidden; margin: 6px 0 0 36px; font: 400 calc(15.5px * var(--fsr)) / 1.5 var(--font-display); }
.std-vn { margin-right: 2px; color: var(--ink-2); font: 600 0.68em/1 var(--font-body); vertical-align: 0.42em; }
.src-body .std-nt { margin: 8px 0 0 36px; padding: 6px 10px; border-left: 3px solid var(--axis); border-radius: 0 6px 6px 0; background: var(--grid); font-size: calc(14.5px * var(--fsr)); line-height: 1.45; white-space: pre-wrap; overflow-wrap: anywhere; }
.src-body .std-list > .std-empty { color: var(--ink-2); font-size: 14px; border: 0; }
.std-lb { display: block; margin: 12px 0 4px; color: var(--ink-2); font-size: 12.5px; font-weight: 600; }
.std input, .std textarea { display: block; width: 100%; padding: 9px 11px; border: 1px solid var(--axis); border-radius: 8px; background: var(--surface); color: var(--ink); font: 400 16px/1.4 var(--font-body); }
.std textarea { min-height: 64px; resize: vertical; }
.std input:focus, .std textarea:focus { outline: 2px solid var(--focus); outline-offset: 1px; }
.std #stTi { font: 600 18px/1.3 var(--font-display); }
.std-eh { display: flex; align-items: center; gap: 6px; }
.std-eh b { flex: 1 1 auto; min-width: 0; font-size: 15.5px; }
.std-ib { flex: none; display: grid; place-items: center; width: 38px; height: 38px; padding: 0; border: 1px solid var(--axis); border-radius: 8px; background: var(--surface); color: var(--ink); font: 400 18px/1 var(--font-body); cursor: pointer; }
.std-ib:hover { background: var(--grid); }
.std-ib:disabled { opacity: 0.35; cursor: default; }
.std-ib:disabled:hover { background: var(--surface); }
.std .std-nin { min-height: 44px; margin-top: 8px; font-size: 15px; }
.std-add { display: flex; gap: 8px; margin-top: 12px; }
.std-add input { flex: 1 1 auto; min-width: 0; }
.std-add .btn { flex: none; height: 42px; border-radius: 8px; font-weight: 600; }
.src-body .std-msg { min-height: 1.3em; margin: 6px 2px 0; color: var(--ink-2); font-size: 13px; }
.src-body .std-msg.err { color: var(--ink); }
.std-undo { margin-left: 6px; padding: 2px 4px; border: 0; background: none; color: var(--ink); font: 600 13px/1.3 var(--font-body); text-decoration: underline; cursor: pointer; }
.std-foot { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; margin-top: 18px; padding-top: 12px; border-top: 1px solid var(--grid); }
.std-del.sure { background: var(--ink); border-color: var(--ink); color: var(--surface); }
.stp-new { margin-top: 10px; }
/* la barra del estudio, arriba de la lista */
.st-bar { display: flex; align-items: center; gap: 6px; margin: 0 0 10px; padding: 4px 4px 4px 6px; border: 1px solid var(--axis); border-radius: 10px; background: var(--grid); }
.st-bar[hidden] { display: none; }
.st-bt { flex: 1 1 auto; min-width: 0; display: grid; grid-template-columns: auto minmax(0, 1fr); align-items: center; column-gap: 9px; min-height: 42px; padding: 3px 6px; border: 0; border-radius: 7px; background: none; color: var(--ink); font: inherit; text-align: left; cursor: pointer; }
.st-bt:hover { background: var(--surface); }
.st-bt svg { grid-row: 1 / span 2; }
.st-bn { grid-column: 2; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: 14.5px; font-weight: 600; line-height: 1.25; }
.st-bc { grid-column: 2; color: var(--ink-2); font-size: 12.5px; line-height: 1.2; font-variant-numeric: tabular-nums; }
.nw { white-space: nowrap; }
.st-bar .btn { flex: none; display: grid; place-items: center; width: 38px; height: 38px; padding: 0; font-size: 20px; line-height: 1; }
.st-bar .btn[hidden] { display: none; }''')

# ---------- menú ⋮ ----------
rep('''<span>Compartir</span></button>
                  <button type="button" role="menuitem" id="lsClose">''', '''<span>Compartir</span></button>
                  <button type="button" role="menuitem" id="lsStAdd">''' + ADDLIST + '''<span>Agregar a un estudio</span></button>
                  <button type="button" role="menuitem" id="lsClose">''')
rep('''<span>Mis notas y marcadores</span></button>
                  <button type="button" role="menuitem" id="lsRep" data-rep>''', '''<span>Mis notas y marcadores</span></button>
                  <button type="button" role="menuitem" id="lsStList">''' + NOTEBOOK + '''<span>Mis estudios</span></button>
                  <button type="button" role="menuitem" id="lsRep" data-rep>''')

# ---------- la hoja del versículo: «Agregar a un estudio» junto a «Escribir una nota» ----------
rep('''    <button class="btn mk-nb" type="button" id="rdsNoteBtn">''' + PENCIL + '''<span>Escribir una nota</span></button>''',
    '''    <div class="mk-acts"><button class="btn mk-nb" type="button" id="rdsNoteBtn">''' + PENCIL + '''<span>Escribir una nota</span></button><button class="btn mk-nb" type="button" id="rdsStAdd">''' + ADDLIST + '''<span>Agregar a un estudio</span></button></div>''')
rep('''<section class="rds-mk" aria-label="Marcador y nota">''', '''<section class="rds-mk" aria-label="Marcador, nota y estudio">''')

# ---------- al abrir la página ----------
rep('''<span class="rs-r" id="mkHomeN"></span>''' + ARROW + '''</button>''', '''<span class="rs-r" id="mkHomeN"></span>''' + ARROW + '''</button>
    <button type="button" class="card resume" id="stHome" hidden><span class="rs-l">Mis estudios</span><span class="rs-r" id="stHomeN"></span>''' + ARROW + '''</button>''')

# ---------- la barra del estudio, arriba de la lista ----------
rep('''        <div class="ls-head">
''', '''        <div class="ls-head">
          <div class="st-bar" id="stBar" hidden>
            <button class="st-bt" type="button" id="stBarT">''' + NOTEBOOK + '''<span class="st-bn" id="stBarName"></span><span class="st-bc" id="stBarPos"></span></button>
            <button class="btn" type="button" id="stBarPrev" aria-label="Pasaje anterior del estudio" title="Pasaje anterior del estudio">‹</button>
            <button class="btn" type="button" id="stBarNext" aria-label="Pasaje siguiente del estudio" title="Pasaje siguiente del estudio">›</button>
            <button class="btn" type="button" id="stBarX" aria-label="Dejar el estudio" title="Dejar el estudio">×</button>
          </div>
''')

# ---------- copia de seguridad: también los estudios ----------
BK_TEXT = 'Tus notas, marcadores y estudios se guardan solo en este dispositivo. Guarda una copia de todo para pasarlos a otro teléfono o por si se borran los datos del navegador.'
rep('''      <p>Tus notas y marcadores se guardan solo en este dispositivo. Guarda una copia para pasarlos a otro teléfono o por si se borran los datos del navegador.</p>''',
    '''      <p>''' + BK_TEXT + '''</p>''')

# ---------- los diálogos ----------
rep('''<dialog class="src mkl" id="mkList" aria-labelledby="mkTitle">''', '''<dialog class="src stl" id="stList" aria-labelledby="stLTitle">
  <div class="src-head">
    <h2 id="stLTitle">Mis estudios</h2>
    <button class="src-x" type="button" id="stLX" aria-label="Cerrar">×</button>
  </div>
  <div class="src-body">
    <p>Un estudio reúne pasajes en orden, con un título y tus notas, para una clase, un sermón o un estudio bíblico. Se comparte con un enlace.</p>
    <button class="btn pri stl-new" type="button" id="stLNew">''' + PLUS + '''<span>Nuevo estudio</span></button>
    <p class="std-st" id="stLSt" role="status"></p>
    <ul class="stl-list" id="stUl"></ul>
    <section class="mkl-bk" aria-labelledby="stBkH">
      <h3 id="stBkH">Copia de seguridad</h3>
      <p>''' + BK_TEXT + '''</p>
      <button class="btn" type="button" id="stLSave"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 4v11"/><path d="M7.5 10.5L12 15l4.5-4.5"/><path d="M5 19h14"/></svg><span>Guardar copia</span></button><button class="btn" type="button" id="stLLoad"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 15V4"/><path d="M7.5 8.5L12 4l4.5 4.5"/><path d="M5 19h14"/></svg><span>Recuperar copia</span></button>
    </section>
  </div>
</dialog>
<dialog class="src std" id="stDlg" aria-labelledby="stTitle">
  <div class="src-head">
    <h2 id="stTitle">Estudio</h2>
    <button class="src-x" type="button" id="stX" aria-label="Cerrar">×</button>
  </div>
  <div class="src-body">
    <div id="stView">
      <p class="std-meta" id="stMeta"></p>
      <p class="std-de" id="stDe" hidden></p>
      <div class="std-acts">
        <button class="btn pri" type="button" id="stShare">''' + SHARE + '''<span>Compartir</span></button>
        <button class="btn" type="button" id="stRead">''' + BOOK + '''<span>Ver los pasajes</span></button>
        <button class="btn" type="button" id="stCopy">''' + COPY + '''<span>Copiar el texto</span></button>
        <button class="btn" type="button" id="stEdit">''' + PENCIL + '''<span>Editar</span></button>
      </div>
      <p class="std-st" id="stSt" role="status"></p>
      <ol class="std-list" id="stOl"></ol>
    </div>
    <div id="stEditBox" hidden>
      <label class="std-lb" for="stTi">Título</label>
      <input id="stTi" maxlength="120" placeholder="Por ejemplo: La segunda venida de Cristo" autocomplete="off">
      <label class="std-lb" for="stDeIn">Descripción (opcional)</label>
      <textarea id="stDeIn" rows="2" maxlength="2000" placeholder="De qué trata, para quién es…"></textarea>
      <h3>Pasajes</h3>
      <ol class="std-list" id="stEdOl"></ol>
      <form class="std-add" id="stAddF" autocomplete="off">
        <input id="stAddIn" placeholder="Agregar: Juan 14:1-3" aria-label="Pasaje para agregar (por ejemplo, Juan 14:1-3)" spellcheck="false" enterkeyhint="done">
        <button class="btn" type="submit">Agregar</button>
      </form>
      <p class="std-msg" id="stAddMsg" role="status"></p>
      <div class="std-foot">
        <button class="btn pri" type="button" id="stDone">Listo</button>
        <button class="btn std-del" type="button" id="stDel">Eliminar estudio</button>
      </div>
    </div>
  </div>
</dialog>
<dialog class="src stp" id="stPick" aria-labelledby="stPTitle">
  <div class="src-head">
    <h2 id="stPTitle">Agregar a un estudio</h2>
    <button class="src-x" type="button" id="stPX" aria-label="Cerrar">×</button>
  </div>
  <div class="src-body">
    <p id="stPWhat"></p>
    <ul class="stl-list" id="stPUl"></ul>
    <button class="btn stl-new stp-new" type="button" id="stPNew">''' + PLUS + '''<span>Nuevo estudio</span></button>
  </div>
</dialog>
<dialog class="src mkl" id="mkList" aria-labelledby="mkTitle">''')

# ---------- enlaces #estudio=… ----------
rep('''  if (!t || t === 'fuentes') return null;''', '''  if (!t || t === 'fuentes' || /^estudio=/.test(t)) return null;   /* #estudio=… lo abre su propio código */''')
rep('''  if (location.hash === '#fuentes') { openSources(); return; }''', '''  if (location.hash === '#fuentes') { openSources(); return; }
  if (/^#estudio=/.test(location.hash)) { stFromHash(); return; }''')
rep('''  if (pas.text) { $('resume').hidden = true; $('mkHome').hidden = true; lastQ(); }''',
    '''  if (pas.text) { $('resume').hidden = true; $('mkHome').hidden = true; $('stHome').hidden = true; lastQ(); }
  stBarSync();                                          /* la barra del estudio, si el pasaje es uno de sus pasajes */''')
rep('''  if (rd.on) { for (const id of ['lsClose', 'lsOpen', 'lsView', 'lsFull']) $(id).hidden = true; $('lsCopy').hidden = false; }''',
    '''  if (rd.on) { for (const id of ['lsClose', 'lsOpen', 'lsView', 'lsFull']) $(id).hidden = true; $('lsCopy').hidden = false; }
  $('lsStAdd').hidden = words || !pas.blocks.length;''')

# ---------- la copia de seguridad, con los estudios ----------
rep('''  const m = mkLoad(), vs = Object.keys(m).map(Number).sort((a, b) => a - b);
  if (!vs.length) return;
  const data = { app: 'Conexiones de la Biblia', tipo: 'notas y marcadores', version: 1, fecha: new Date().toISOString(),
    notas: vs.map((v) => ({ ref: refText(v, 0), v, color: m[v].c || '', nota: m[v].n || '', t: m[v].t || 0 })) };
  const now = new Date(), p2 = (n) => String(n).padStart(2, '0');
  const name = 'conexiones-notas-' + now.getFullYear()''', '''  stFlush();
  const m = mkLoad(), vs = Object.keys(m).map(Number).sort((a, b) => a - b), sts = stLoad();
  if (!vs.length && !sts.length) return;
  const data = { app: 'Conexiones de la Biblia', tipo: 'notas, marcadores y estudios', version: 2, fecha: new Date().toISOString(),
    notas: vs.map((v) => ({ ref: refText(v, 0), v, color: m[v].c || '', nota: m[v].n || '', t: m[v].t || 0 })),
    estudios: sts.map((x) => ({ titulo: x.ti, id: x.id, t: x.t, ti: x.ti, de: x.de, it: x.it.map((p) => [p.v, p.x, p.n]), ...(x.rec ? { rec: 1 } : {}) })) };
  const now = new Date(), p2 = (n) => String(n).padStart(2, '0');
  const name = 'conexiones-copia-' + now.getFullYear()''')
rep('''await navigator.share({ files: [f], title: 'Copia de mis notas' }); return; }''', '''await navigator.share({ files: [f], title: 'Copia de mis notas y estudios' }); return; }''')
rep('''  const list = d && Array.isArray(d.notas) ? d.notas : null;
  if (!list) { toast('Ese archivo no es una copia de tus notas.'); return; }
  const m = mkLoad(); let n = 0;''', '''  const list = d && Array.isArray(d.notas) ? d.notas : null, sts = d && Array.isArray(d.estudios) ? d.estudios : null;
  if (!list && !sts) { mkSay('Ese archivo no es una copia de tus notas.'); return; }
  const m = mkLoad(); let n = 0;''')
rep('''  for (const x of list) {
    const v = Math.floor(+(x && x.v)); if (!(v >= 0 && v < TOTAL)) continue;''', '''  for (const x of list || []) {
    const v = Math.floor(+(x && x.v)); if (!(v >= 0 && v < TOTAL)) continue;''')
rep('''  if (n) { mkSave(); mkPaintAll(); mkHomeSync(); }
  mkListRender();
  toast(n ? 'Se recuperaron ' + (n === 1 ? '1 nota o marcador.' : n + ' notas y marcadores.') : 'No había nada nuevo en la copia.');''',
    '''  if (n) { mkSave(); mkPaintAll(); mkHomeSync(); }
  const ns = sts ? stMerge(sts) : 0;                    /* los estudios: el más reciente de cada uno */
  mkListRender();
  const parts = [];
  if (n) parts.push(n === 1 ? '1 nota o marcador' : n + ' notas y marcadores');
  if (ns) parts.push(ns === 1 ? '1 estudio' : ns + ' estudios');
  mkSay(parts.length ? 'Se recuperaron ' + parts.join(' y ') + '.' : 'No había nada nuevo en la copia.');''')
rep('''  $('mkSave').disabled = !all.length;''', '''  $('mkSave').disabled = !all.length && !stLoad().length;''')
rep('''async function mkImport(file) {''', '''/* el aviso: en la lista de estudios, si está abierta (un aviso abajo quedaría detrás de ella); si no, abajo */
function mkSay(msg) { if ($('stList').open && !$('mkList').open) $('stLSt').textContent = msg; else toast(msg); }
async function mkImport(file) {''')

# ---------- el código de los estudios ----------
rep('''/* ---------- la flecha para ir arriba ----------''', r'''/* ---------- estudios: una lista de pasajes con título y notas ----------
   Para una clase, un sermón o un estudio bíblico: un título, una descripción y los pasajes en orden, cada uno con su nota.
   Se guardan en el dispositivo y se comparten con un enlace que lleva todo el estudio (#estudio=…, en base64): quien lo
   abre lo ve y queda en sus estudios. Si lo cambia, pasa a ser suyo (con otro nombre interno), y un enlace más nuevo de
   quien lo compartió llega como otro estudio. Al recorrer sus pasajes, una barra arriba de la lista dice cuál es
   («2 de 5») y pasa al anterior o al siguiente. */
const ST_KEY = 'conexiones-biblia-estudios', ST_MAXP = 60, ST_MAXN = 2000;
let ST = null, stCur = null, stCtx = '', stEditing = false, stSaveT = 0, stDelT = 0, stPickItems = null, stUndo = null;
function stClean(x) {                                   /* un estudio bien formado, o null */
  if (!x || typeof x !== 'object' || typeof x.id !== 'string' || !/^[a-z0-9]{4,16}$/.test(x.id)) return null;
  const it = [];
  for (const p of Array.isArray(x.it) ? x.it : []) {
    const a = Array.isArray(p) ? p : [p && p.v, p && p.x, p && p.n];
    const v = Math.floor(+a[0]), w = Math.floor(+a[1] || 0);
    if (!(v >= 0 && w >= 0 && v + w < TOTAL) || it.some((q) => q.v === v && q.x === w)) continue;
    it.push({ v, x: w, n: typeof a[2] === 'string' ? a[2].slice(0, ST_MAXN) : '' });
    if (it.length >= ST_MAXP) break;
  }
  const s = { id: x.id, t: Math.max(0, Math.floor(+x.t) || 0), ti: typeof x.ti === 'string' ? x.ti.slice(0, 120) : '', de: typeof x.de === 'string' ? x.de.slice(0, ST_MAXN) : '', it };
  if (x.rec) s.rec = 1;
  return s;
}
function stLoad() {
  if (ST) return ST;
  if (!TOTAL) return [];
  let a = [];
  try { a = JSON.parse(localStorage.getItem(ST_KEY) || '[]'); } catch (_) { a = []; }
  ST = (Array.isArray(a) ? a : []).map(stClean).filter(Boolean);
  return ST;
}
function stStore() {
  try { localStorage.setItem(ST_KEY, JSON.stringify(stLoad())); return true; } catch (_) { toast('No se pudo guardar en este dispositivo.'); return false; }
}
const stGet = (id) => stLoad().find((x) => x.id === id) || null;
const stNewId = () => (Date.now().toString(36) + Math.random().toString(36).slice(2, 6)).slice(-10);
const stTitle = (x) => x.ti.trim() || 'Estudio sin título';
const stEmpty = (x) => !x.ti.trim() && !x.de.trim() && !x.it.length;
function stDate(t) {
  const d = new Date(t), o = { day: 'numeric', month: 'long' };
  if (d.getFullYear() !== new Date().getFullYear()) o.year = 'numeric';
  try { return d.toLocaleDateString('es-MX', o); } catch (_) { return d.toLocaleDateString(); }
}
/* la cita de un pasaje: capítulos completos por su nombre («Juan 3», «Judas», «Juan 3-4») */
function stLabel(v, x) {
  const e = Math.min(TOTAL - 1, v + x), c1 = verseChap[v], c2 = verseChap[e], b = chapBook[c1];
  if (v === chapStart[c1] && e === chapStart[c2] + chapVerses[c2] - 1 && chapBook[c2] === b) {
    if (BOOKS[b][4] === 1) return BOOKS[b][0];
    return c1 === c2 ? chapLabel(c1) : BOOKS[b][0] + ' ' + chapNum[c1] + '-' + chapNum[c2];
  }
  return refText(v, x);
}
/* el texto de un pasaje con sus números: para verlo (nodos) o para copiarlo (texto) */
function stRows(v, x, max, each) {
  const e = Math.min(TOTAL - 1, v + x);
  let i = rowAt(v).s, pc = verseChap[v], n = 0;
  while (i <= e) {
    let j = i + 1; while (j < TOTAL && !vtext[j]) j++;
    const t = vtext[i];
    if (t) {
      if (n >= max) { each(null, '[…]'); break; }
      each(x > 0 ? rowLabel(i, j - 1, pc) : '', t); n++; pc = verseChap[j - 1];
    }
    i = j;
  }
}
function stLabEl(lab) {                                 /* la cita, con capítulo y versículos juntos */
  const b = el('b'), i = lab.lastIndexOf(' ');
  if (i > 0 && /\d/.test(lab.slice(i))) b.append(lab.slice(0, i + 1), el('span', 'nw', lab.slice(i + 1))); else b.textContent = lab;
  return b;
}
function stTextPlain(v, x, max) { const out = []; stRows(v, x, max, (num, t) => out.push((num ? num + ' ' : '') + t)); return out.join(' '); }
function stTextNodes(v, x, max) {
  const f = document.createDocumentFragment();
  stRows(v, x, max, (num, t) => { if (f.childNodes.length) f.append(' '); if (num) f.append(el('span', 'std-vn', num)); f.append(t); });
  return f;
}
/* el enlace lleva todo el estudio: { v: 1, id, t, ti, de, it: [[v, x, nota]] } en JSON y base64 (para URL) */
function stB64(str) {
  const u = new TextEncoder().encode(str); let b = '';
  for (let i = 0; i < u.length; i += 0x8000) b += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000));
  return btoa(b).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}
function stUnB64(t) {
  const b = atob(t.replace(/-/g, '+').replace(/_/g, '/')), u = new Uint8Array(b.length);
  for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
  return new TextDecoder().decode(u);
}
const stHash = (x) => '#estudio=' + stB64(JSON.stringify({ v: 1, id: x.id, t: x.t, ti: x.ti, de: x.de || undefined, it: x.it.map((p) => (p.n ? [p.v, p.x, p.n] : [p.v, p.x])) }));
const stLink = (x) => SITE + stHash(x);
function stDecode(h) {
  try { const x = stClean(JSON.parse(stUnB64(decodeURIComponent(h)))); return x && (x.ti.trim() || x.it.length) ? x : null; } catch (_) { return null; }
}
/* un cambio: la fecha y, si era un estudio recibido, desde ahora es tuyo */
function stTouch(x) {
  x.t = Date.now();
  if (x.rec) { const old = x.id; delete x.rec; x.id = stNewId(); if (stCtx === old) stCtx = x.id; }
  clearTimeout(stSaveT); stSaveT = setTimeout(stFlush, 400);
}
function stFlush() {
  clearTimeout(stSaveT);
  if (!stSaveT) return;
  stSaveT = 0;
  stStore(); stHomeSync();
  if ($('stList').open) stListRender();
  if (stCur && $('stDlg').open && /^#estudio=/.test(location.hash)) setHash(stHash(stCur), false);   /* el enlace de arriba, al día */
  stBarSync();
}
function stRemove(id) {
  ST = stLoad().filter((x) => x.id !== id); stStore();
  if (stCtx === id) stCtx = '';
  stHomeSync(); stBarSync();
}
/* juntar estudios de una copia de seguridad: los que faltan y los que vienen más nuevos */
function stMerge(arr) {
  const list = stLoad(); let n = 0;
  for (const raw of arr) {
    const x = stClean(raw); if (!x || stEmpty(x)) continue;
    const cur = list.find((y) => y.id === x.id);
    if (!cur) { list.push(x); n++; } else if (x.t > cur.t) { Object.assign(cur, x); if (!x.rec) delete cur.rec; n++; }
  }
  if (n) { stStore(); stHomeSync(); if ($('stList').open) stListRender(); }
  return n;
}
function stDlgShow(d) { if (d.showModal) { if (!d.open) d.showModal(); } else d.setAttribute('open', ''); }
function stDlgHide(d) { if (d.close) { if (d.open) d.close(); } else d.removeAttribute('open'); }
/* ---- al abrir la página ---- */
function stHomeSync() {
  const b = $('stHome');
  if (!ready || pas.text) { b.hidden = true; return; }
  const n = stLoad().length;
  $('stHomeN').textContent = !n ? 'Prepara una clase o un sermón' : n === 1 ? '1 estudio' : fmt(n) + ' estudios';
  b.hidden = false;
}
/* ---- la lista de estudios ---- */
function stListOpen() { $('stLSt').textContent = ''; stListRender(); stDlgShow($('stList')); }
function stListRender() {
  const ul = $('stUl'), list = stLoad().slice().sort((a, b) => b.t - a.t);
  ul.textContent = '';
  if (!list.length) ul.append(el('li', 'stl-empty', 'Todavía no tienes estudios. Toca «Nuevo estudio», ponle un título y agrega los pasajes en el orden en que los vas a ver.'));
  for (const x of list) {
    const li = el('li'), b = el('button', 'stl-it'); b.type = 'button'; b.dataset.id = x.id;
    b.append(el('span', 'stl-t', stTitle(x)), el('span', 'stl-m', (x.rec ? 'Recibido · ' : '') + plural(x.it.length, 'pasaje', 'pasajes') + ' · ' + stDate(x.t)));
    li.append(b); ul.append(li);
  }
  $('stLSave').disabled = !list.length && !Object.keys(mkLoad()).length;
}
/* ---- un estudio: verlo o editarlo ---- */
function stOpen(x, edit, msg) {
  stCur = x; stEditing = !!edit; stUndo = null;
  $('stSt').textContent = msg || ''; $('stAddMsg').textContent = ''; $('stAddMsg').classList.remove('err'); $('stAddIn').value = '';
  stDelReset();
  stRender();
  const d = $('stDlg'); stDlgShow(d); d.scrollTop = 0;
  if (edit && !x.ti.trim()) setTimeout(() => { try { $('stTi').focus(); } catch (_) { /* sin foco */ } }, 60);
  if (vstate !== 'ready') loadVerseText().then(() => { if (d.open && stCur === x && !stEditing) stRenderView(); });
}
function stRender() {
  $('stView').hidden = stEditing; $('stEditBox').hidden = !stEditing;
  if (stEditing) stRenderEdit(); else stRenderView();
}
function stRenderView() {
  const x = stCur, ol = $('stOl');
  $('stTitle').textContent = stTitle(x);
  $('stMeta').textContent = (x.rec ? 'Recibido por enlace · ' : '') + plural(x.it.length, 'pasaje', 'pasajes') + ' · ' + stDate(x.t);
  const de = $('stDe'); de.textContent = x.de.trim(); de.hidden = !x.de.trim();
  for (const id of ['stShare', 'stRead', 'stCopy']) $(id).disabled = !x.it.length;
  ol.textContent = '';
  if (!x.it.length) ol.append(el('li', 'std-empty', 'Este estudio todavía no tiene pasajes. Toca «Editar» para agregarlos.'));
  x.it.forEach((p, k) => {
    const li = el('li', 'std-it'), a = el('a', 'std-ref'), lab = stLabel(p.v, p.x);
    a.href = hashFor(p.v, p.x); a.dataset.k = String(k);
    a.setAttribute('aria-label', 'Pasaje ' + (k + 1) + ': ' + lab);
    a.append(el('span', 'std-n', String(k + 1)), stLabEl(lab));
    a.insertAdjacentHTML('beforeend', '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 5l7 7-7 7"/></svg>');
    li.append(a);
    if (vstate === 'ready') { const t = el('p', 'std-tx'); t.append(stTextNodes(p.v, p.x, 12)); if (t.textContent) li.append(t); }
    if (p.n.trim()) li.append(el('p', 'std-nt', p.n.trim()));
    ol.append(li);
  });
}
function stGrow(ta) { ta.style.height = 'auto'; ta.style.height = Math.min(ta.scrollHeight + 2, 360) + 'px'; }
function stRenderEdit() {
  const x = stCur, ol = $('stEdOl');
  $('stTitle').textContent = x.ti.trim() ? 'Editar el estudio' : 'Nuevo estudio';
  if ($('stTi').value !== x.ti) $('stTi').value = x.ti;
  if ($('stDeIn').value !== x.de) $('stDeIn').value = x.de;
  ol.textContent = '';
  if (!x.it.length) ol.append(el('li', 'std-empty', 'Todavía no hay pasajes. Escríbelos abajo, uno o varios a la vez: «Juan 14:1-3; Hechos 1:9-11».'));
  x.it.forEach((p, k) => {
    const li = el('li', 'std-ei'), h = el('div', 'std-eh'), lab = stLabel(p.v, p.x);
    h.append(el('span', 'std-n', String(k + 1)), stLabEl(lab));
    for (const [a, sym, name, off] of [['up', '↑', 'Subir', k === 0], ['dn', '↓', 'Bajar', k === x.it.length - 1], ['rm', '×', 'Quitar', false]]) {
      const b = el('button', 'std-ib', sym); b.type = 'button'; b.dataset.a = a; b.dataset.k = String(k); b.disabled = off;
      b.title = name; b.setAttribute('aria-label', name + ' ' + lab); h.append(b);
    }
    const ta = el('textarea', 'std-nin'); ta.rows = 2; ta.dataset.k = String(k); ta.maxLength = ST_MAXN; ta.value = p.n;
    ta.placeholder = 'Nota (opcional)'; ta.setAttribute('aria-label', 'Nota de ' + lab);
    li.append(h, ta); ol.append(li);
  });
  requestAnimationFrame(() => { for (const ta of ol.querySelectorAll('textarea')) stGrow(ta); stGrow($('stDeIn')); });
}
function stAddItems(x, items) {                         /* sin repetir; devuelve cuántos se agregaron */
  let n = 0;
  for (const q of items) {
    if (x.it.length >= ST_MAXP) break;
    if (x.it.some((p) => p.v === q.v && p.x === q.x)) continue;
    x.it.push({ v: q.v, x: q.x, n: '' }); n++;
  }
  if (n) stTouch(x);
  return n;
}
function stNew(items) {
  const x = { id: stNewId(), t: Date.now(), ti: '', de: '', it: [] };
  for (const q of items || []) if (!x.it.some((p) => p.v === q.v && p.x === q.x)) x.it.push({ v: q.v, x: q.x, n: '' });
  stLoad().unshift(x); stStore(); stHomeSync();
  stOpen(x, true);
}
function stDelReset() { clearTimeout(stDelT); const b = $('stDel'); b.classList.remove('sure'); b.textContent = 'Eliminar estudio'; }
/* ---- recorrer el estudio ---- */
function stGo(x, k) {
  const p = x && x.it[k];
  if (!p || !ready) return;
  stCtx = x.id;
  stDlgHide($('stDlg')); stDlgHide($('stList'));
  goTo(stLabel(p.v, p.x));
  stBarSync();
}
function stReadAll(x) {
  if (!x || !x.it.length || !ready) return;
  stCtx = x.id;
  stDlgHide($('stDlg')); stDlgHide($('stList'));
  goTo(x.it.map((p) => stLabel(p.v, p.x)).join('; '));
  stBarSync();
}
function stBarSync() {
  const bar = $('stBar'), x = stCtx ? stGet(stCtx) : null, bl = pas.blocks;
  let k = -2;
  if (x && x.it.length && bl.length && pas.search == null && !pas.word) {
    if (bl.length === 1) k = x.it.findIndex((p) => p.v === bl[0].v0 && p.v + p.x === bl[0].v1);
    if (k < 0) k = bl.length === x.it.length && bl.every((b, i) => b.v0 === x.it[i].v && b.v1 === x.it[i].v + x.it[i].x) ? -1 : -2;
  }
  if (k === -2) { bar.hidden = true; return; }
  const n = x.it.length;
  $('stBarName').textContent = stTitle(x);
  $('stBarPos').textContent = k >= 0 ? 'Pasaje ' + (k + 1) + ' de ' + n : 'Todos: ' + plural(n, 'pasaje', 'pasajes');
  $('stBarT').setAttribute('aria-label', 'Ver el estudio «' + stTitle(x) + '»' + (k >= 0 ? ': pasaje ' + (k + 1) + ' de ' + n : ''));
  $('stBarPrev').hidden = $('stBarNext').hidden = k < 0;
  $('stBarPrev').disabled = k <= 0; $('stBarNext').disabled = k < 0 || k >= n - 1;
  bar.dataset.k = String(k); bar.hidden = false;
}
/* ---- agregar el pasaje que se ve, o un versículo ---- */
function stPick(items, label) {
  if (!items.length) return;
  if (!stLoad().length) { if ($('rdSheet').open) rdSheetClose(); stNew(items); return; }   /* sin estudios: uno nuevo, ya con el pasaje */
  stPickItems = items;
  $('stPWhat').textContent = '¿A qué estudio quieres agregar ' + label + '?';
  const ul = $('stPUl'); ul.textContent = '';
  for (const x of stLoad().slice().sort((a, b) => b.t - a.t)) {
    const li = el('li'), b = el('button', 'stl-it'); b.type = 'button'; b.dataset.id = x.id;
    const has = items.every((q) => x.it.some((p) => p.v === q.v && p.x === q.x));
    b.append(el('span', 'stl-t', stTitle(x)), el('span', 'stl-m', plural(x.it.length, 'pasaje', 'pasajes') + (has ? ' · ya lo tiene' : '')));
    li.append(b); ul.append(li);
  }
  stDlgShow($('stPick'));
}
function stPickDone(id) {
  const x = stGet(id); if (!x || !stPickItems) return;
  const n = stAddItems(x, stPickItems);
  stFlush();
  stDlgHide($('stPick'));
  const msg = n ? 'Se agregó a «' + stTitle(x) + '».' : 'Ya estaba en «' + stTitle(x) + '».';
  if ($('rdSheet').open) $('rdsNoteSt').textContent = msg; else toast(msg);   /* en la hoja, el aviso va en ella */
}
/* ---- compartir y copiar ---- */
function stShareText(x) {
  const out = [stTitle(x)];
  if (x.de.trim()) out.push(x.de.trim());
  out.push('');
  x.it.forEach((p, k) => out.push((k + 1) + '. ' + stLabel(p.v, p.x) + (p.n.trim() ? ' — ' + p.n.trim() : '')));
  out.push('', 'Ábrelo en Conexiones de la Biblia:', stLink(x));
  return out.join('\n');
}
async function stShare() {
  const x = stCur; if (!x || !x.it.length) return;
  stFlush();
  const text = stShareText(x), data = { title: stTitle(x) + ' · Conexiones de la Biblia', text };
  let can = false;
  try { can = !!navigator.share && (!navigator.canShare || navigator.canShare(data)); } catch (_) { can = false; }
  if (can) {
    try { await navigator.share(data); return; }        /* en el mismo toque, sin esperar antes */
    catch (e) { if (e && e.name === 'AbortError') return; }
  }
  const ok = await copyText(text);
  $('stSt').textContent = ok ? 'Se copió el mensaje con el enlace: pégalo donde quieras compartirlo.' : 'No se pudo compartir.';
}
async function stCopy() {
  const x = stCur; if (!x || !x.it.length) return;
  if (vstate !== 'ready') { $('stSt').textContent = 'Espera: el texto aún se está cargando.'; return; }
  const out = [stTitle(x)];
  if (x.de.trim()) out.push(x.de.trim());
  x.it.forEach((p, k) => {
    out.push('', (k + 1) + '. ' + stLabel(p.v, p.x) + ' (' + verShort() + ')');
    const t = stTextPlain(p.v, p.x, 80); if (t) out.push(t);
    if (p.n.trim()) out.push('Nota: ' + p.n.trim());
  });
  out.push('', stLink(x));
  const ok = await copyText(out.join('\n'));
  $('stSt').textContent = ok ? 'Se copió el estudio con el texto de cada pasaje.' : 'No se pudo copiar el texto.';
}
/* ---- abrir un enlace #estudio=… ---- */
function stUnhash() { if (/^#estudio=/.test(location.hash)) setHash(curHash() || location.pathname + location.search, false); }
function stFromHash() {
  const x = stDecode(location.hash.slice(9));
  if (!x) { stUnhash(); toast('No se pudo abrir el estudio: el enlace está incompleto.'); return; }
  const list = stLoad(), cur = list.find((y) => y.id === x.id);
  let show = cur, msg = '';
  if (!cur) { x.rec = 1; list.unshift(x); stStore(); stHomeSync(); show = x; msg = 'Te compartieron este estudio y se guardó en «Mis estudios».'; }
  else if (x.t > cur.t) {                               /* el enlace trae una versión más nueva */
    const rec = cur.rec; Object.assign(cur, x); if (rec) cur.rec = 1; else delete cur.rec;
    stStore(); msg = 'Se actualizó con la versión del enlace.';
  }
  stOpen(show, false, msg);
}
function wireSt() {
  const dl = $('stDlg'), li = $('stList'), pk = $('stPick');
  $('lsStList').addEventListener('click', stListOpen);
  $('stHome').addEventListener('click', stListOpen);
  $('lsStAdd').addEventListener('click', () => { if (pas.blocks.length && pas.search == null && !pas.word) stPick(pas.blocks.map((b) => ({ v: b.v0, x: b.v1 - b.v0 })), pas.text); });
  $('rdsStAdd').addEventListener('click', () => { if (!rdsCur) return; const v = rdsCur.v, w = Math.max(0, (rdsCur.e || v) - v); stPick([{ v, x: w }], refText(v, w)); });
  for (const [d, x] of [[li, 'stLX'], [dl, 'stX'], [pk, 'stPX']]) {
    $(x).addEventListener('click', () => stDlgHide(d));
    d.addEventListener('click', (e) => { if (e.target === d) stDlgHide(d); });     /* clic en el fondo */
  }
  $('stLNew').addEventListener('click', () => stNew());
  $('stUl').addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('.stl-it'); if (b) { const x = stGet(b.dataset.id); if (x) stOpen(x, false); } });
  $('stLSave').addEventListener('click', mkExport);
  $('stLLoad').addEventListener('click', () => $('mkFile').click());
  $('stPUl').addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('.stl-it'); if (b) stPickDone(b.dataset.id); });
  $('stPNew').addEventListener('click', () => { const it = stPickItems; stDlgHide(pk); if ($('rdSheet').open) rdSheetClose(); stNew(it); });
  /* ver */
  $('stOl').addEventListener('click', (e) => {
    const a = e.target.closest && e.target.closest('.std-ref'); if (!a || !stCur) return;
    if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;   /* con Ctrl o Cmd, en otra pestaña */
    e.preventDefault(); stGo(stCur, +a.dataset.k);
  });
  $('stShare').addEventListener('click', stShare);
  $('stCopy').addEventListener('click', stCopy);
  $('stRead').addEventListener('click', () => stReadAll(stCur));
  $('stEdit').addEventListener('click', () => { stEditing = true; stUndo = null; $('stAddMsg').textContent = ''; stRender(); dl.scrollTop = 0; });
  /* editar */
  $('stTi').addEventListener('input', () => { if (!stCur) return; stCur.ti = $('stTi').value.slice(0, 120); stTouch(stCur); });
  $('stDeIn').addEventListener('input', () => { if (!stCur) return; stCur.de = $('stDeIn').value.slice(0, ST_MAXN); stTouch(stCur); stGrow($('stDeIn')); });
  $('stEdOl').addEventListener('input', (e) => {
    const ta = e.target; if (!stCur || !ta.classList || !ta.classList.contains('std-nin')) return;
    const p = stCur.it[+ta.dataset.k]; if (!p) return;
    p.n = ta.value.slice(0, ST_MAXN); stTouch(stCur); stGrow(ta);
  });
  $('stEdOl').addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('.std-ib'); if (!b || b.disabled || !stCur) return;
    const k = +b.dataset.k, it = stCur.it, a = b.dataset.a, msg = $('stAddMsg');
    if (!it[k]) return;
    let fk = k;
    if (a === 'rm') {
      stUndo = { p: it[k], k }; it.splice(k, 1); fk = Math.min(k, it.length - 1);
      msg.classList.remove('err'); msg.textContent = 'Se quitó ' + stLabel(stUndo.p.v, stUndo.p.x) + '.';
      const u = el('button', 'std-undo', 'Deshacer'); u.type = 'button'; u.id = 'stUndo'; msg.append(u);
    } else {
      const j = a === 'up' ? k - 1 : k + 1; if (j < 0 || j >= it.length) return;
      [it[k], it[j]] = [it[j], it[k]]; fk = j;
    }
    stTouch(stCur); stRenderEdit();
    const nb = $('stEdOl').querySelector('.std-ib[data-a="' + a + '"][data-k="' + fk + '"]:not(:disabled)') || $('stEdOl').querySelector('.std-ib[data-k="' + fk + '"]:not(:disabled)');
    if (nb) nb.focus(); else $('stAddIn').focus();
  });
  $('stAddMsg').addEventListener('click', (e) => {
    if (!e.target.closest || !e.target.closest('#stUndo') || !stUndo || !stCur) return;
    stCur.it.splice(Math.min(stUndo.k, stCur.it.length), 0, stUndo.p); stUndo = null;
    stTouch(stCur); stRenderEdit(); $('stAddMsg').textContent = 'Se volvió a poner.';
  });
  $('stAddF').addEventListener('submit', (e) => {
    e.preventDefault();
    const inp = $('stAddIn'), t = inp.value.trim(), msg = $('stAddMsg'); if (!t || !stCur) return;
    stUndo = null;
    const r = parsePassages(t);
    if (!r.blocks.length) { msg.textContent = r.errors.join(' ') || 'Escribe un pasaje; por ejemplo, «Juan 14:1-3».'; msg.classList.add('err'); return; }
    const before = stCur.it.length, n = stAddItems(stCur, r.blocks.map((b) => ({ v: b.v0, x: b.v1 - b.v0 })));
    const full = stCur.it.length >= ST_MAXP && n < r.blocks.length;
    msg.classList.toggle('err', !n || r.errors.length > 0);
    msg.textContent = (n ? 'Se agregó ' + stCur.it.slice(before).map((p) => stLabel(p.v, p.x)).join('; ') + '.' : full ? 'Un estudio puede tener hasta ' + ST_MAXP + ' pasajes.' : 'Ya estaba en el estudio.')
      + (r.errors.length ? ' ' + r.errors.join(' ') : '');
    if (n) { inp.value = ''; stRenderEdit(); }
  });
  $('stDone').addEventListener('click', () => { stFlush(); stEditing = false; stUndo = null; stDelReset(); $('stSt').textContent = ''; stRender(); dl.scrollTop = 0; });
  $('stDel').addEventListener('click', () => {
    const b = $('stDel'); if (!stCur) return;
    if (!b.classList.contains('sure')) {                /* dos toques: el primero pregunta */
      b.classList.add('sure'); b.textContent = '¿Eliminarlo? Toca otra vez';
      clearTimeout(stDelT); stDelT = setTimeout(stDelReset, 4000); return;
    }
    const name = stTitle(stCur); stDelReset();
    clearTimeout(stSaveT); stSaveT = 0; stRemove(stCur.id); stCur = null; stDlgHide(dl);
    if (li.open) { stListRender(); $('stLSt').textContent = 'Se eliminó «' + name + '».'; } else toast('Se eliminó «' + name + '».');
  });
  dl.addEventListener('close', () => {
    stFlush();
    const x = stCur;
    if (x && stEmpty(x)) stRemove(x.id);                /* un estudio nuevo que quedó vacío no se guarda */
    stCur = null; stEditing = false; stUndo = null; stDelReset();
    stUnhash();
    if (li.open) stListRender();
  });
  /* la barra del estudio */
  $('stBarT').addEventListener('click', () => { const x = stGet(stCtx); if (x) stOpen(x, false); });
  $('stBarPrev').addEventListener('click', () => { const x = stGet(stCtx); if (x) stGo(x, +$('stBar').dataset.k - 1); });
  $('stBarNext').addEventListener('click', () => { const x = stGet(stCtx); if (x) stGo(x, +$('stBar').dataset.k + 1); });
  $('stBarX').addEventListener('click', () => { stCtx = ''; stBarSync(); });
  window.addEventListener('pagehide', stFlush);
  window.addEventListener('storage', (e) => { if (e.key === ST_KEY) { ST = null; stHomeSync(); if (li.open) stListRender(); stBarSync(); } });   /* otra pestaña */
}

/* ---------- la flecha para ir arriba ----------''')
rep('''wireSources(); wireReport(); wireMk(); wireToTop(); wireSize();''', '''wireSources(); wireReport(); wireMk(); wireSt(); wireToTop(); wireSize();''')
rep('''  if (!pas.text && !wantSrc) { resumeShow(); mkHomeSync(); }   /* sin enlace: «Continuar donde te quedaste» y «Mis notas y marcadores» */''',
    '''  if (!pas.text && !wantSrc) { resumeShow(); mkHomeSync(); stHomeSync(); }   /* sin enlace: «Continuar donde te quedaste», «Mis notas y marcadores» y «Mis estudios» */
  if (/^#estudio=/.test(location.hash)) stFromHash();  /* un estudio compartido */''')

# ---------- consejos ----------
rep("""  id: '2026-11-30.6', fecha: '30 de noviembre de 2026',
  consejos: [
    ['Nuevo: notas y marcadores.', ' En Lectura, toca el número de un versículo; en Estudio, el marcador junto a su cita. Elige un color o escribe una nota; todo queda en «Mis notas y marcadores» (menú ⋮).'],
    ['Guarda una copia:', ' tus notas se guardan solo en este dispositivo. En «Mis notas y marcadores», «Guardar copia» te permite pasarlas a otro teléfono.'],
    ['Para volver arriba:', ' en textos largos, al subir aparece por unos segundos una flecha abajo a la derecha. Tócala y llegas al principio de la página.']
  ]""", """  id: '2026-11-30.7', fecha: '30 de noviembre de 2026',
  consejos: [
    ['Nuevo: estudios.', ' Reúne pasajes en orden, con un título y tus notas, para una clase, un sermón o un estudio bíblico: menú ⋮ → «Mis estudios».'],
    ['Agrega pasajes mientras estudias:', ' «Agregar a un estudio» está en el menú ⋮ (el pasaje que ves) y en la hoja de cada versículo.'],
    ['Compártelo con un enlace:', ' quien lo abre ve los pasajes con tus notas. Al recorrerlos, la barra de arriba de la lista pasa al anterior o al siguiente.']
  ]""")

open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
