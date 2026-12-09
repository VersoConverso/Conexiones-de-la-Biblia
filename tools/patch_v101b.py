"""v101 (sin subir número): en un estudio, un mismo título puede tener varias citas, cada una con su nota.
Se guardan igual que antes (una lista de pasajes); el que sigue a otro con el mismo título lleva g: 1. Los estudios y los
enlaces de antes se ven igual; un enlace nuevo abierto en una versión anterior muestra cada cita aparte."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)

# ---------- datos: g = 1, «con el título de arriba» ----------
rep("""   quien lo compartió llega como otro estudio. Al recorrer sus pasajes, una barra arriba de la lista dice cuál es
   («2 de 5») y pasa al anterior o al siguiente. */""",
"""   quien lo compartió llega como otro estudio. Al recorrer sus pasajes, una barra arriba de la lista dice cuál es
   («2 de 5») y pasa al anterior o al siguiente.
   Un título puede tener varias citas, cada una con su nota: siguen siendo una sola lista de pasajes, y el que va con el
   título del de arriba lleva g: 1 (sin título propio). Así los estudios y los enlaces de antes se ven igual, y una versión
   anterior de la página que abra un enlace nuevo muestra cada cita aparte. */""")
rep("""  const it = [];
  for (const p of Array.isArray(x.it) ? x.it : []) {
    const a = Array.isArray(p) ? p : [p && p.v, p && p.x, p && p.n, p && p.q];
    const v = Math.floor(+a[0]), w = Math.floor(+a[1] || 0);
    if (!(v >= 0 && w >= 0 && v + w < TOTAL) || it.some((q) => q.v === v && q.x === w)) continue;
    it.push({ v, x: w, n: typeof a[2] === 'string' ? a[2].slice(0, ST_MAXN) : '', q: typeof a[3] === 'string' ? a[3].replace(/\\s+/g, ' ').trim().slice(0, ST_MAXQ) : '' });
    if (it.length >= ST_MAXP) break;
  }""",
"""  const it = []; let g0 = 0;                            /* g0: dónde empieza el título de ahora */
  for (const p of Array.isArray(x.it) ? x.it : []) {
    const a = Array.isArray(p) ? p : [p && p.v, p && p.x, p && p.n, p && p.q, p && p.g];
    const v = Math.floor(+a[0]), w = Math.floor(+a[1] || 0), g = +a[4] === 1 && it.length > 0;
    if (!(v >= 0 && w >= 0 && v + w < TOTAL)) continue;
    if (g && it.slice(g0).some((q) => q.v === v && q.x === w)) continue;   /* no se repite con el mismo título */
    if (!g) g0 = it.length;
    const o = { v, x: w, n: typeof a[2] === 'string' ? a[2].slice(0, ST_MAXN) : '', q: !g && typeof a[3] === 'string' ? a[3].replace(/\\s+/g, ' ').trim().slice(0, ST_MAXQ) : '' };
    if (g) o.g = 1;
    it.push(o);
    if (it.length >= ST_MAXP) break;
  }""")
rep("""const stGet = (id) => stLoad().find((x) => x.id === id) || null;""",
"""const stGet = (id) => stLoad().find((x) => x.id === id) || null;
/* los títulos de un estudio: [desde, hasta) en su lista de pasajes; y la lista por títulos ({ q, ps }) y de vuelta */
function stGroups(it) { const out = []; it.forEach((p, k) => { if (!p.g || !out.length) out.push([k, k + 1]); else out[out.length - 1][1] = k + 1; }); return out; }
function stGrp(it) { const G = []; for (const p of it) { if (!p.g || !G.length) G.push({ q: p.q || '', ps: [p] }); else G[G.length - 1].ps.push(p); } return G; }
function stFlat(G) {
  const it = [];
  for (const g of G) g.ps.forEach((p, j) => { if (j) { p.g = 1; p.q = ''; } else { delete p.g; p.q = g.q; } it.push(p); });
  return it;
}""")
rep("""it: x.it.map((p) => (p.q ? [p.v, p.x, p.n || '', p.q] : p.n ? [p.v, p.x, p.n] : [p.v, p.x])) }));""",
"""it: x.it.map((p) => (p.g ? [p.v, p.x, p.n || '', '', 1] : p.q ? [p.v, p.x, p.n || '', p.q] : p.n ? [p.v, p.x, p.n] : [p.v, p.x])) }));""")
rep("""/* el enlace lleva todo el estudio: { v: 1, id, t, ti, de, it: [[v, x, nota]] } en JSON y base64 (para URL) */""",
"""/* el enlace lleva todo el estudio: { v: 1, id, t, ti, de, it: [[v, x, nota, título, 1 si va con el título de arriba]] } en JSON y base64 (para URL) */""")

# ---------- ver el estudio: el título arriba de sus citas ----------
rep("""  x.it.forEach((p, k) => {
    const li = el('li', 'std-it'), a = el('a', 'std-ref'), lab = stLabel(p.v, p.x);
    a.href = hashFor(p.v, p.x); a.dataset.k = String(k);
    a.setAttribute('aria-label', 'Pasaje ' + (k + 1) + ': ' + lab);
    a.append(el('span', 'std-n', String(k + 1)), stLabEl(lab));
    a.insertAdjacentHTML('beforeend', '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 5l7 7-7 7"/></svg>');
    li.append(a);
    if (p.q && p.q.trim()) li.append(el('p', 'std-q', p.q.trim()));   /* el título o la pregunta del pasaje */
    if (vstate === 'ready') { const t = el('p', 'std-tx'); t.append(stTextNodes(p.v, p.x, 12)); if (t.textContent) li.append(t); }
    if (p.n.trim()) { const nt = el('p', 'std-nt', p.n.trim()); nt.dataset.k = String(k); nt.title = 'Toca para editarla'; li.append(nt); }
    ol.append(li);
  });
}""",
"""  for (const [k0, k1] of stGroups(x.it)) {               /* cada título, arriba de sus citas (cada una con su texto y su nota) */
    const li = el('li', 'std-it' + (k1 - k0 > 1 ? ' std-grp' : '')), q = (x.it[k0].q || '').trim();
    if (q) li.append(el('p', 'std-q', q));
    for (let k = k0; k < k1; k++) {
      const p = x.it[k], c = el('div', 'std-c'), a = el('a', 'std-ref'), lab = stLabel(p.v, p.x);
      a.href = hashFor(p.v, p.x); a.dataset.k = String(k);
      a.setAttribute('aria-label', 'Pasaje ' + (k + 1) + ': ' + lab);
      a.append(el('span', 'std-n', String(k + 1)), stLabEl(lab));
      a.insertAdjacentHTML('beforeend', '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 5l7 7-7 7"/></svg>');
      c.append(a);
      if (vstate === 'ready') { const t = el('p', 'std-tx'); t.append(stTextNodes(p.v, p.x, 12)); if (t.textContent) c.append(t); }
      if (p.n.trim()) { const nt = el('p', 'std-nt', p.n.trim()); nt.dataset.k = String(k); nt.title = 'Toca para editarla'; c.append(nt); }
      li.append(c);
    }
    ol.append(li);
  }
}""")
rep("""  const li = btn.closest('li'), key = p.v + ':' + p.x, old = li.querySelector('.std-ptx');""",
"""  const li = btn.closest('.std-ec'), key = p.v + ':' + p.x, old = li.querySelector('.std-ptx');""")

# ---------- editar: el título, sus citas (cada una con su nota) y «Otra cita con este título» ----------
rep("""  x.it.forEach((p, k) => {
    const li = el('li', 'std-ei'), h = el('div', 'std-eh'), lab = stLabel(p.v, p.x);
    const cit = el('button', 'std-cit'); cit.type = 'button'; cit.dataset.k = String(k);
    cit.title = 'Ver el texto del pasaje'; cit.setAttribute('aria-label', 'Ver el texto de ' + lab);
    cit.setAttribute('aria-expanded', String(stOpenTx.has(p.v + ':' + p.x)));
    cit.append(el('span', 'std-cn', lab)); cit.insertAdjacentHTML('beforeend', '<svg class="std-chv" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6 9l6 6 6-6"/></svg>');
    h.append(el('span', 'std-n', String(k + 1)), cit);
    for (const [a, sym, name, off] of [['up', ST_UP, 'Subir', k === 0], ['dn', ST_DN, 'Bajar', k === x.it.length - 1], ['rm', TRASH_SVG, 'Quitar', false]]) {
      const b = el('button', 'std-ib'); b.innerHTML = sym; b.type = 'button'; b.dataset.a = a; b.dataset.k = String(k); b.disabled = off;
      b.title = name; b.setAttribute('aria-label', name + ' ' + lab); h.append(b);
    }
    const qi = el('input', 'std-qin'); qi.type = 'text'; qi.dataset.k = String(k); qi.maxLength = ST_MAXQ; qi.value = p.q || '';
    qi.placeholder = 'Título o pregunta (opcional)'; qi.setAttribute('aria-label', 'Título o pregunta de ' + lab); qi.autocomplete = 'off'; qi.enterKeyHint = 'next';
    const ta = el('textarea', 'std-nin'); ta.rows = 2; ta.dataset.k = String(k); ta.maxLength = ST_MAXN; ta.value = p.n;
    ta.placeholder = 'Nota (opcional)'; ta.setAttribute('aria-label', 'Nota de ' + lab);
    li.append(h);
    if (stOpenTx.has(p.v + ':' + p.x) && vstate === 'ready') li.append(stTxNode(p));   /* sigue abierto al volver a dibujar la lista */
    li.append(qi, ta); ol.append(li);
  });""",
"""  const G = stGroups(x.it);
  if (stMore && (stMore.g || !x.it.includes(stMore))) stMore = null;
  G.forEach(([k0, k1], gi) => {
    const li = el('li', 'std-ei' + (k1 - k0 > 1 ? ' std-grp' : '')), many = k1 - k0 > 1, hp = x.it[k0], qh = el('div', 'std-qh');
    const qi = el('input', 'std-qin'); qi.type = 'text'; qi.dataset.k = String(k0); qi.maxLength = ST_MAXQ; qi.value = hp.q || '';
    qi.placeholder = 'Título o pregunta (opcional)'; qi.autocomplete = 'off'; qi.enterKeyHint = 'next';
    qi.setAttribute('aria-label', 'Título o pregunta de ' + (many ? 'estas citas' : stLabel(hp.v, hp.x)));
    qh.append(qi);
    if (many) for (const [a, sym, name, off] of [['gup', ST_UP, 'Subir el título con sus citas', gi === 0], ['gdn', ST_DN, 'Bajar el título con sus citas', gi === G.length - 1]]) {
      const b = el('button', 'std-ib'); b.innerHTML = sym; b.type = 'button'; b.dataset.a = a; b.dataset.k = String(k0); b.disabled = off;
      b.title = name; b.setAttribute('aria-label', name); qh.append(b);
    }
    li.append(qh);
    for (let k = k0; k < k1; k++) {
      const p = x.it[k], c = el('div', 'std-ec'), h = el('div', 'std-eh'), lab = stLabel(p.v, p.x);
      c.dataset.k = String(k);
      const cit = el('button', 'std-cit'); cit.type = 'button'; cit.dataset.k = String(k);
      cit.title = 'Ver el texto del pasaje'; cit.setAttribute('aria-label', 'Ver el texto de ' + lab);
      cit.setAttribute('aria-expanded', String(stOpenTx.has(p.v + ':' + p.x)));
      cit.append(el('span', 'std-cn', lab)); cit.insertAdjacentHTML('beforeend', '<svg class="std-chv" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6 9l6 6 6-6"/></svg>');
      h.append(el('span', 'std-n', String(k + 1)), cit);
      /* sola, la cita sube o baja con su título; con otras, se mueve entre ellas y, desde la orilla, sale y queda aparte */
      for (const [a, sym, name, off] of [['up', ST_UP, 'Subir', !many && gi === 0], ['dn', ST_DN, 'Bajar', !many && gi === G.length - 1], ['rm', TRASH_SVG, 'Quitar', false]]) {
        const b = el('button', 'std-ib'); b.innerHTML = sym; b.type = 'button'; b.dataset.a = a; b.dataset.k = String(k); b.disabled = off;
        const nm = many && ((a === 'up' && k === k0) || (a === 'dn' && k === k1 - 1)) ? name + ' (sale de este título)' : name;
        b.title = nm; b.setAttribute('aria-label', nm + ' ' + lab); h.append(b);
      }
      const ta = el('textarea', 'std-nin'); ta.rows = 2; ta.dataset.k = String(k); ta.maxLength = ST_MAXN; ta.value = p.n;
      ta.placeholder = 'Nota (opcional)'; ta.setAttribute('aria-label', 'Nota de ' + lab);
      c.append(h);
      if (stOpenTx.has(p.v + ':' + p.x) && vstate === 'ready') c.append(stTxNode(p));   /* sigue abierto al volver a dibujar la lista */
      c.append(ta); li.append(c);
    }
    const mb = el('button', 'std-more'); mb.type = 'button'; mb.dataset.k = String(k0);
    mb.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 5v14M5 12h14"/></svg>';
    mb.append(el('span', null, 'Otra cita con este título')); mb.setAttribute('aria-expanded', String(stMore === hp));
    if (x.it.length >= ST_MAXP) mb.disabled = true;
    li.append(mb);
    if (stMore === hp) li.append(...stMoreForm());
    ol.append(li);
  });""")
rep("""function stAddItems(x, items) {                         /* sin repetir; devuelve cuántos se agregaron */""",
"""/* «Otra cita con este título»: el cuadro (con el libro a la izquierda) y su aviso */
function stMoreForm() {
  const f = el('form', 'std-add std-addg'), inp = el('input', 'std-gin'), b = el('button', 'btn', 'Agregar'), m = el('p', 'std-msg std-gmsg');
  f.autocomplete = 'off'; inp.placeholder = 'Otra cita: Juan 14:1-3'; inp.spellcheck = false; inp.enterKeyHint = 'done';
  inp.setAttribute('aria-label', 'Otra cita con este título (por ejemplo, Juan 14:1-3)'); b.type = 'submit'; m.setAttribute('role', 'status');
  f.append(inp, b); bkField(inp, { chap: true });
  return [f, m];
}
function stAddTo(x, k0, items) {                         /* después de la última cita de ese título; devuelve las que se agregaron */
  let k1 = k0 + 1; while (k1 < x.it.length && x.it[k1].g) k1++;
  const out = [];
  for (const q of items) {
    if (x.it.length >= ST_MAXP) break;
    if (x.it.slice(k0, k1).some((p) => p.v === q.v && p.x === q.x)) continue;
    const p = { v: q.v, x: q.x, n: '', q: '', g: 1 }; x.it.splice(k1++, 0, p); out.push(p);
  }
  if (out.length) stTouch(x);
  return out;
}
function stAddItems(x, items) {                         /* sin repetir; devuelve cuántos se agregaron */""")
rep("""let ST = null, stCur = null, stCtx = '', stEditing = false, stSaveT = 0, stDelT = 0, stPickItems = null, stUndo = null, stCover = null;""",
"""let ST = null, stCur = null, stCtx = '', stEditing = false, stSaveT = 0, stDelT = 0, stPickItems = null, stUndo = null, stCover = null, stMore = null;   /* stMore: el título con el cuadro «Otra cita» abierto */""")
rep("""  stCur = x; stEditing = !!edit; stUndo = null; stOpenTx.clear();""",
"""  stCur = x; stEditing = !!edit; stUndo = null; stMore = null; stOpenTx.clear();""")

# ---------- compartir y copiar: el título una vez, arriba de sus citas ----------
rep("""  x.it.forEach((p, k) => out.push((k + 1) + '. ' + stLabel(p.v, p.x) + (p.q && p.q.trim() ? ' · ' + p.q.trim() : '') + (p.n.trim() ? ' — ' + p.n.trim() : '')));""",
"""  for (const [k0, k1] of stGroups(x.it)) {
    const q = (x.it[k0].q || '').trim(), many = k1 - k0 > 1;
    if (many && q) out.push(q + ':');
    for (let k = k0; k < k1; k++) { const p = x.it[k]; out.push((many ? '   ' : '') + (k + 1) + '. ' + stLabel(p.v, p.x) + (!many && q ? ' · ' + q : '') + (p.n.trim() ? ' — ' + p.n.trim() : '')); }
  }""")
rep("""  x.it.forEach((p, k) => {
    out.push('', (k + 1) + '. ' + stLabel(p.v, p.x) + ' (' + verShort() + ')' + (p.q && p.q.trim() ? ' · ' + p.q.trim() : ''));
    const t = stTextPlain(p.v, p.x, 80); if (t) out.push(t);
    if (p.n.trim()) out.push('Nota: ' + p.n.trim());
  });""",
"""  for (const [k0, k1] of stGroups(x.it)) {
    const q = (x.it[k0].q || '').trim(), many = k1 - k0 > 1;
    if (many && q) out.push('', q.toUpperCase());
    for (let k = k0; k < k1; k++) {
      const p = x.it[k];
      out.push('', (k + 1) + '. ' + stLabel(p.v, p.x) + ' (' + verShort() + ')' + (!many && q ? ' · ' + q : ''));
      const t = stTextPlain(p.v, p.x, 80); if (t) out.push(t);
      if (p.n.trim()) out.push('Nota: ' + p.n.trim());
    }
  }""")

# ---------- editar: mover, quitar, separar, deshacer y «Otra cita» ----------
rep("""  $('stEdOl').addEventListener('click', (e) => { const c = e.target.closest && e.target.closest('.std-cit'); if (c) stTxToggle(c); });""",
"""  $('stEdOl').addEventListener('click', (e) => { const c = e.target.closest && e.target.closest('.std-cit'); if (c) stTxToggle(c); });
  $('stEdOl').addEventListener('click', (e) => {         /* «Otra cita con este título»: abre o cierra su cuadro */
    const b = e.target.closest && e.target.closest('.std-more'); if (!b || b.disabled || !stCur) return;
    const hp = stCur.it[+b.dataset.k]; if (!hp) return;
    stMore = stMore === hp ? null : hp; stRenderEdit();
    const f = stMore && $('stEdOl').querySelector('.std-gin');
    if (f) { try { f.focus({ preventScroll: true }); f.closest('form').scrollIntoView({ block: 'nearest' }); } catch (_) { /* sin foco */ } }
    else { const nb = $('stEdOl').querySelector('.std-more[data-k="' + b.dataset.k + '"]'); if (nb) nb.focus(); }
  });
  $('stEdOl').addEventListener('keydown', (e) => {       /* Esc en ese cuadro: solo lo cierra */
    if (e.key !== 'Escape' || !e.target.classList || !e.target.classList.contains('std-gin')) return;
    e.preventDefault(); e.stopPropagation();
    const k = stMore && stCur ? stCur.it.indexOf(stMore) : -1; stMore = null; stRenderEdit();
    const nb = $('stEdOl').querySelector('.std-more[data-k="' + k + '"]'); if (nb) nb.focus();
  });
  $('stEdOl').addEventListener('submit', (e) => {
    const f = e.target.closest && e.target.closest('.std-addg'); if (!f || !stCur) return;
    e.preventDefault();
    const inp = f.querySelector('.std-gin'), m = f.nextElementSibling, t = inp.value.trim(), k0 = stCur.it.indexOf(stMore);
    if (!t || k0 < 0) return;
    const r = parsePassages(t);
    if (!r.blocks.length) { m.textContent = r.errors.join(' ') || 'Escribe un pasaje; por ejemplo, «Juan 14:1-3».'; m.classList.add('err'); return; }
    const add = stAddTo(stCur, k0, r.blocks.map((b) => ({ v: b.v0, x: b.v1 - b.v0 })));
    if (!add.length) { m.classList.add('err'); m.textContent = stCur.it.length >= ST_MAXP ? 'Un estudio puede tener hasta ' + ST_MAXP + ' pasajes.' : 'Ya está con este título.'; return; }
    const msg = $('stAddMsg');
    stUndo = null; stMore = null;
    msg.classList.toggle('err', r.errors.length > 0);
    msg.textContent = 'Se agregó ' + add.map((p) => stLabel(p.v, p.x)).join('; ') + ' con este título.' + (r.errors.length ? ' ' + r.errors.join(' ') : '');
    stRenderEdit();
    const ta = $('stEdOl').querySelector('.std-nin[data-k="' + stCur.it.indexOf(add[0]) + '"]');   /* a escribir su nota */
    if (ta) { try { ta.focus({ preventScroll: true }); ta.scrollIntoView({ block: 'center' }); } catch (_) { /* sin foco */ } }
  });""")
rep("""  $('stEdOl').addEventListener('click', (e) => {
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
  });""",
"""  $('stEdOl').addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('.std-ib'); if (!b || b.disabled || !stCur) return;
    const k = +b.dataset.k, a = b.dataset.a, msg = $('stAddMsg'), p = stCur.it[k];
    if (!p) return;
    const before = stCur.it.map((y) => [y, Object.assign({}, y)]);   /* para «Deshacer» (las notas que se escriban después se quedan) */
    const G = stGrp(stCur.it), gi = G.findIndex((g) => g.ps.includes(p)), g = G[gi], j = g.ps.indexOf(p), lab = stLabel(p.v, p.x);
    let sep = false, focus = p;
    if (a === 'rm') {
      g.ps.splice(j, 1); if (!g.ps.length) G.splice(gi, 1);
      focus = g.ps[Math.min(j, g.ps.length - 1)] || (G[Math.min(gi, G.length - 1)] || { ps: [] }).ps[0];
    } else if (a === 'gup' || a === 'gdn' || g.ps.length === 1) {   /* el título con sus citas (o la cita sola) */
      const t = gi + (a === 'up' || a === 'gup' ? -1 : 1); if (t < 0 || t >= G.length) return;
      [G[gi], G[t]] = [G[t], G[gi]];
    } else {                                             /* entre las citas del mismo título; desde la orilla, queda aparte */
      const t = j + (a === 'up' ? -1 : 1);
      if (t >= 0 && t < g.ps.length) [g.ps[j], g.ps[t]] = [g.ps[t], g.ps[j]];
      else { g.ps.splice(j, 1); G.splice(a === 'up' ? gi : gi + 1, 0, { q: '', ps: [p] }); sep = true; }
    }
    stCur.it = stFlat(G);
    msg.classList.remove('err'); msg.textContent = ''; stUndo = null;
    if (a === 'rm' || sep) {
      stUndo = { its: before, rm: a === 'rm' };
      msg.textContent = a === 'rm' ? 'Se quitó ' + lab + '.' : lab + ' quedó aparte, sin título.';
      const u = el('button', 'std-undo', 'Deshacer'); u.type = 'button'; u.id = 'stUndo'; msg.append(u);
    }
    stTouch(stCur); stRenderEdit();
    const fk = focus ? stCur.it.indexOf(focus) : -1;
    const nb = fk < 0 ? null : $('stEdOl').querySelector('.std-ib[data-a="' + a + '"][data-k="' + fk + '"]:not(:disabled)') || $('stEdOl').querySelector('.std-ib[data-k="' + fk + '"]:not(:disabled)');
    if (nb) nb.focus(); else $('stAddIn').focus();
  });
  $('stAddMsg').addEventListener('click', (e) => {
    if (!e.target.closest || !e.target.closest('#stUndo') || !stUndo || !stCur) return;
    const rm = stUndo.rm;
    stCur.it = stUndo.its.map(([o, old]) => { const n = o.n; Object.assign(o, old); o.n = n; if (!old.g) delete o.g; return o; }); stUndo = null;
    stTouch(stCur); stRenderEdit(); $('stAddMsg').textContent = rm ? 'Se volvió a poner.' : 'Volvió a su título.';
  });""")

rep("""    $('stEditBox').addEventListener('input', (e) => { if (e.target.id === 'stAddIn' || !stCur) return;""",
"""    $('stEditBox').addEventListener('input', (e) => { if (e.target.id === 'stAddIn' || e.target.classList.contains('std-gin') || !stCur) return;""")

rep("""  window.addEventListener('resize', () => { if ($('stDlg').open && stEditing) for (const c of $('stEdOl').querySelectorAll('.std-cn')) stCitFit(c); });""",
"""  window.addEventListener('resize', () => { if ($('stDlg').open && stEditing) for (const c of $('stEdOl').querySelectorAll('.std-cn')) stCitFit(c); });
  if (window.ResizeObserver) {                            /* también si cambia el ancho de la lista (por ejemplo, al aparecer la barra de desplazamiento) */
    let w0 = 0;
    new ResizeObserver((es) => {
      const w = Math.round(es[0].contentRect.width); if (w === w0) return;
      const had = w0; w0 = w;
      if (had && w && $('stDlg').open && stEditing) for (const c of $('stEdOl').querySelectorAll('.std-cn')) stCitFit(c);
    }).observe($('stEdOl'));
  }""")

rep("""fits = () => span.scrollWidth <= span.clientWidth + 0.5;""",
"""fits = () => {
    if (span.scrollWidth > span.clientWidth) return false;
    const r = document.createRange(); r.selectNodeContents(span);   /* con fracciones de píxel: el ancho exacto del texto */
    return r.getBoundingClientRect().width <= span.getBoundingClientRect().width + 0.05;
  };""")

# ---------- estilos ----------
rep(""".src-body .std-q { margin: 6px 0 0 36px; font-weight: 600; font-size: calc(15.5px * var(--fsr)); line-height: 1.35; overflow-wrap: anywhere; }""",
""".src-body .std-q { margin: 0 0 8px; font-weight: 700; font-size: calc(16px * var(--fsr)); line-height: 1.35; overflow-wrap: anywhere; }   /* el título, arriba de sus citas */
.std-c + .std-c { margin-top: 14px; }
.std-qh { display: flex; align-items: center; gap: 6px; }
.std .std-qh .std-qin { flex: 1 1 auto; min-width: 0; margin-top: 0; }
.std-ec { margin-top: 6px; }
.std-grp .std-ec + .std-ec { margin-top: 10px; padding-top: 8px; border-top: 1px dashed var(--axis); }   /* varias citas con el mismo título */
.std-more { display: inline-flex; align-items: center; gap: 6px; height: 36px; margin-top: 8px; padding: 0 10px; border: 1px dashed var(--axis); border-radius: 8px; background: none; color: var(--ink); font: 600 14px/1 var(--font-body); cursor: pointer; }
.std-more:hover { background: var(--grid); }
.std-more:disabled { opacity: 0.4; cursor: default; }
.std-more[aria-expanded="true"] { display: none; }
.std-more svg { flex: none; width: 16px; height: 16px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; }
.std-more:focus-visible { outline: 2px solid var(--focus); outline-offset: 1px; }
.std .std-addg { margin-top: 8px; }""")

# ---------- novedades (misma versión 101) ----------
rep("""    ['Agregar pasaje(s):', ' en Memorizar, los que agregas se ven en «Agregados», cada uno con su nota y un cesto para quitarlo; «Listo», abajo, para salir.'],""",
"""    ['Varias citas con un título:', ' en «Editar el estudio», toca «Otra cita con este título» para poner más pasajes bajo el mismo título, cada uno con su nota.'],""")
open(out, 'w', encoding='utf-8').write(s); print('ok')
