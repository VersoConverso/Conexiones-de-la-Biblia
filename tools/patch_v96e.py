"""v96 (e): Memorizar → Agregar pasaje(s).
- La cita de cada resultado: el nombre completo si cabe; si no, el corto («Deuteronomio» → «Deut» → «Dt»).
- Una lupa dentro del cuadro, a la derecha (el libro sigue a la izquierda); sin el botón «Agregar» junto al cuadro.
  Con palabras, la lupa (o Intro) busca; con un pasaje escrito (o varios con «;», y nota con «=»), lo agrega, como antes.
- En los resultados, una casilla en lugar del botón «Agregar»; abajo, fijo, «Agregar (N)» agrega los marcados.
  Los que ya están en tu lista salen marcados y sin poder cambiarse («Ya está»)."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)

# ---------- HTML ----------
rep('''      <input id="mzPDIn" placeholder="Ej.: Salmos 23:1-3, o palabras del versículo" aria-label="Pasaje o palabras del versículo" spellcheck="false" enterkeyhint="search">
      <button class="btn" type="submit">Agregar</button>
    </form>''', '''      <input id="mzPDIn" placeholder="Ej.: Salmos 23:1-3, o palabras del versículo" aria-label="Pasaje o palabras del versículo" spellcheck="false" enterkeyhint="search">
    </form>''')
rep('''    <p class="mzg-hint">Escribe un pasaje (varios, separados con punto y coma; después de «=», una nota) o palabras que recuerdes del versículo: te muestro los que las tienen para que elijas.</p>''',
    '''    <p class="mzg-hint">Escribe un pasaje (varios, separados con punto y coma; después de «=», una nota) y toca la lupa para agregarlo, o palabras que recuerdes del versículo: te muestro los que las tienen para que marques los que quieras.</p>''')
rep('''    <ul class="stl-list mzpd-res" id="mzPDRes"></ul>
  </div>''', '''    <ul class="stl-list mzpd-res" id="mzPDRes"></ul>
    <div class="mzpd-foot" id="mzPDFoot" hidden><button class="btn pri" type="button" id="mzPDGo" disabled>Agregar</button></div>
  </div>''')

# ---------- CSS ----------
rep('.mzpd-row .btn { height: 38px; border-radius: 8px; font-weight: 600; }',
    '.mzpd-row .btn { height: 38px; border-radius: 8px; font-weight: 600; }\n'
    '/* la lupa, dentro del cuadro a la derecha */\n'
    '.bkbox > input.has-go { padding-right: 46px; }\n'
    '.bkgo { position: absolute; top: 50%; right: 3px; transform: translateY(-50%); display: grid; place-items: center; width: 38px; height: 38px; padding: 0; border: 0; border-radius: 8px; background: transparent; color: var(--ink); cursor: pointer; }\n'
    '.bkgo svg { width: 21px; height: 21px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; }\n'
    '.bkgo:hover { background: var(--grid); }\n'
    '.bkgo:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }\n'
    '/* cada resultado: toda la fila marca o desmarca su casilla */\n'
    '.mzpd-row { cursor: pointer; }\n'
    '.mzpd-row.had { cursor: default; }\n'
    '.mzpd-row .mzpd-ck { flex: none; justify-self: end; width: 24px; height: 24px; margin: 0 4px 0 6px; accent-color: var(--ink); cursor: pointer; }\n'
    '.mzpd-row.had .mzpd-ck { cursor: default; opacity: 0.55; }\n'
    '.mzpd-row .mzpd-had { display: block; margin-top: 1px; color: var(--ink-2); font-size: 12px; font-weight: 500; }\n'
    '.mzpd-row .lv-ref { overflow-wrap: normal; word-break: normal; }\n'
    '.mzpd-foot { position: sticky; bottom: 0; z-index: 2; margin: 12px -18px -20px; padding: 10px 18px calc(12px + env(safe-area-inset-bottom, 0px)); background: var(--surface); border-top: 1px solid var(--grid); }\n'
    '.mzpd-foot[hidden] { display: none; }\n'
    '.mzpd-foot .btn { width: 100%; height: 46px; border-radius: 10px; font-weight: 600; }\n'
    '.mzpd-foot .btn.pri:disabled, .mzpd-foot .btn.pri:disabled:hover { background: var(--ink); color: var(--surface); border-color: var(--ink); opacity: 0.4; cursor: default; }')

# ---------- JS: resultados con casilla ----------
rep("""      pdMsg((relax ? plural(list.length, 'versículo tiene', 'versículos tienen') + ' algunas de las palabras' : plural(list.length, 'versículo', 'versículos') + ' con esas palabras') + (list.length > SR_MAX ? ' · se ven los primeros ' + SR_MAX : '') + '. Toca Agregar en el que buscas.');""",
    """      pdMsg((relax ? plural(list.length, 'versículo tiene', 'versículos tienen') + ' algunas de las palabras' : plural(list.length, 'versículo', 'versículos') + ' con esas palabras') + (list.length > SR_MAX ? ' · se ven los primeros ' + SR_MAX : '') + '. Marca los que quieras y toca «Agregar».');""")
rep("""      for (const it of list.slice(0, SR_MAX)) {
        const i = it.i, x = rowAt(i).e - i, li = el('li', 'mzpd-row'), d = el('div');
        d.append(el('span', 'lv-ref', refText(i, x)));
        const t = el('span', 'lv-txt'); t.append(wjNodes(mainVer(), i, markWords(vtext[i].normalize('NFC'), vnorm[i], r.words, relax))); t.dataset.done = '1'; d.append(t);
        const b = el('button', 'btn', 'Agregar'); b.type = 'button'; b.setAttribute('aria-label', 'Agregar ' + refText(i, x));
        b.addEventListener('click', () => { const rr = pdAdd(refText(i, x)); if (rr.added.length || rr.n) { b.textContent = 'Agregado'; b.disabled = true; } });
        li.append(d, b); pdRes.append(li);
      }""",
    """      for (const it of list.slice(0, SR_MAX)) {
        const i = it.i, x = rowAt(i).e - i, ref = refText(i, x), li = el('li', 'mzpd-row'), d = el('div'), rs = el('span', 'lv-ref', ref);
        d.append(rs);
        const t = el('span', 'lv-txt'); t.append(wjNodes(mainVer(), i, markWords(vtext[i].normalize('NFC'), vnorm[i], r.words, relax))); t.dataset.done = '1'; d.append(t);
        const c = document.createElement('input'); c.type = 'checkbox'; c.className = 'mzpd-ck'; c.dataset.ref = ref; c.setAttribute('aria-label', ref);
        li.append(d, c); pdRes.append(li);
        pdFit(rs, i, x);
        if (mzFind(i, x, mainVer())) pdHad(li);
      }
      pdCount();""")
rep("""    pdMsg('Buscando…'); pdRes.replaceChildren();""", """    pdMsg('Buscando…'); pdRes.replaceChildren(); pdCount();""")
rep("""  const pdOpen = () => { pdIn.value = ''; pdRes.replaceChildren(); pdMsg(''); stDlgShow(pd); try { pdIn.focus(); } catch (_) { /* sin foco */ } };""",
    """  const pdOpen = () => { pdIn.value = ''; pdRes.replaceChildren(); pdCount(); pdMsg(''); stDlgShow(pd); try { pdIn.focus(); } catch (_) { /* sin foco */ } };
  /* la cita de un resultado: el nombre completo si cabe en su columna; si no, el corto («Deuteronomio» → «Deut» → «Dt») */
  const pdFit = (span, v, x) => { for (const t of refVariants(v, x)) { span.textContent = t; if (span.scrollWidth <= span.clientWidth + 0.5) return; } };
  const pdHad = (li) => {                                 /* ya está en tu lista: marcado, sin poder cambiarlo */
    li.classList.add('had'); const c = li.querySelector('.mzpd-ck'); c.checked = true; c.disabled = true;
    if (!li.querySelector('.mzpd-had')) li.querySelector('.lv-ref').append(el('span', 'mzpd-had', 'Ya está'));   /* debajo de la cita */
  };
  const pdSel = () => [...pdRes.querySelectorAll('.mzpd-ck:checked:not(:disabled)')];
  const pdCount = () => {                                 /* abajo: «Agregar (N)», con los marcados */
    const n = pdSel().length, b = $('mzPDGo');
    $('mzPDFoot').hidden = !pdRes.querySelector('.mzpd-ck');
    b.disabled = !n; b.textContent = n ? 'Agregar (' + fmt(n) + ')' : 'Agregar';
  };
  pdRes.addEventListener('change', (e) => { if (e.target.classList && e.target.classList.contains('mzpd-ck')) pdCount(); });
  pdRes.addEventListener('click', (e) => {                /* tocar la fila marca o desmarca su casilla */
    const li = e.target.closest && e.target.closest('.mzpd-row'); if (!li || e.target.classList.contains('mzpd-ck')) return;
    const c = li.querySelector('.mzpd-ck'); if (!c || c.disabled) return;
    c.checked = !c.checked; pdCount();
  });
  $('mzPDGo').addEventListener('click', () => {
    const cs = pdSel(); if (!cs.length) return;
    const r = pdAdd(cs.map((c) => c.dataset.ref).join('; '));
    for (const c of cs) { const li = c.closest('.mzpd-row'); const p = parsePassages(c.dataset.ref).blocks[0]; if (p && mzFind(p.v0, p.v1 - p.v0, mainVer())) pdHad(li); }
    pdCount();
    if (r.added.length) { const m = $('mzPDMsg'); m.scrollIntoView({ block: 'nearest' }); }
  });""")
rep("""  bkField(pdIn, { max: MZ_MAXV });
""", """  bkField(pdIn, { max: MZ_MAXV });
  {                                                        /* la lupa, dentro del cuadro a la derecha: busca (o agrega el pasaje escrito) */
    const go = el('button', 'bkgo'); go.type = 'submit'; go.title = 'Buscar'; go.setAttribute('aria-label', 'Buscar o agregar');
    go.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5"/></svg>';
    pdIn.classList.add('has-go'); pdIn.parentNode.append(go);
  }
""")
rep("""    if (sq) { pdRows(sq); return; }
    pdRes.replaceChildren();""", """    if (sq) { pdRows(sq); return; }
    pdRes.replaceChildren(); pdCount();""")

# ---------- novedades ----------
rep("    ['Mis estudios y Memorizar:', ' vacíos, muestran un botón para empezar («Nuevo estudio», «Nuevo pasaje a memorizar»); con uno o más, el + está arriba, junto a la ×.']",
    "    ['Mis estudios y Memorizar:', ' vacíos, muestran un botón para empezar («Nuevo estudio», «Nuevo pasaje a memorizar»); con uno o más, el + está arriba, junto a la ×. Al agregar pasajes buscando por palabras, marca los que quieras y toca «Agregar».']")
open(out, 'w', encoding='utf-8').write(s)
print('ok')
