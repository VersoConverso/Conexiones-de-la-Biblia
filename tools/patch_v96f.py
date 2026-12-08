"""v96 (f): en las listas de Mis estudios y de Memorizar (versículos y grupos), un solo botón ⋮ por fila en lugar de
compartir y editar: Editar, Compartir y Borrar. Borrar pregunta antes (debajo de la fila, «Cancelar» / «Borrar») y
después ofrece «Deshacer»."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)

# ---------- CSS ----------
rep('.stl-sh:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }',
    '.stl-sh:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }\n'
    '/* el ⋮ de cada fila (Mis estudios y Memorizar) y su menú, fijo junto al botón */\n'
    '.row-mb { flex: none; display: grid; place-items: center; width: 40px; height: 40px; padding: 0; border: 0; border-radius: 8px; background: none; color: var(--ink-2); cursor: pointer; }\n'
    '.mzl-list > li > .row-mb { margin-top: 7px; }\n'
    '.mzg-h .row-mb { margin-top: 0; }\n'
    '.row-mb:hover, .row-mb[aria-expanded="true"] { background: var(--grid); color: var(--ink); }\n'
    '.row-mb:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }\n'
    '.row-mb svg { width: 20px; height: 20px; }\n'
    '#rowMenu { position: fixed; top: 0; left: 0; right: auto; z-index: 90; min-width: 180px; }\n'
    '#rowMenu button { height: 44px; font-size: 15px; }\n'
    '#rowMenu .rm-del { color: #c62828; }\n'
    ':root[data-theme="dark"] #rowMenu .rm-del { color: #ff8a80; }\n'
    '@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) #rowMenu .rm-del { color: #ff8a80; } }\n'
    '.src-body .stl-list > li.mzl-ask { flex-wrap: wrap; }\n'
    '.stl-list > li.mzl-ask > .mzl-q { margin: 0 0 10px; }')

# ---------- JS: el menú ----------
rep('const holdLink = (fn) => async () => {',
"""/* ---------- el ⋮ de cada fila: Editar, Compartir y Borrar ----------
   Un solo menú, que se pone dentro de la ventana del botón (para quedar encima de ella) y fijo junto a él: abajo y a la
   derecha si cabe; si no, arriba. Borrar no borra todavía: abre la pregunta debajo de la fila. */
