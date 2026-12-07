r"""v58: junto a «Griego», el «+» agrega (abre la hoja) y dos botones aparte muestran u ocultan ahí mismo, debajo del
versículo (como las palabras originales), en qué estudios está y tu nota; el listón ya no está. En la hoja, «Escuchar»
con su ícono también en pantallas angostas y los nombres de los botones en dos renglones si no caben. En «Editar el
estudio», «Eliminar estudio» a la izquierda y «Listo» a la derecha."""
import os
W = '..'
s = open(f'{W}/index.v57_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

ST_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="5" y="3.5" width="14" height="17" rx="2"/><path d="M9 8.5h6M9 12h6M9 15.5h3.5"/></svg>'
NT_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 20l4.2-1 10-10-3.2-3.2-10 10z"/><path d="M13.6 6.2l3.2 3.2"/></svg>'

# ================= la hoja: «Escuchar» con su ícono; nombres en dos renglones si no caben =================
rep('''.rds-i span { max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }''',
    '''.rds-i span { max-width: 100%; text-align: center; overflow-wrap: break-word; }   /* si no cabe, en dos renglones («Leer / capítulo») */''')
rep('''.rds-acts .btn { height: 44px; display: flex; align-items: center; justify-content: center; gap: 7px; padding: 0 8px; border-radius: 10px; font-weight: 600; }
.rds-acts .btn[hidden] { display: none; }
.rds-acts .rds-go { background: var(--ink); border-color: var(--ink); color: var(--surface); }
@media (max-width: 380px) { .rds-acts .btn { padding: 0 6px; } #rdsListen svg { display: none; } }   /* «Escuchar desde aquí» en un renglón */
.rds-acts .rds-go:hover { background: var(--ink); opacity: 0.88; }
''', '')

# ================= «Editar el estudio»: Eliminar a la izquierda, Listo a la derecha =================
rep('''        <button class="btn pri" type="button" id="stDone">Listo</button>
        <button class="btn std-del" type="button" id="stDel">Eliminar estudio</button>''',
    '''        <button class="btn std-del" type="button" id="stDel">Eliminar estudio</button>
        <button class="btn pri" type="button" id="stDone">Listo</button>''')

# ================= el renglón del versículo que se estudia =================
rep('''.lv-mk .mk-pl { stroke-width: 2; }
.lv-mk .mk-rb { display: none; width: 16px; height: 16px; fill: var(--ink-2); stroke: var(--ink-2); }
.lv-head.mk-has .lv-mk .mk-rb, .lv-pin.mk-has .lv-mk .mk-rb { display: block; }''',
'''.lv-mk .mk-pl { stroke-width: 2; }
.lv-ic { flex: none; display: inline-flex; align-items: center; gap: 2px; }   /* «+», estudios y nota */
.lv-tg { flex: none; display: inline-flex; align-items: center; justify-content: center; min-width: 30px; height: 26px; padding: 0 5px; border: 0; border-radius: 6px; background: none; color: var(--ink-2); cursor: pointer; }
.lv-tg[hidden] { display: none; }
@media (hover: hover) { .lv-tg:hover { background: var(--grid); color: var(--ink); } }
.lv-tg[aria-expanded="true"] { background: var(--ink); color: var(--surface); }
.lv-tg svg { flex: none; width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linejoin: round; stroke-linecap: round; }
/* lo que muestran, debajo del versículo (como las palabras originales) */
.lv-ntp, .lv-stp { max-width: 860px; padding: 10px 0 12px; border-bottom: 1px solid var(--grid); }
.lv-ntp .lv-note { margin: 0; }
.lv-ntp .lv-nt { display: block; overflow: visible; }
.lv-plab { margin: 0 0 6px; font: 600 calc(12px * var(--fsr))/1.3 var(--font-body); color: var(--ink-2); }
.lv-stp ul { display: grid; gap: 10px; margin: 0; padding: 0; list-style: none; }
.lv-sti { display: flex; flex-wrap: wrap; align-items: baseline; gap: 2px 8px; width: 100%; padding: 2px 0; border: 0; background: none; color: var(--ink); font: 600 calc(14px * var(--fsr))/1.35 var(--font-body); text-align: left; cursor: pointer; }
.lv-sti b { font-weight: 600; text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 3px; }
.lv-sti span { color: var(--ink-2); font-weight: 400; font-size: calc(13px * var(--fsr)); }
.lv-stn { display: block; width: 100%; margin: 4px 0 0; padding: 5px 10px; border: 0; border-left: 3px solid var(--axis); border-radius: 0 6px 6px 0; background: var(--grid); color: var(--ink); font: 400 calc(14px * var(--fsr))/1.45 var(--font-body); text-align: left; white-space: pre-wrap; overflow-wrap: anywhere; cursor: pointer; }''')
rep('''.lv-hl { display: flex; align-items: center; gap: 8px; min-width: 0; }''',
    '''.lv-hl { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 8px; min-width: 0; }''')

rep('''const MK_ICON = '<svg class="mk-pl" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 5.5v13M5.5 12h13"/></svg><svg class="mk-rb" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 3.5h11v17l-5.5-4-5.5 4z"/></svg>';''',
    '''const MK_ICON = '<svg class="mk-pl" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 5.5v13M5.5 12h13"/></svg>';
const LV_ST_ICON = \'''' + ST_SVG + '''\', LV_NT_ICON = \'''' + NT_SVG + '''\';
const lvStOpen = new Set(), lvNtOpen = new Set();       /* versículos con sus estudios o su nota a la vista (se conservan al redibujar) */''')

rep('''  const mk = el('button', 'lv-mk'); mk.type = 'button'; mk.dataset.v = String(v); mk.innerHTML = MK_ICON;
  mk.setAttribute('aria-label', 'Color, nota o estudio para ' + refText(v, 0)); mk.title = 'Color, nota o estudio';
  hl.append(el('span', 'lv-hr', refText(v, 0)), ob, mk);''',
'''  const mk = el('button', 'lv-mk'); mk.type = 'button'; mk.dataset.v = String(v); mk.innerHTML = MK_ICON;
  mk.setAttribute('aria-label', 'Agregar color, nota o estudio a ' + refText(v, 0)); mk.title = 'Agregar color, nota o estudio';
  const sb = el('button', 'lv-tg lv-sb'); sb.type = 'button'; sb.dataset.v = String(v); sb.innerHTML = LV_ST_ICON; sb.hidden = true;
  sb.setAttribute('aria-expanded', 'false'); sb.setAttribute('aria-label', 'En qué estudios está ' + refText(v, 0)); sb.title = 'En qué estudios está';
  const nb = el('button', 'lv-tg lv-nb'); nb.type = 'button'; nb.dataset.v = String(v); nb.innerHTML = LV_NT_ICON; nb.hidden = true;
  nb.setAttribute('aria-expanded', 'false'); nb.setAttribute('aria-label', 'Tu nota en ' + refText(v, 0)); nb.title = 'Tu nota';
  const ic = el('span', 'lv-ic'); ic.append(mk, sb, nb);
  hl.append(el('span', 'lv-hr', refText(v, 0)), ob, ic);''')

# pintar: los botones y lo que muestran (la nota ya no va dentro del encabezado)
rep('''  if (e.classList.contains('lv-head')) {
    const inSt = stCovers(v), has = !!n || inSt;       /* el listón: con nota o en un estudio (con solo color, no) */
    e.classList.toggle('mk-has', has);
    const p = e.previousElementSibling;
    if (p && p.classList.contains('lv-pin')) { if (tag) p.dataset.mk = tag; else delete p.dataset.mk; p.classList.toggle('mk-has', has); }
    const mb = e.querySelector('.lv-mk');
    if (mb) {
      const what = [];
      if (x && x.c) what.push('marcado en ' + mkName(x.c).toLowerCase());
      if (n) what.push('con nota');
      if (inSt) what.push('en un estudio');
      mb.setAttribute('aria-label', 'Color, nota o estudio para ' + refText(v, 0) + (what.length ? ' (' + what.join(', ') + ')' : ''));
    }
    let ne = e.querySelector(':scope > .lv-note');
    if (n) {
      if (!ne) { ne = el('button', 'lv-note'); ne.type = 'button'; ne.dataset.v = String(v); ne.append(el('span', 'lv-ni', '✎'), el('span', 'lv-nt')); e.append(ne); }
      if (ne.nextElementSibling) e.append(ne);            /* siempre al final (después de la BES, con «Las dos») */
      const nt = ne.querySelector('.lv-nt'); if (nt.textContent !== n) nt.textContent = n;
      ne.setAttribute('aria-label', 'Tu nota en ' + refText(v, 0) + ': ' + n);
    } else if (ne) ne.remove();
  } else''',
'''  if (e.classList.contains('lv-head')) {
    const inSt = stCovers(v), has = !!n || inSt;       /* con nota o en un estudio: sus botones junto al «+» */
    e.classList.toggle('mk-has', has);
    const p = e.previousElementSibling, pin = p && p.classList.contains('lv-pin') ? p : null, g = e.parentElement;
    if (pin) { if (tag) pin.dataset.mk = tag; else delete pin.dataset.mk; pin.classList.toggle('mk-has', has); }
    const mb = e.querySelector('.lv-mk');
    if (mb) mb.setAttribute('aria-label', 'Agregar color, nota o estudio a ' + refText(v, 0) + (x && x.c ? ' (marcado en ' + mkName(x.c).toLowerCase() + ')' : ''));
    const stOn = inSt && lvStOpen.has(v), ntOn = !!n && lvNtOpen.has(v);
    for (const [cls, show, on] of [['lv-sb', inSt, stOn], ['lv-nb', !!n, ntOn]]) {   /* también en la copia fija del encabezado */
      for (const b of [e.querySelector('.' + cls), pin ? pin.querySelector('.' + cls) : null]) {
        if (!b) continue;
        b.hidden = !show; b.setAttribute('aria-expanded', String(on));
      }
    }
    const sp = g ? g.querySelector(':scope > .lv-stp') : null;   /* en qué estudios está, debajo del versículo */
    if (stOn && g) { const q = lvStudyPanel(v); if (sp) sp.replaceWith(q); else lvPlace(g, q); }
    else if (sp) sp.remove();
    let np = g ? g.querySelector(':scope > .lv-ntp') : null;    /* la nota, debajo del versículo */
    if (ntOn && g) {
      if (!np) { np = lvNotePanel(v); lvPlace(g, np); }
      if (tag) np.dataset.mk = tag; else delete np.dataset.mk;
      const nt = np.querySelector('.lv-nt'); if (nt.textContent !== n) nt.textContent = n;
      np.querySelector('.lv-note').setAttribute('aria-label', 'Tu nota en ' + refText(v, 0) + ': ' + n + ' (toca para cambiarla)');
    } else if (np) np.remove();
  } else''')
rep('''function mkPaintV(v) {''', '''/* debajo del versículo que se estudia: su nota, sus estudios y después las palabras originales (que son largas) */
function lvPlace(g, p) {
  let at = g.querySelector(':scope > .lv-head');
  if (p.classList.contains('lv-stp')) { const q = g.querySelector(':scope > .lv-ntp'); if (q) at = q; }
  at.after(p);
}
function lvNotePanel(v) {
  const p = el('div', 'lv-ntp'), b = el('button', 'lv-note'); b.type = 'button'; b.dataset.v = String(v);
  b.append(el('span', 'lv-ni', '✎'), el('span', 'lv-nt'));
  p.append(b);
  return p;
}
function lvStudyPanel(v) {                              /* cada estudio: su título (lo abre), qué pasaje es y su nota (tocarla la cambia) */
  const p = el('div', 'lv-stp'), sts = stLoad().filter((x) => x.it.some((q) => v >= q.v && v <= q.v + q.x)), ul = el('ul');
  p.append(el('p', 'lv-plab', sts.length === 1 ? 'En tu estudio' : 'En tus estudios'));
  for (const x of sts) {
    const k = x.it.findIndex((q) => v >= q.v && v <= q.v + q.x), q = x.it[k], li = el('li'), b = el('button', 'lv-sti');
    b.type = 'button'; b.dataset.id = x.id; b.title = 'Abrir el estudio';
    b.append(el('b', null, stTitle(x)), el('span', null, 'Pasaje ' + fmt(k + 1) + ' de ' + fmt(x.it.length) + (q.v !== v || q.x ? ' · ' + stLabel(q.v, q.x) : '')));
    li.append(b);
    if (q.n && q.n.trim()) { const nb = el('button', 'lv-stn', q.n); nb.type = 'button'; nb.dataset.id = x.id; nb.dataset.k = String(k); nb.title = 'Toca para cambiar la nota'; li.append(nb); }
    ul.append(li);
  }
  p.append(ul);
  return p;
}
function lvToggle(b) {                                  /* estudios o nota: mostrar u ocultar ahí mismo */
  const v = +b.dataset.v, set = b.classList.contains('lv-sb') ? lvStOpen : lvNtOpen;
  if (set.has(v)) set.delete(v); else set.add(v);
  mkPaintV(v);
}
function mkPaintV(v) {''')
rep('''  if (!nx.c && !nx.n.trim()) delete m[v]; else m[v] = nx;
  mkSave(); mkPaintV(v); mkHomeSync();''',
    '''  if (patch.n != null && nx.n.trim() && !String(cur.n || '').trim()) lvNtOpen.add(v);   /* una nota nueva se ve debajo del versículo */
  if (!nx.c && !nx.n.trim()) delete m[v]; else m[v] = nx;
  mkSave(); mkPaintV(v); mkHomeSync();''')

# tocar: los botones nuevos y lo que muestran
rep('''  const mk = t.closest('.lv-mk, .lv-note'); if (mk) { mkSheetOpen(+mk.dataset.v, mk.classList.contains('lv-note')); return; }''',
    '''  const mk = t.closest('.lv-mk, .lv-note'); if (mk) { mkSheetOpen(+mk.dataset.v, mk.classList.contains('lv-note')); return; }
  const lt = t.closest('.lv-sb, .lv-nb'); if (lt) { lvToggle(lt); return; }
  const si = t.closest('.lv-sti, .lv-stn');
  if (si) { const x = stGet(si.dataset.id); if (x) { stOpen(x, false); if (si.classList.contains('lv-stn')) stEditFocus(+si.dataset.k); } return; }''')
rep('''    const hd = p.nextElementSibling, b = e.target.closest('.og-btn, .ls-tog, .lv-mk');
    const o = b && hd ? hd.querySelector(b.classList.contains('og-btn') ? '.og-btn' : b.classList.contains('lv-mk') ? '.lv-mk' : '.ls-tog') : null;
    if (o) { o.click(); if (!o.classList.contains('og-btn') || o.getAttribute('aria-expanded') !== 'true') return; }   /* «Hebreo»/«Griego»: sube a ver sus palabras */''',
    '''    const hd = p.nextElementSibling, b = e.target.closest('.og-btn, .ls-tog, .lv-mk, .lv-sb, .lv-nb');
    const cls = b ? ['og-btn', 'lv-mk', 'lv-sb', 'lv-nb', 'ls-tog'].find((c) => b.classList.contains(c)) : '';
    const o = cls && hd ? hd.querySelector('.' + cls) : null;
    if (o) {
      o.click();
      if (!/^(og-btn|lv-sb|lv-nb)$/.test(cls) || o.getAttribute('aria-expanded') !== 'true') return;
      const q = p.parentElement.querySelector(':scope > ' + (cls === 'og-btn' ? '.og' : cls === 'lv-sb' ? '.lv-stp' : '.lv-ntp'));   /* las palabras, los estudios o la nota: sube a verlos, debajo de la copia */
      if (q) { window.scrollTo({ top: Math.max(0, q.getBoundingClientRect().top + window.scrollY - RUNH - p.offsetHeight - 8), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); return; }
    }''')

rep('''  sec.querySelector(':scope > .lv-head').after(ogPanel(v));''',
    '''  (sec.querySelector(':scope > .lv-stp') || sec.querySelector(':scope > .lv-ntp') || sec.querySelector(':scope > .lv-head')).after(ogPanel(v));   /* después de la nota y los estudios */''')

# ================= consejos =================
rep("""  id: '2026-12-01.1', fecha: '1 de diciembre de 2026',
  consejos: [
    ['Nuevo: toca un versículo o una cita.', ' Se abre su hoja: «Ver sus conexiones», leer su capítulo, escuchar, copiar, compartir, color, nota y estudio.'],
    ['¿Quieres solo copiar?', ' En Estudio, mantén presionado un versículo o una cita y se copia con su texto, como antes.'],
    ['El menú ⋮, por secciones:', ' este pasaje, la vista y lo tuyo (notas, marcadores y estudios). «Reportar un error» quedó al final.']
  ]""", """  id: '2026-12-01.2', fecha: '1 de diciembre de 2026',
  consejos: [
    ['Nuevo: toca un versículo o una cita.', ' Se abre su hoja: «Ver sus conexiones», leer su capítulo, escuchar, copiar, compartir, color, nota y estudio.'],
    ['Tu nota y tus estudios, ahí mismo:', ' en Estudio, junto a «Griego», el lápiz muestra tu nota y el ícono de estudio, en cuáles está el versículo. El «+» agrega color, nota o estudio.'],
    ['¿Quieres solo copiar?', ' En Estudio, mantén presionado un versículo o una cita y se copia con su texto, como antes.']
  ]""")

open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
