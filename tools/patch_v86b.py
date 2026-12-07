r"""v86 (parte 2): en Memorizar, el botón + (Pasaje(s) / Grupo de pasajes); la pantalla de pasajes (escribir con los criterios de la búsqueda
principal, sin Strong, o elegir libro, capítulo y versículo); el selector también en cada cita de un grupo."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)
def cut(start, end, new):
    global s
    assert s.count(start) == 1, start[:80]
    i = s.index(start); j = s.index(end, i)
    s = s[:i] + new + s[j:]

# ---- la lista: se quitan «Agregar» y «Nuevo grupo»; entra el botón + con su menú ----
cut('    <form class="std-add" id="mzAddF" autocomplete="off">', '    <p class="std-msg" id="mzMsg"', '''    <div class="mz-plus">
      <button class="btn mz-plusb" type="button" id="mzPlus" aria-haspopup="menu" aria-expanded="false" aria-controls="mzPM" aria-label="Agregar" title="Agregar"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 5v14M5 12h14"/></svg></button>
      <div class="mz-pm" id="mzPM" role="menu" hidden>
        <button type="button" role="menuitem" data-k="p">Pasaje(s)</button>
        <button type="button" role="menuitem" data-k="g">Grupo de pasajes</button>
      </div>
    </div>
''')

# ---- la hoja de pasajes y el selector (después de la lista; antes de la hoja del grupo) ----
rep('<dialog class="src mzl mzgd" id="mzGDlg" aria-labelledby="mzGDTitle">', '''<dialog class="src mzl mzpd" id="mzPDlg" aria-labelledby="mzPDTitle">
  <div class="src-head">
    <h2 id="mzPDTitle">Agregar pasaje(s)</h2>
    <button class="src-x" type="button" id="mzPDX" aria-label="Cerrar"><svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg></button>
  </div>
  <div class="src-body">
    <form class="std-add" id="mzPDF" autocomplete="off">
      <input id="mzPDIn" placeholder="Ej.: Salmos 23:1-3, o palabras del versículo" aria-label="Pasaje o palabras del versículo" spellcheck="false" enterkeyhint="search">
      <button class="btn" type="submit">Agregar</button>
    </form>
    <button class="btn mzpd-pk" type="button" id="mzPDPk">Elegir libro, capítulo y versículo</button>
    <p class="mzg-hint">Escribe un pasaje (varios, separados con punto y coma; después de «=», una nota) o palabras que recuerdes del versículo: te muestro los que las tienen para que elijas.</p>
    <p class="std-msg" id="mzPDMsg" role="status"></p>
    <ul class="stl-list mzpd-res" id="mzPDRes"></ul>
  </div>
</dialog>
<dialog class="src mzl mzpk" id="mzPk" aria-labelledby="mzPkTitle">
  <div class="src-head">
    <h2 id="mzPkTitle">Elegir la cita</h2>
    <button class="src-x" type="button" id="mzPkX" aria-label="Cerrar"><svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg></button>
  </div>
  <form class="src-body" id="mzPkF">
    <label for="mzPkB">Libro</label><select id="mzPkB"></select>
    <label for="mzPkC">Capítulo</label><select id="mzPkC"></select>
    <label for="mzPkV1">Versículo</label><select id="mzPkV1"></select>
    <label for="mzPkV2">Hasta el versículo (si son varios)</label><select id="mzPkV2"></select>
    <p class="mzpk-cur" id="mzPkCur"></p>
    <div class="mzg-btns"><button class="btn" type="button" id="mzPkNo">Cancelar</button><button class="btn pri" type="submit" id="mzPkOk">Usar</button></div>
  </form>
</dialog>
<dialog class="src mzl mzgd" id="mzGDlg" aria-labelledby="mzGDTitle">''')
rep('<h2 id="mzGDTitle">Nuevo grupo</h2>', '<h2 id="mzGDTitle">Grupo de pasajes</h2>')
rep('aria-controls="mzGDlg"', 'aria-controls="mzGDlg"', 0) if False else None

# ---- estilos ----
rep('.mzgd-rows { display: grid; gap: 8px; margin: 10px 0; }', '''/* el botón + de Memorizar y su menú */
.mz-plus { position: relative; display: inline-block; margin-top: 10px; }
.mz-plusb { width: 44px; height: 44px; padding: 0; display: inline-flex; align-items: center; justify-content: center; border-radius: 12px; }
.mz-plusb svg { width: 22px; height: 22px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; }
.mz-pm { position: absolute; z-index: 3; left: 0; top: 48px; min-width: 190px; display: grid; padding: 4px; background: var(--surface); border: 1px solid var(--line); border-radius: 12px; box-shadow: 0 8px 24px rgba(0,0,0,.14); }
.mz-pm[hidden] { display: none; }
.mz-pm button { text-align: left; padding: 11px 12px; border: 0; border-radius: 8px; background: none; color: var(--ink); font: 500 15px/1.2 var(--font-body); cursor: pointer; }
.mz-pm button:hover, .mz-pm button:focus-visible { background: var(--fill, rgba(127,127,127,.12)); }
.mzpd-pk { margin-top: 10px; }
.mzpd-res { margin-top: 12px; }
.mzpd-row { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 8px; align-items: center; padding: 8px 0; border-top: 1px solid var(--line); }
.mzpd-row .lv-ref { font-weight: 600; }
.mzpd-row .lv-txt { display: block; margin-top: 2px; color: var(--ink-2); font-size: 14px; line-height: 1.4; }
.mzpd-row .btn { height: 38px; border-radius: 8px; font-weight: 600; }
.mzpk select { width: 100%; height: 44px; margin: 2px 0 12px; font: 16px var(--font-body); }
.mzpk label { display: block; font-weight: 600; }
.mzpk-cur { margin: 4px 0 12px; font-weight: 600; }
.mzgd-rows { display: grid; gap: 8px; margin: 10px 0; }''')
rep('.mzgd-row { display: grid; grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr) 36px; gap: 6px; align-items: center; }',
    '.mzgd-row { display: grid; grid-template-columns: minmax(0, 1fr) 36px 36px; gap: 6px; align-items: center; padding-bottom: 8px; border-bottom: 1px solid var(--line); }\n.mzgd-row .mzgd-n { grid-column: 1 / -1; }\n.mzgd-pk { width: 36px; height: 36px; border: 0; border-radius: var(--radius); background: none; color: var(--ink-2); cursor: pointer; }\n.mzgd-pk svg { width: 20px; height: 20px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }')

# ---- la fila de la cita del grupo: con su botón de elegir ----
rep("    const del = document.createElement('button'); del.type = 'button'; del.className = 'mzgd-del'; del.textContent = '×';\n    del.setAttribute('aria-label', 'Quitar este pasaje'); del.title = 'Quitar este pasaje';\n    r.append(ci, ni, del); return r;",
    "    const pk = document.createElement('button'); pk.type = 'button'; pk.className = 'mzgd-pk'; pk.title = 'Elegir libro, capítulo y versículo'; pk.setAttribute('aria-label', 'Elegir libro, capítulo y versículo');\n    pk.innerHTML = '<svg viewBox=\"0 0 24 24\" aria-hidden=\"true\" focusable=\"false\"><path d=\"M4 5.5A1.5 1.5 0 0 1 5.5 4H11v16H5.5A1.5 1.5 0 0 1 4 18.5z\"/><path d=\"M20 5.5A1.5 1.5 0 0 0 18.5 4H13v16h5.5a1.5 1.5 0 0 0 1.5-1.5z\"/></svg>';\n    const del = document.createElement('button'); del.type = 'button'; del.className = 'mzgd-del'; del.textContent = '×';\n    del.setAttribute('aria-label', 'Quitar este pasaje'); del.title = 'Quitar este pasaje';\n    r.append(ci, pk, del, ni); return r;")
rep("    const x = e.target.closest && e.target.closest('.mzgd-del'); if (!x) return;",
    "    const pkb = e.target.closest && e.target.closest('.mzgd-pk');\n    if (pkb) { const ci = pkb.closest('.mzgd-row').querySelector('.mzgd-c'); mzPickOpen('Usar', (t) => { ci.value = t; ci.focus(); }); return; }\n    const x = e.target.closest && e.target.closest('.mzgd-del'); if (!x) return;")
rep("ci.placeholder = 'Cita, ej. Juan 3:16'", "ci.placeholder = 'Cita, ej. Juan 3:16'")

# ---- la lógica: menú +, pantalla de pasajes y selector ----
cut("  $('mzAddF').addEventListener('submit', (e) => {", "  const gd = $('mzGDlg'), gb = $('mzGNewB'), gdRows = $('mzGDRows');", '''  /* el botón +: dos opciones */
  const pm = $('mzPM'), plus = $('mzPlus');
  const pmShut = () => { pm.hidden = true; plus.setAttribute('aria-expanded', 'false'); };
  plus.addEventListener('click', (e) => { e.stopPropagation(); const on = pm.hidden; pm.hidden = !on; plus.setAttribute('aria-expanded', String(on)); if (on) pm.querySelector('button').focus(); });
  document.addEventListener('click', (e) => { if (!pm.hidden && !pm.contains(e.target) && e.target !== plus) pmShut(); });
  pm.addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.stopPropagation(); pmShut(); plus.focus(); } });
  pm.addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('button[data-k]'); if (!b) return;
    pmShut();
    if (b.dataset.k === 'g') gdOpen(); else pdOpen();
  });

  /* la pantalla de pasaje(s): se escribe con los criterios de la búsqueda principal (pasajes o palabras del versículo), o se elige */
  const pd = $('mzPDlg'), pdIn = $('mzPDIn'), pdRes = $('mzPDRes');
  const pdMsg = (t, err) => { const m = $('mzPDMsg'); m.textContent = t || ''; m.classList.toggle('err', !!err); };
  const pdAdd = (text) => {
    mz.undo = null;
    const r = mzAddText(text, '');
    pdMsg(r.msg, !r.added.length && !r.n);
    if (r.added.length) mzLoadMiss();
    mzListRender();
    return r;
  };
  const pdOpen = () => { pdIn.value = ''; pdRes.replaceChildren(); pdMsg(''); stDlgShow(pd); try { pdIn.focus(); } catch (_) { /* sin foco */ } };
  const pdClose = () => { stDlgHide(pd); plus.focus(); };
  $('mzPDX').addEventListener('click', pdClose);
  pd.addEventListener('cancel', (e) => { e.preventDefault(); pdClose(); });
  const pdRows = (q) => {                                  /* palabras: los versículos que las tienen, para elegir cuál agregar */
    const show = () => {
      if (pdIn.value.trim() !== q) return;
      const r = searchVerses(q), list = r.full.length ? r.full : r.part, relax = !r.full.length;
      pdRes.replaceChildren();
      if (!list.length) { pdMsg('Ningún versículo tiene esas palabras. Prueba con menos palabras o con otras.', true); return; }
      pdMsg((relax ? plural(list.length, 'versículo tiene', 'versículos tienen') + ' algunas de las palabras' : plural(list.length, 'versículo', 'versículos') + ' con esas palabras') + (list.length > SR_MAX ? ' · se ven los primeros ' + SR_MAX : '') + '. Toca Agregar en el que buscas.');
      for (const it of list.slice(0, SR_MAX)) {
        const i = it.i, x = rowAt(i).e - i, li = el('li', 'mzpd-row'), d = el('div');
        d.append(el('span', 'lv-ref', refText(i, x)));
        const t = el('span', 'lv-txt'); t.append(wjNodes(mainVer(), i, markWords(vtext[i].normalize('NFC'), vnorm[i], r.words, relax))); t.dataset.done = '1'; d.append(t);
        const b = el('button', 'btn', 'Agregar'); b.type = 'button'; b.setAttribute('aria-label', 'Agregar ' + refText(i, x));
        b.addEventListener('click', () => { const rr = pdAdd(refText(i, x)); if (rr.added.length || rr.n) { b.textContent = 'Agregado'; b.disabled = true; } });
        li.append(d, b); pdRes.append(li);
      }
    };
    pdMsg('Buscando…'); pdRes.replaceChildren();
    loadVerseText().then(() => { if (vstate !== 'ready') pdMsg('No se pudo cargar el texto para buscar. Revisa la conexión y vuelve a intentarlo.', true); else show(); });
  };
  $('mzPDF').addEventListener('submit', (e) => {
    e.preventDefault();
    const t = pdIn.value.trim(); if (!t) { pdMsg('Escribe un pasaje o palabras del versículo.', true); return; }
    if (wordQuery(t)) { pdMsg('Aquí no se busca por número Strong: escribe un pasaje o palabras del versículo.', true); return; }
    const sq = textQuery(t);
    if (sq) { pdRows(sq); return; }
    pdRes.replaceChildren();
    const r = pdAdd(t);
    if (r.added.length) pdIn.value = '';
  });
  $('mzPDPk').addEventListener('click', () => mzPickOpen('Agregar', (t) => { pdAdd(t); }));

  /* el selector: libro, capítulo y versículo(s) */
  const pk = $('mzPk'), pkB = $('mzPkB'), pkC = $('mzPkC'), pkV1 = $('mzPkV1'), pkV2 = $('mzPkV2');
  let pkCb = null;
  const opts = (sel, n, from, first) => { const keep = sel.value; sel.replaceChildren(); if (first) { const o = document.createElement('option'); o.value = ''; o.textContent = first; sel.append(o); } for (let k = from; k <= n; k++) { const o = document.createElement('option'); o.value = String(k); o.textContent = String(k); sel.append(o); } if ([...sel.options].some((o) => o.value === keep)) sel.value = keep; };
  const pkText = () => {
    const b = +pkB.value, c = +pkC.value, v1 = +pkV1.value, v2 = pkV2.value ? +pkV2.value : 0;
    return BOOKS[b][0] + ' ' + c + ':' + v1 + (v2 > v1 ? '-' + v2 : '');
  };
  const pkSync = (lvl) => {
    const b = +pkB.value;
    if (lvl <= 0) opts(pkC, BOOKS[b][4], 1);
    const h = bookFirst[b] + (+pkC.value || 1) - 1, nv = chapVerses[h];
    if (lvl <= 1) opts(pkV1, nv, 1);
    const v1 = +pkV1.value || 1;
    opts(pkV2, Math.min(nv, v1 + MZ_MAXV - 1), v1 + 1, 'Solo este versículo');
    $('mzPkCur').textContent = pkText();
  };
  pkB.replaceChildren(...BOOKS.map((bk, i) => { const o = document.createElement('option'); o.value = String(i); o.textContent = bk[0]; return o; }));
  pkB.addEventListener('change', () => { pkC.value = '1'; pkSync(0); });
  pkC.addEventListener('change', () => pkSync(1));
  pkV1.addEventListener('change', () => pkSync(2));
  pkV2.addEventListener('change', () => { $('mzPkCur').textContent = pkText(); });
  window.mzPickOpen = (label, cb) => { pkCb = cb; $('mzPkOk').textContent = label; if (!pkC.options.length) pkSync(0); else $('mzPkCur').textContent = pkText(); stDlgShow(pk); pkB.focus(); };
  const pkClose = () => stDlgHide(pk);
  $('mzPkX').addEventListener('click', pkClose);
  $('mzPkNo').addEventListener('click', pkClose);
  pk.addEventListener('cancel', (e) => { e.preventDefault(); pkClose(); });
  $('mzPkF').addEventListener('submit', (e) => { e.preventDefault(); const t = pkText(), cb = pkCb; pkClose(); if (cb) cb(t); });
''')
rep("  const gd = $('mzGDlg'), gb = $('mzGNewB'), gdRows = $('mzGDRows');", "  const gd = $('mzGDlg'), gb = $('mzPlus'), gdRows = $('mzGDRows');")
rep("  gb.addEventListener('click', gdOpen);\n", "")
open(out, 'w', encoding='utf-8').write(s); print('ok', len(s))