const ROW_DOTS = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle fill="currentColor" cx="12" cy="5.5" r="1.8"/><circle fill="currentColor" cx="12" cy="12" r="1.8"/><circle fill="currentColor" cx="12" cy="18.5" r="1.8"/></svg>';
const ROW_IC = {
  edit: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 20l4.2-1 10-10-3.2-3.2-10 10z"/><path d="M13.6 6.2l3.2 3.2"/></svg>',
  share: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="18" cy="5.5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="18.5" r="2.5"/><path d="M8.2 10.8l7.6-4.1M8.2 13.2l7.6 4.1"/></svg>',
  del: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4.5 7h15"/><path d="M9.5 7V4.5h5V7"/><path d="M6.5 7l1 12.5h9l1-12.5"/><path d="M10.5 11v5M13.5 11v5"/></svg>'
};
let rowMenuBtn = null, rowMenuT = 0;
function rowMenuClose(back) {
  const m = document.getElementById('rowMenu'); if (!m || m.hidden) return;
  m.hidden = true; m.textContent = '';
  if (rowMenuBtn) { rowMenuBtn.setAttribute('aria-expanded', 'false'); if (back) try { rowMenuBtn.focus({ preventScroll: true }); } catch (_) { /* sin foco */ } }
  rowMenuBtn = null;
}
function rowMenuBtnMake(label, items) {                  /* items: () => [[texto, ícono, función, borrar?, enlace?], …] */
  const b = el('button', 'row-mb'); b.type = 'button'; b.innerHTML = ROW_DOTS;
  b.setAttribute('aria-haspopup', 'menu'); b.setAttribute('aria-expanded', 'false');
  b.setAttribute('aria-label', 'Opciones de ' + label); b.title = 'Más opciones';
  b.addEventListener('click', (e) => { e.stopPropagation(); if (rowMenuBtn === b) { rowMenuClose(); return; } rowMenuOpen(b, items(), e.detail === 0); });
  return b;
}
function rowMenuOpen(b, items, kb) {
  rowMenuClose();
  let m = document.getElementById('rowMenu');
  if (!m) {
    m = el('div', 'menu-pop'); m.id = 'rowMenu'; m.setAttribute('role', 'menu'); m.hidden = true;
    m.addEventListener('keydown', (e) => {
      const bs = [...m.querySelectorAll('button')], i = bs.indexOf(document.activeElement);
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); bs[(i + (e.key === 'ArrowDown' ? 1 : bs.length - 1)) % bs.length].focus(); }
      else if (e.key === 'Tab') rowMenuClose();
    });
    window.addEventListener('keydown', (e) => {          /* Esc, con el menú abierto: cierra solo el menú (no la ventana) */
      if (e.key !== 'Escape' || m.hidden) return;
      e.preventDefault(); e.stopPropagation(); rowMenuClose(true);
    }, true);
    window.addEventListener('resize', () => rowMenuClose());
    document.addEventListener('scroll', () => { if (performance.now() - rowMenuT > 350) rowMenuClose(); }, true);   /* al desplazar la lista, se cierra (no se queda suelto); no por el desplazamiento que venía de antes */
    MENUS.push(['rowMenu', () => rowMenuClose()]);     /* tocar fuera lo cierra (y ese toque no hace nada más) */
  }
  (b.closest('dialog') || document.body).append(m);    /* dentro de la ventana, para quedar encima de ella */
  m.setAttribute('aria-label', b.getAttribute('aria-label'));
  for (const [t, ic, fn, del, hold] of items) {
    const it = el('button', del ? 'rm-del' : ''); it.type = 'button'; it.setAttribute('role', 'menuitem');
    if (hold) it.hold = holdLink(hold);                  /* Compartir: con pulsación larga, solo el enlace */
    it.innerHTML = ic; it.append(el('span', '', t));
    it.addEventListener('click', (e) => { e.stopPropagation(); rowMenuClose(); fn(); });
    m.append(it);
  }
  m.hidden = false; rowMenuBtn = b; rowMenuT = performance.now(); b.setAttribute('aria-expanded', 'true');
  const r = b.getBoundingClientRect(), mw = m.offsetWidth, mh = m.offsetHeight, vw = innerWidth, vh = (window.visualViewport ? visualViewport.height : innerHeight);
  const bar = document.getElementById('tabbar'), bt = bar && bar.getBoundingClientRect().top < vh && b.closest('dialog') && !b.closest('dialog').contains(bar) ? Math.min(vh, bar.getBoundingClientRect().top) : vh;
  const left = Math.max(8, Math.min(r.right - mw, vw - mw - 8));
  let top = r.bottom + 4;
  if (top + mh > bt - 8) top = Math.max(8, r.top - mh - 4);   /* no cabe abajo: arriba del botón */
  m.style.left = left + 'px'; m.style.top = top + 'px';
  if (kb) m.querySelector('button').focus();
}
/* Borrar: la pregunta, debajo de la fila (como al borrar un grupo) */
function rowAsk(li, q, yes, focusBack) {
  const ul = li.parentNode; if (!ul) return;
  for (const x of ul.querySelectorAll('.mzl-q.row-q')) { x.parentNode.classList.remove('mzl-ask'); x.remove(); }
  const box = el('div', 'mzl-q row-q'), bs = el('span', 'mzl-qb'), no = el('button', 'btn', 'Cancelar'), ok = el('button', 'btn mzl-yes', 'Borrar');
  no.type = ok.type = 'button'; box.setAttribute('role', 'alertdialog'); box.setAttribute('aria-label', q);
  bs.append(no, ok); box.append(el('span', 'mzl-qt', q), bs);
  const host = li;
  host.classList.add('mzl-ask'); host.append(box);
  no.addEventListener('click', () => { host.classList.remove('mzl-ask'); box.remove(); if (focusBack) focusBack(); });
  ok.addEventListener('click', () => { box.remove(); host.classList.remove('mzl-ask'); yes(); });
  box.addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); no.click(); } });
  try { ok.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
  box.scrollIntoView({ block: 'nearest' });
}
const holdLink = (fn) => async () => {""")

# ---------- Mis estudios ----------
rep("""    if (x.it.length) {                                  /* compartirlo (el mensaje con su enlace) sin abrirlo */
      const sh = el('button', 'stl-sh'); sh.type = 'button'; sh.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="18" cy="5.5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="18.5" r="2.5"/><path d="M8.2 10.8l7.6-4.1M8.2 13.2l7.6 4.1"/></svg>';
      sh.setAttribute('aria-label', 'Compartir «' + stTitle(x) + '»'); sh.title = 'Compartir';
      sh.addEventListener('click', () => stShare(x, $('stLSt')));
      sh.hold = holdLink(() => stLinkOf(x));
      li.append(sh);
    }
    const ed = el('button', 'stl-sh stl-ed'); ed.type = 'button'; ed.dataset.id = x.id;   /* editarlo, sin pasar por la vista */
    ed.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 20l4.2-1 10-10-3.2-3.2-10 10z"/><path d="M13.6 6.2l3.2 3.2"/></svg>';
    ed.setAttribute('aria-label', 'Editar «' + stTitle(x) + '»'); ed.title = 'Editar';
    li.append(ed);""", """    li.append(rowMenuBtnMake('«' + stTitle(x) + '»', () => {   /* el ⋮: Editar, Compartir (si tiene pasajes) y Borrar */
      const its = [['Editar', ROW_IC.edit, () => stOpen(x, true)]];
      if (x.it.length) its.push(['Compartir', ROW_IC.share, () => stShare(x, $('stLSt')), false, () => stLinkOf(x)]);
      its.push(['Borrar', ROW_IC.del, () => rowAsk(li, '¿Borrar «' + stTitle(x) + '»?', () => stRowDel(x), () => li.querySelector('.row-mb').focus()), true]);
      return its;
    }));""")
rep("""function stListOpen() {""", """function stRowDel(x) {                                 /* borrarlo desde la lista, con «Deshacer» */
  const name = stTitle(x); stRemove(x.id); stListRender();
  const m = $('stLSt'), u = el('button', 'linkbtn', 'Deshacer');
  m.textContent = 'Se borró «' + name + '». '; u.type = 'button'; m.append(u);
  u.addEventListener('click', () => {
    if (!stGet(x.id)) { ST = stLoad(); ST.push(x); stStore(); stBarSync(); }
    stListRender(); m.textContent = 'Se volvió a poner «' + name + '».';
  });
  try { u.focus({ preventScroll: true }); } catch (_) { /* sin foco */ }
}
function stListOpen() {""")

# ---------- Memorizar: cada versículo ----------
rep("""  const sh = el('button', 'mzl-x mzl-sh'); sh.type = 'button'; sh.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="18" cy="5.5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="18.5" r="2.5"/><path d="M8.2 10.8l7.6-4.1M8.2 13.2l7.6 4.1"/></svg>';
  sh.setAttribute('aria-label', 'Compartir ' + lab); sh.title = 'Compartir';
  sh.addEventListener('click', () => mzShare(it));
  sh.hold = holdLink(() => mzLinkOf(it));
  const ed = el('button', 'mzl-x mzl-ed'); ed.type = 'button'; ed.innerHTML = MZ_GI.edit;
  ed.setAttribute('aria-label', 'Editar ' + lab); ed.title = 'Editar';
  ed.addEventListener('click', () => { mzOpen(it); mzFocus(false); });   /* su configuración: grupo, nota, texto y quitarlo */
  li.append(b, sh, ed);""", """  li.append(b, rowMenuBtnMake(lab, () => [           /* el ⋮: Editar, Compartir y Borrar */
    ['Editar', ROW_IC.edit, () => { mzOpen(it); mzFocus(false); }],   /* su configuración: grupo, nota y texto */
    ['Compartir', ROW_IC.share, () => mzShare(it), false, () => mzLinkOf(it)],
    ['Borrar', ROW_IC.del, () => rowAsk(li, '¿Quitar ' + lab + ' de tus versículos de memoria? Se pierde lo que llevas de él.', () => mzRemove(it), () => li.querySelector('.row-mb').focus()), true]
  ]));""")

# ---------- Memorizar: cada grupo ----------
rep("""  const sh = el('button', 'mzl-x mzg-sh'), ed = el('button', 'mzl-x mzg-ed');
  sh.type = 'button'; sh.innerHTML = MZ_GI.share; sh.setAttribute('aria-label', 'Compartir «' + G.g + '»'); sh.title = 'Compartir el grupo';
  ed.type = 'button'; ed.innerHTML = MZ_GI.edit; ed.setAttribute('aria-label', 'Editar «' + G.g + '»'); ed.title = 'Editar el grupo';
  sh.addEventListener('click', () => mzGShare(G.g));
  sh.hold = holdLink(() => mzGLink(G.g));
  ed.addEventListener('click', () => window.mzGEOpen && window.mzGEOpen(G.g));
  h.append(tb, sh, ed); li.append(h);""", """  h.append(tb, rowMenuBtnMake('«' + G.g + '»', () => [   /* el ⋮: Editar, Compartir y Borrar */
    ['Editar', ROW_IC.edit, () => window.mzGEOpen && window.mzGEOpen(G.g)],
    ['Compartir', ROW_IC.share, () => mzGShare(G.g), false, () => mzGLink(G.g)],
    ['Borrar', ROW_IC.del, () => rowAsk(li, '¿Borrar «' + G.g + '» y ' + (n === 1 ? 'su versículo' : 'sus ' + n + ' versículos') + '? Se pierde lo que llevas de ' + (n === 1 ? 'él.' : 'cada uno.'), () => mzGDelete(G.g), () => li.querySelector('.row-mb').focus()), true]
  ]));
  li.append(h);""")

# ---------- novedades ----------
rep("    ['Ayudas:', ' los textos de ayuda (Mis estudios, Memorizar, Apariencia y el interlineal) van en un recuadro con una × para cerrarlo. Si quieres verlos otra vez, en Mis ajustes: «Volver a mostrar las ayudas».'],",
    "    ['Menú ⋮ en tus listas:', ' en Mis estudios y en Memorizar, cada estudio, versículo o grupo tiene un ⋮ con Editar, Compartir y Borrar (pregunta antes, y se puede deshacer).'],")
open(out, 'w', encoding='utf-8').write(s)
print('ok')
