"""v97 (d): confirmar en rojo; la cita al final del pasaje sin guion; «Quitar de Memorizar» con cesto y pregunta; en el
panel de configuración del versículo, la versión (Reina-Valera 1909 o Español Sencillo) y el estado del pasaje (Nuevo,
Aprendiendo, En repaso, Memorizado, En pausa). El estado sale del avance de los repasos (b, n, f); solo «En pausa» se
guarda aparte (pa), así que los datos de antes no cambian."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)
TR = '<svg class="tri" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4.5 7h15"/><path d="M9.5 7V4.5h5V7"/><path d="M6.5 7l1 12.5h9l1-12.5"/><path d="M10.5 11v5M13.5 11v5"/></svg>'

# 1. confirmar borrar/eliminar: en rojo
rep('.mzl-q .btn.mzl-yes { background: var(--ink); border-color: var(--ink); color: var(--surface); }',
    '.mzl-q .btn.mzl-yes { background: var(--danger); border-color: var(--danger); color: var(--surface); }   /* confirmar borrar: rojo */')
rep('.std-del.sure { background: var(--ink); border-color: var(--ink); color: var(--surface); }',
    '.std-del.sure { background: var(--danger); border-color: var(--danger); color: var(--surface); }')

# 2. la cita al final, sin guion
rep("const ct = el('span', 'mz-ct', '— ');", "const ct = el('span', 'mz-ct');")

# 3. Quitar de Memorizar: con cesto, y pregunta antes
rep('<div class="mz-row mz-del" id="mzDelR" hidden><button class="btn" type="button" id="mzDel">Quitar de mis versículos</button></div>',
    '<div class="mz-del" id="mzDelR" hidden><div class="mz-row"><button class="btn mz-delb" type="button" id="mzDel">' + TR + '<span>Quitar de Memorizar</span></button></div>'
    '<div class="mzl-q" id="mzDelQ" role="alertdialog" hidden><span class="mzl-qt" id="mzDelQt"></span><span class="mzl-qb"><button class="btn" type="button" id="mzDelNo">Cancelar</button><button class="btn mzl-yes" type="button" id="mzDelOk">Quitar</button></span></div></div>')
rep('.mz-opts .mz-del { margin-top: 18px; padding-top: 12px; border-top: 1px solid var(--grid); }',
    '.mz-opts .mz-del { margin-top: 18px; padding-top: 12px; border-top: 1px solid var(--grid); }\n'
    '.mz-opts .mz-del .btn.mz-delb { gap: 8px; border-color: var(--danger); color: var(--danger); background: var(--danger-bg); }\n'
    '.mz-opts .mz-del .btn.mz-delb .tri { flex: none; }\n'
    '#mzDelQ { margin: 10px 0 0; }\n#mzDelQ[hidden], .mz-row[hidden] { display: none; }')
rep("""  $('mzDel').addEventListener('click', () => {
    const it = mz.it; if (!it || !mzLoad().includes(it)) return;
    $('mzX').click();""", """  const delQ = (on) => { $('mzDelQ').hidden = !on; $('mzDel').parentNode.hidden = on; };
  $('mzDel').addEventListener('click', () => {
    const it = mz.it; if (!it || !mzLoad().includes(it)) return;
    $('mzDelQt').textContent = '¿Quitar ' + mzLabel(it) + ' de Memorizar? Se pierde lo que llevas de él.';
    delQ(true); $('mzDelOk').focus({ preventScroll: true });
    try { $('mzDelQ').scrollIntoView({ block: 'center' }); } catch (_) { /* sin desplazar */ }   /* que no quede detrás de «Iniciar» */
  });
  $('mzDelNo').addEventListener('click', () => { delQ(false); $('mzDel').focus(); });
  $('mzDelQ').addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); $('mzDelNo').click(); } });
  $('mzDelOk').addEventListener('click', () => {
    delQ(false);
    const it = mz.it; if (!it || !mzLoad().includes(it)) return;
    $('mzX').click();""")
rep("toast('Se quitó ' + mzLabel(it) + ' de tus versículos de memoria.');", "toast('Se quitó ' + mzLabel(it) + ' de Memorizar.');")
rep("  $('mzDelR').hidden = !mzLoad().includes(it);\n}",
    "  $('mzDelR').hidden = !mzLoad().includes(it);\n"
    "  if ($('mzDelR').hidden) { $('mzDelQ').hidden = true; $('mzDel').parentNode.hidden = false; }\n"
    "  mzVerSync(); mzStSync();\n}")
rep("mzEdClose(); $('mzOpts').hidden = true; mz.cite = mzCiteGet();",
    "mzEdClose(); $('mzOpts').hidden = true; mz.cite = mzCiteGet(); $('mzDelQ').hidden = true; $('mzDel').parentNode.hidden = false;")

# 4. la versión y el estado, en el panel de configuración
rep("""      <h3 class="std-h">Texto</h3>
      <label class="mz-chk">""", """      <h3 class="std-h">Versión</h3>
      <div class="seg mz-vseg" id="mzVerSeg" role="group" aria-label="Versión que se memoriza">
        <button type="button" data-k="rv" aria-pressed="false">Reina-Valera 1909</button>
        <button type="button" data-k="bes" aria-pressed="false">Español Sencillo</button>
      </div>
      <div id="mzStW" hidden>
        <h3 class="std-h">Estado</h3>
        <div class="mz-sts" id="mzSts" role="group" aria-label="Estado del pasaje">
          <button type="button" data-s="nuevo" aria-pressed="false">Nuevo</button>
          <button type="button" data-s="apr" aria-pressed="false">Aprendiendo</button>
          <button type="button" data-s="rep" aria-pressed="false">En repaso</button>
          <button type="button" data-s="mem" aria-pressed="false">Memorizado</button>
          <button type="button" data-s="pausa" aria-pressed="false">En pausa</button>
        </div>
        <p class="mz-sth" id="mzStH" aria-live="polite"></p>
      </div>
      <h3 class="std-h">Texto</h3>
      <label class="mz-chk">""")
rep('.mz-opts .mz-pm { border-radius: 8px; height: 42px; }',
    '.mz-opts .mz-pm { border-radius: 8px; height: 42px; }\n'
    '.mz-opts .mz-vseg { display: grid; margin-top: 4px; }\n'
    '.mz-opts .mz-vseg button { height: auto; min-height: 38px; padding: 5px 6px; line-height: 1.2; }\n'
    '.mz-sts { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 4px; }\n'
    '.mz-sts button { height: 36px; padding: 0 13px; border: 1px solid var(--axis); border-radius: 999px; background: var(--surface); color: var(--ink); font: 600 14px/1 var(--font-body); cursor: pointer; }\n'
    '.mz-sts button[aria-pressed="true"] { background: var(--ink); border-color: var(--ink); color: var(--surface); }\n'
    '.mz-sts button:focus-visible { outline: 2px solid var(--focus); outline-offset: 2px; }\n'
    '.mz-sth { margin: 8px 2px 0; color: var(--ink-2); font-size: 13px; line-height: 1.4; }\n'
    '.mz-sth .linkbtn { font-size: 13px; }\n'
    '/* el estado, en la fila de la lista */\n'
    '.mz-st { display: inline-block; padding: 0 7px; border-radius: 999px; color: var(--ink); font-size: 12px; font-weight: 600; line-height: 18px; vertical-align: 1px; }\n'
    '.mz-st-nuevo { background: var(--mk-azul); }\n.mz-st-apr { background: var(--mk-amarillo); }\n.mz-st-rep { background: var(--mk-morado); }\n'
    '.mz-st-mem { background: var(--mk-verde); }\n.mz-st-pausa { background: var(--grid); color: var(--ink-2); }')

# el estado: sale del avance (b: la caja del repaso; n: las veces que salió bien; f: el último día que falló). «En pausa» (pa)
rep("const mzDue = (it, t = mzToday()) => it.d <= t;",
    "const mzDue = (it, t = mzToday()) => !it.pa && it.d <= t;   /* en pausa: no se repasa */\n"
    "/* el estado del pasaje: sale de cómo van sus repasos (nada nuevo que guardar); solo «En pausa» se guarda (pa) */\n"
    "const MZ_REP = 3, MZ_ST = { nuevo: 'Nuevo', apr: 'Aprendiendo', rep: 'En repaso', mem: 'Memorizado', pausa: 'En pausa' };\n"
    "const mzStage = (it) => (it.pa ? 'pausa' : it.b >= MZ_SABE ? 'mem' : it.b >= MZ_REP ? 'rep' : it.b || it.n || it.f >= 0 ? 'apr' : 'nuevo');")
rep("...(g ? { g, gt: Math.max(0, Math.floor(+o.gt) || 0) } : {}), ...(nt ? { nt } : {}), ...(u ? { u } : {}) };",
    "...(g ? { g, gt: Math.max(0, Math.floor(+o.gt) || 0) } : {}), ...(nt ? { nt } : {}), ...(u ? { u } : {}), ...(o.pa ? { pa: 1 } : {}) };   /* pa: en pausa */")
rep("""function mzStatus(it, t = mzToday()) {
  const sabe = it.b >= MZ_SABE ? 'De memoria ✓ · ' : '';
  if (!mzDue(it, t)) return sabe + 'Próximo repaso: ' + mzWhen(it.d);
  return sabe + (it.n ? 'Para repasar hoy' : 'Nuevo · para practicar hoy');
}""", """function mzDueTxt(it, t = mzToday()) {                 /* cuándo toca (en pausa, nada) */
  if (it.pa) return '';
  if (!mzDue(it, t)) return 'Próximo repaso: ' + mzWhen(it.d);
  return mzStage(it) === 'nuevo' ? 'para practicar hoy' : 'para repasar hoy';
}
function mzStatus(it, t = mzToday()) { return [MZ_ST[mzStage(it)], mzDueTxt(it, t)].filter(Boolean).join(' · '); }
const MZ_STH = {
  nuevo: 'Todavía no lo has practicado.',
  apr: 'Lo practicas seguido (cada día o dos) hasta que te salga bien.',
  rep: 'Ya te sale: se repasa cada 4 a 15 días.',
  mem: 'Lo sabes de memoria: se repasa muy de vez en cuando (cada 30 a 120 días).',
  pausa: 'No aparece en «Repasar los de hoy» y no se pierde lo que llevas. Elige otro estado para retomarlo.'
};
function mzStageSet(it, s) {                            /* elegirlo a mano: el avance se acomoda a ese estado */
  const t = mzToday(), was = mzStage(it);
  if (s === was) return false;
  if (s === 'pausa') { it.pa = 1; return true; }
  delete it.pa;
  if (s === mzStage(it)) return true;                  /* retomarlo, como iba */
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
  const s = mzStage(it), h = $('mzStH');
  for (const b of $('mzSts').querySelectorAll('button')) b.setAttribute('aria-pressed', String(b.dataset.s === s));
  h.textContent = (note ? note + ' ' : '') + MZ_STH[s] + (s !== 'pausa' ? ' ' + (mzDue(it) ? 'Le toca hoy.' : 'Próximo repaso: ' + mzWhen(it.d) + '.') : '');
}
function mzVerSync() {
  const it = mz.it; if (!it) return;
  for (const b of $('mzVerSeg').querySelectorAll('button')) b.setAttribute('aria-pressed', String(b.dataset.k === it.k));
}
function mzVerSet(k, from) {                            /* memorizarlo en otra versión (se queda con lo que lleva, su grupo y su nota) */
  const it = mz.it; if (!it || it.k === k || !VERS[k]) return;
  const o = { step: 'leer', queue: mz.queue, keep: mzKeepFrom(from) }, had = mzFind(it.v, it.x, k);
  if (had) { o.msg = 'Ya tenías ' + mzLabel(had) + ' en la ' + VERS[k].short + ': este es.'; mzOpen(had, o); mzFocus(false); return; }
  const mine = mzLoad().includes(it);
  it.k = k; if (mine) mzStore();
  o.msg = 'Ahora se memoriza en la ' + VERS[k].name + '.' + (it.c ? ' Sigue con el texto que escribiste.' : '');
  mzOpen(it, o); mzFocus(false);
  if (mine && $('mzList').open) mzListRender();
}""")

# los eventos del estado y la versión (junto a los del grupo y la nota)
rep("  const gIn = $('mzG'), nIn = $('mzNt');                 /* en la configuración del versículo: su grupo y su nota */",
    """  $('mzVerSeg').addEventListener('click', (e) => { const b = e.target.closest('button[data-k]'); if (b) mzVerSet(b.dataset.k, b); });
  $('mzSts').addEventListener('click', (e) => {
    const b = e.target.closest('button[data-s]'), it = mz.it; if (!b || !it || !mzLoad().includes(it)) return;
    const old = { b: it.b, n: it.n, r: it.r, f: it.f, d: it.d, pa: it.pa };
    if (!mzStageSet(it, b.dataset.s)) return;
    mzStore(); mzMeta(); mzStSync();
    if ($('mzList').open) mzListRender();
    const u = el('button', 'linkbtn', 'Deshacer'); u.type = 'button';
    u.addEventListener('click', () => {
      Object.assign(it, old); if (!old.pa) delete it.pa;
      mzStore(); mzMeta(); mzStSync(); if ($('mzList').open) mzListRender();
      const s0 = $('mzSts').querySelector('[aria-pressed="true"]'); if (s0) s0.focus();
    });
    $('mzStH').append(' ', u);
  });
  const gIn = $('mzG'), nIn = $('mzNt');                 /* en la configuración del versículo: su grupo y su nota */""")

# la fila de la lista: el estado, como una etiqueta
rep("  const m = el('span', 'stl-m' + (mzDue(it, t) ? ' mzl-hoy' : ''), mzVer(it) + ' · ' + mzStatus(it, t));",
    "  const sg = mzStage(it), dt = mzDueTxt(it, t), m = el('span', 'stl-m' + (mzDue(it, t) ? ' mzl-hoy' : ''), mzVer(it) + ' · ');\n"
    "  m.append(el('span', 'mz-st mz-st-' + sg, MZ_ST[sg])); if (dt) m.append(' · ' + dt);")
rep("return (it.b >= MZ_SABE ? '¡Ya lo sabes de memoria! ' : '') + 'Próximo repaso: ' + mzWhen(it.d) + '.';",
    "return (it.b === MZ_SABE ? '¡Ya está memorizado! ' : '') + 'Próximo repaso: ' + mzWhen(it.d) + '.';")

# los consejos de la versión
rep("""    ['Menú ⋮ en tus listas:', ' en Mis estudios y en Memorizar, cada estudio, versículo o grupo tiene un ⋮ con Editar, Compartir y Borrar (pregunta antes, y se puede deshacer).'],
    ['Mis estudios y Memorizar:', ' vacíos, muestran un botón para empezar («Nuevo estudio», «Nuevo pasaje a memorizar»); con uno o más, el + está arriba, junto a la ×. Al agregar pasajes buscando por palabras, marca los que quieras y toca «Agregar».']""",
    """    ['Estado de cada pasaje:', ' en Memorizar, cada pasaje está Nuevo, Aprendiendo, En repaso, Memorizado o En pausa. Avanza solo con tus repasos, y en su configuración (el engrane) puedes cambiarlo; En pausa lo saca de los repasos de hoy sin perder nada.'],
    ['Versión del pasaje:', ' en la configuración de un pasaje de Memorizar, elige Reina-Valera 1909 o Español Sencillo; conserva lo que llevas.']""")

open(out, 'w', encoding='utf-8').write(s)
print('ok')
