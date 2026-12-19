/* ---------- la pantalla «Pegar texto» (Grupo de Memorizar y Temas) ----------
   Un solo cuadro para los dos: 1) se pega el mensaje; 2) «Revisar» lo analiza (pegar-grupo.js / pegar-estudio.js) y muestra lo que
   entendió, editable: el nombre, los pasajes con su nota (y, en Temas, los títulos); se puede quitar lo que sobre; 3) «Crear». */
let pgMode = 'g', pgRes = null, pgBusy = false;
const PG_HINT = {
  g: 'Pega un mensaje con varios versículos (por ejemplo, el de la semana). Se entiende el nombre del grupo, cada cita con su texto y su nota, con o sin formato de WhatsApp.',
  t: 'Pega un bosquejo: el nombre del tema, los subtítulos y, en cada uno, sus citas con la nota. Los números de los subtítulos se quitan (la app los numera sola).'
};
function pgShow(step) { $('pgS1').hidden = step !== 1; $('pgS2').hidden = step !== 2; }
function pgOpen(mode, keep) {
  pgMode = mode; pgRes = null;
  $('pgTitle').textContent = mode === 'g' ? 'Pegar texto para un grupo' : 'Pegar un bosquejo';
  $('pgHint').textContent = PG_HINT[mode]; $('pgMsg1').textContent = ''; $('pgMsg1').classList.remove('err');
  if (!keep) $('pgTx').value = '';
  pgShow(1); stDlgShow($('pgDlg'));
  try { $('pgTx').focus(); } catch (_) { /* sin foco */ }
}
function pgClose() { stDlgHide($('pgDlg')); }
function pgMsg(n, t, err) { const m = $(n); m.textContent = t || ''; m.classList.toggle('err', !!err); }
const pgDel = (label) => { const b = el('button', 'mzgd-del'); b.type = 'button'; b.innerHTML = TRASH_SVG; b.setAttribute('aria-label', 'Quitar ' + label); b.title = 'Quitar'; return b; };
function pgNote(tag, value, label) {
  const n = document.createElement(tag); n.className = 'mzgd-n'; n.placeholder = 'Nota (si quieres), ej. Jóvenes'; n.setAttribute('aria-label', 'Nota de ' + label);
  if (tag === 'input') { n.type = 'text'; n.maxLength = MZ_NMAX; n.enterKeyHint = 'done'; } else { n.rows = Math.min(6, Math.max(2, (value || '').split('\n').length + Math.floor((value || '').length / 45))); n.maxLength = ST_MAXN; }
  n.autocomplete = 'off'; n.value = value || ''; return n;
}
/* la vista previa */
function pgRender() {
  const box = $('pgRows'); box.replaceChildren();
  const r = pgRes;
  if (pgMode === 'g') {
    $('pgNameLb').textContent = 'Nombre del grupo'; $('pgName').value = r.name; $('pgName').maxLength = MZ_GMAX;
    $('pgRowsH').textContent = 'Pasajes (' + r.items.length + ')'; $('pgOk').textContent = 'Crear el grupo';
    $('pgNote2').textContent = r.nameAuto ? 'El mensaje no traía nombre: puedes cambiarlo.' : '';
    for (const it of r.items) {
      const row = el('div', 'mzgd-row'); row._it = it;
      const m = el('div', 'pg-main'), lab = it.label;
      m.append(el('span', 'pg-c', lab), el('span', 'pg-v', it.c ? 'Texto propio' : VERS[it.k].short));
      if (it.c) m.append(el('span', 'pg-tx', it.c));
      m.append(pgNote('input', it.nt, lab));
      row.append(m, pgDel(lab)); box.append(row);
    }
  } else {
    $('pgNameLb').textContent = 'Nombre del tema'; $('pgName').value = r.ti; $('pgName').maxLength = 120;
    $('pgRowsH').textContent = 'Títulos y citas'; $('pgOk').textContent = 'Crear el tema';
    $('pgNote2').textContent = r.ti ? '' : 'El texto no traía nombre: escríbelo si quieres.';
    if (r.de) { const d = pgNote('textarea', r.de, 'la descripción'); d.id = 'pgDe'; d.placeholder = 'Descripción'; box.append(d); }
    for (const g of r.G) {
      const sec = el('div', 'pg-tt'); sec._g = g;
      const hd = el('div', 'mzgd-row'), q = document.createElement('input'); q.type = 'text'; q.className = 'pg-q'; q.maxLength = ST_MAXQ; q.value = g.q;
      q.placeholder = 'Título (opcional)'; q.setAttribute('aria-label', 'Título'); q.autocomplete = 'off';
      hd.append(q, pgDel('el título y sus citas')); sec.append(hd);
      for (const p of g.ps) {
        const row = el('div', 'mzgd-row'); row._p = p;
        const m = el('div', 'pg-main'); m.append(el('span', 'pg-c', p.label), pgNote('textarea', p.n, p.label));
        row.append(m, pgDel(p.label)); sec.append(row);
      }
      box.append(sec);
    }
  }
  pgMsg('pgMsg2', r.notes && r.notes.length ? r.notes.join(' ') : '');
}
async function pgReview() {
  if (pgBusy) return;
  const t = $('pgTx').value;
  if (!t.trim()) return pgMsg('pgMsg1', 'Pega primero el texto.', true);
  pgBusy = true; pgMsg('pgMsg1', 'Revisando…');
  try {
    if (pgMode === 'g') {
      const r = pasteParse(t);
      if (!r.items.length) return pgMsg('pgMsg1', 'No encontré ningún pasaje con capítulo y versículo (por ejemplo, Juan 3:16). Revisa el texto.', true);
      await pasteResolve(r.items);
      pgRes = { name: r.g ? pasteName(r.g) : pasteName(''), nameAuto: !r.g, items: r.items, notes: [] };
    } else {
      const r = studyParse(t);
      if (!r.G.length) return pgMsg('pgMsg1', 'No encontré ninguna cita con capítulo y versículo (por ejemplo, Juan 3:16). Revisa el texto.', true);
      pgRes = { ti: r.ti, de: r.de, G: r.G, notes: r.skip };
    }
    pgMsg('pgMsg1', ''); pgRender(); pgShow(2);
    try { $('pgName').focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
  } finally { pgBusy = false; }
}
function pgCreate() {
  const box = $('pgRows');
  if (pgMode === 'g') {
    const its = [...box.querySelectorAll('.mzgd-row')].map((row) => { const it = row._it; it.nt = mzTxt(row.querySelector('.mzgd-n').value, MZ_NMAX); return it; });
    if (!its.length) return pgMsg('pgMsg2', 'No queda ningún pasaje. Vuelve a «Editar el texto».', true);
    const name = mzTxt($('pgName').value, MZ_GMAX) || pasteName('');
    mz.undo = null;
    const r = pasteSave(name, its);
    if (!r.n) return pgMsg('pgMsg2', r.msg, true);
    pgClose(); stDlgHide($('mzGDlg')); $('mzPlus').setAttribute('aria-expanded', 'false');
    mzShutSet(name, false); mzListOpen(); mzListRender(); mzListMsg(r.msg); mzLoadMiss(); mzGFocus(name, '.mzg-t');
  } else {
    const G = [...box.querySelectorAll('.pg-tt')].map((sec) => ({
      q: sec.querySelector('.pg-q').value.replace(/\s+/g, ' ').trim(),
      ps: [...sec.querySelectorAll('.mzgd-row')].filter((r) => r._p).map((r) => ({ v: r._p.v, x: r._p.x, n: r.querySelector('.mzgd-n').value.trim() }))
    })).filter((g) => g.ps.length);
    if (!G.length) return pgMsg('pgMsg2', 'No queda ninguna cita. Vuelve a «Editar el texto».', true);
    const de = $('pgDe') ? $('pgDe').value.trim() : '';
    const x = studySave({ ti: $('pgName').value, de, G });
    if (!x) return pgMsg('pgMsg2', 'No se pudo crear el tema.', true);
    pgClose();
    stListRender(); if (!$('stList').open) stDlgShow($('stList'));
    stOpen(x, false);
  }
}
(function wirePegar() {
  const d = $('pgDlg');
  $('pgX').addEventListener('click', () => { if (!$('pgS2').hidden) pgShow(1); else pgClose(); });   /* ← desde la vista previa vuelve al texto */
  d.addEventListener('cancel', (e) => { e.preventDefault(); $('pgX').click(); });
  $('pgGo').addEventListener('click', pgReview);
  $('pgClr').addEventListener('click', () => { $('pgTx').value = ''; pgMsg('pgMsg1', ''); $('pgTx').focus(); });
  $('pgBack').addEventListener('click', () => pgShow(1));
  $('pgS2').addEventListener('submit', (e) => { e.preventDefault(); pgCreate(); });
  $('pgRows').addEventListener('click', (e) => {
    const x = e.target.closest && e.target.closest('.mzgd-del'); if (!x) return;
    const row = x.closest('.mzgd-row'), sec = row.parentNode.classList.contains('pg-tt') ? row.parentNode : null;
    if (sec && row === sec.firstElementChild) sec.remove(); else { row.remove(); if (sec && sec.children.length === 1) sec.remove(); }   /* sin citas, el título se va también */    /* en Temas, el cesto del título quita el título con sus citas */
    const left = pgMode === 'g' ? $('pgRows').querySelectorAll('.mzgd-row').length : $('pgRows').querySelectorAll('.mzgd-row').length - $('pgRows').querySelectorAll('.pg-tt').length;
    if (pgMode === 'g') $('pgRowsH').textContent = 'Pasajes (' + left + ')';
  });
  $('pgRows').addEventListener('keydown', (e) => {                                  /* Intro en una nota: a la siguiente */
    if (e.key !== 'Enter' || !e.target.matches || !e.target.matches('input.mzgd-n')) return;
    e.preventDefault();
    const all = [...$('pgRows').querySelectorAll('input.mzgd-n')], i = all.indexOf(e.target);
    if (all[i + 1]) all[i + 1].focus(); else $('pgOk').focus();
  });
  $('mzGDPaste').addEventListener('click', () => pgOpen('g'));
})();
