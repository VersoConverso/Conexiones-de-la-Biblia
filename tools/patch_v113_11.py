"""v113, parte 11: cambiar entre Lectura y Estudio.
- Hoja del versículo: en Lectura, «Conexiones» lleva a Estudio en ese versículo (mismo pasaje, sus conexiones abiertas);
  en Estudio, «Ver en el capítulo» lleva a Lectura en ese versículo.
- Pellizcar en el texto: juntar los dedos = Estudio del versículo que se ve; separarlos = Lectura.
- Tocar otra vez Biblia sigue cambiando, ahora en el mismo versículo. Sin las pestañas Lectura | Estudio arriba;
  «Ordenar por» y «Filtros» solo en Estudio y con resultados.
- Franja del capítulo también en Estudio, con un ícono junto a «Libro N»: en Lectura, tres puntos unidos (a Estudio);
  en Estudio, un libro abierto (a Lectura).
Uso: python3 patch_v113_11.py index.html"""
import sys
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: sys.exit(f'ERROR: se esperaban {n} y hay {c}: {old[:90]!r}')
    s = s.replace(old, new)

# ---- CSS ----
rep("body.rd-on .ord-row, body.rd-on #fltBox { display: none !important; }",
    "body.rd-on .ord-row, body.rd-on #fltBox, body:not(.ord-on) .ord-row, body:not(.ord-on) #fltBox { display: none !important; }   /* solo en Estudio y con resultados */")
rep(".tb-nav { padding-top: 4px; }", ".tb-nav { display: none; }                  /* Lectura | Estudio: se cambia con Biblia, la franja, la hoja o pellizcando */")
rep("body.rd-on:not(.tts-on) .wrap { padding-bottom:", "body.rd-on:not(.tts-on) .wrap, body.rdc-on:not(.tts-on) .wrap { padding-bottom:")
rep("body.rd-on:not(.zoomed) #listBody { touch-action: pan-y pinch-zoom; }",
    "body:not(.zoomed) #listBody { touch-action: pan-y; }")
rep("@media (pointer: coarse) { .rdc-nav { visibility: hidden; } }   /* en el teléfono se desliza */",
    "@media (pointer: coarse) { .rdc-nav { visibility: hidden; } }   /* en el teléfono se desliza */\n"
    "body:not(.rd-on) .rdc-nav { visibility: hidden; }     /* en Estudio, las flechas están arriba */\n"
    ".rdc-mode { flex: none; display: grid; place-items: center; width: 36px; height: 36px; margin-left: -6px; padding: 0; border: 0; border-radius: 50%; background: none; color: var(--ink-2); cursor: pointer; }\n"
    ".rdc-mode svg { width: 20px; height: 20px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }\n"
    ".rdc-mode:hover { background: var(--grid); color: var(--ink); }\n"
    ".rdc-mode:focus-visible, .rdc-t:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }")

# ---- la franja: el botón del modo ----
rep('<path d="M7 10l5 5 5-5"/></svg></button><button class="rdc-nav" type="button" id="rdcNext"',
    '<path d="M7 10l5 5 5-5"/></svg></button><button class="rdc-mode" type="button" id="rdcMode"></button><button class="rdc-nav" type="button" id="rdcNext"')

# ---- la hoja: el botón principal ----
rep('<button class="btn rds-main" type="button" id="rdsStudy"><span>Ver sus conexiones</span><span aria-hidden="true">→</span></button>',
    '<button class="btn rds-main" type="button" id="rdsStudy"><span id="rdsStudyT">Conexiones</span><span aria-hidden="true">→</span></button>')
rep("""  $('rdsStudy').hidden = ctx === 'head' && !rd.on && ((plain && bl[0].v0 === v && bl[0].v1 === e) || (!!hg && !hg.classList.contains('closed')));   /* sus conexiones ya están a la vista */""",
    """  $('rdsStudy').hidden = false;                          /* en Lectura, «Conexiones» (Estudio en este versículo); en Estudio, «Ver en el capítulo» (Lectura ahí) */
  $('rdsStudyT').textContent = rd.on ? 'Conexiones' : 'Ver en el capítulo';""")
rep("""  $('rdsChap').hidden = rd.on && plain && bl[0].v0 === chapStart[c] && bl[0].v1 === chapStart[c] + chapVerses[c] - 1;   /* ya se lee el capítulo */""",
    """  $('rdsChap').hidden = !rd.on || (plain && bl[0].v0 === chapStart[c] && bl[0].v1 === chapStart[c] + chapVerses[c] - 1);   /* ya se lee el capítulo (en Estudio lo hace el botón de arriba) */""")
rep("""  const all = $('rdsAll'); all.hidden = items.length <= top.length; all.textContent""",
    """  const all = $('rdsAll'); all.hidden = !items.length || (items.length <= top.length && (rd.on || rdsCur.ctx === 'head')); all.textContent""")   # en Estudio, el camino a las suyas
rep("""  $('rdsStudy').addEventListener('click', () => rdStudy(false));""",
    """  $('rdsStudy').addEventListener('click', () => { if (rd.on) rdStudy(false); else rdsReadChapter(); });""")
rep("""function rdStudy(withOg) {
  const c = rdsCur; if (!c) return;
  rdsCloseAll();
  if (withOg) ogOpen.add(c.v);
  setMode(false, true);""",
    """function rdStudy(withOg) {
  const c = rdsCur; if (!c) return;
  rdsCloseAll();
  if (withOg) ogOpen.add(c.v);
  if (rd.on && pkHas() && pas.blocks.some((b) => b.v0 <= c.v && c.v <= b.v1)) { modeSwitch(false, c.v, true); return; }   /* en el mismo pasaje, en ese versículo */
  setMode(false, true);""")

# ---- cambiar de modo en el mismo lugar ----
rep("""function bibToggle() {                                /* cambia entre Lectura y Estudio, en el mismo pasaje */
  hintDone('bibtab');
  const b = document.querySelector('#modeSeg button[data-mode="' + (rd.on ? 'estudio' : 'lectura') + '"]'); if (!b) return;
  b.click(); toast('Ahora en ' + (rd.on ? 'Lectura' : 'Estudio') + '.');
}""",
    """function bibToggle() {                                /* cambia entre Lectura y Estudio, en el mismo pasaje */
  modeSwitch(!rd.on, null, false, 'tab'); toast('Ahora en ' + (rd.on ? 'Lectura' : 'Estudio') + '.');
}
/* Lectura (on) o Estudio, en el mismo pasaje y en el versículo v (si no se da, el que se ve arriba). open: desde la hoja
   del versículo; en Estudio abre sus conexiones, y en los dos lo hace parpadear */
function modeSwitch(on, v, open, src) {
  on = !!on; if (on === rd.on) return;
  if (v == null) v = modeCurV(rdRunCur());
  qClose(); setMode(on, true); renderLista();
  if (v >= 0 && !$('resCard').hidden) modeSeek(v, !!open);
  sr.textContent = on ? 'Modo Lectura: el texto de corrido.' : 'Modo Estudio: cada versículo con sus conexiones.';
  if (src === 'tab') hintDone('bibtab');
  else setTimeout(() => {                               /* el atajo: tocar «Biblia» (ya en la Biblia) */
    const t = document.querySelector('#tabbar .tab[data-tab="biblia"]');
    if (t && !document.body.classList.contains('bars-hid')) hintShow('bibtab', t, 'Toca Biblia para cambiar entre Lectura y Estudio');
  }, 900);
}
function modeCurV(cur) {                              /* el versículo de un renglón de la lista (Lectura o Estudio) */
  if (!cur) return -1;
  if (cur.classList.contains('sr-row')) { const a = cur.querySelector('a.lv-go[data-v]'); return a ? +a.dataset.v : -1; }
  return cur.dataset.v != null ? +cur.dataset.v : -1;
}
function modeSeek(v, open) {                          /* lleva la página al versículo v, cuando ya esté dibujado */
  let n = 0;
  const seek = () => {
    const body = $('listBody');
    let t = null;
    if (rd.on) t = [...body.querySelectorAll('.rd-v[data-v]')].find((x) => +x.dataset.v <= v && v <= +x.dataset.e);
    else for (const g of body.querySelectorAll('.ls-grp[data-v]')) { if (+g.dataset.v <= v) t = g; else break; }
    if (!t) { if (++n < 90) requestAnimationFrame(seek); return; }
    if (!rd.on && open && t.classList.contains('closed')) setGroup(t, true);
    window.scrollTo(0, Math.max(0, t.getBoundingClientRect().top + window.scrollY - RUNH - 12));
    if (open) { t.classList.add('flash'); setTimeout(() => t.classList.remove('flash'), 1900); }
  };
  requestAnimationFrame(seek);
}
/* pellizcar el texto: juntar los dedos lleva a Estudio; separarlos, a Lectura (en el versículo que queda entre los dedos) */
const PZ = { d0: 0, x: 0, y: 0, done: false };
function wirePinch() {
  const body = $('listBody'), dist = (t) => Math.hypot(t[0].clientX - t[1].clientX, t[0].clientY - t[1].clientY);
  body.addEventListener('touchstart', (e) => {
    PZ.d0 = 0;
    if (e.touches.length !== 2 || (window.visualViewport && visualViewport.scale > 1.01) || document.querySelector('dialog[open]')) return;
    const d = dist(e.touches); if (d < 24) return;
    PZ.d0 = d; PZ.done = false;
    PZ.x = (e.touches[0].clientX + e.touches[1].clientX) / 2; PZ.y = (e.touches[0].clientY + e.touches[1].clientY) / 2;
  }, { passive: true });
  body.addEventListener('touchmove', (e) => {
    if (!PZ.d0 || e.touches.length !== 2) return;
    if (e.cancelable) e.preventDefault();               /* que el navegador no acerque la página */
    if (PZ.done) return;
    const r = dist(e.touches) / PZ.d0;
    if (r < 0.72 && rd.on) { PZ.done = true; modeSwitch(false, pinchV()); toast('Ahora en Estudio.'); }
    else if (r > 1.4 && !rd.on) { PZ.done = true; modeSwitch(true, pinchV()); toast('Ahora en Lectura.'); }
  }, { passive: false });
  const end = (e) => { if (e.touches.length < 2) PZ.d0 = 0; };
  body.addEventListener('touchend', end, { passive: true });
  body.addEventListener('touchcancel', end, { passive: true });
}
function pinchV() {                                  /* el versículo entre los dedos (o el más cercano a esa altura) */
  const sel = rd.on ? '.rd-v[data-v]' : '.ls-grp[data-v], .sr-row';
  for (const dy of [0, -12, 12, -24, 24]) for (const x of [PZ.x, innerWidth / 2, 40]) {
    const t = document.elementFromPoint(x, PZ.y + dy), sp = t && t.closest && t.closest(sel);
    if (sp && $('listBody').contains(sp)) return modeCurV(sp);
  }
  return null;
}""")
rep("""    const on = b.dataset.mode === 'lectura'; if (on === rd.on) return;
    qClose(); setMode(on, true); renderLista();
    setTimeout(() => {                                  /* el atajo: tocar «Biblia» (ya en la Biblia) */
      const t = document.querySelector('#tabbar .tab[data-tab="biblia"]');
      if (t && !document.body.classList.contains('bars-hid')) hintShow('bibtab', t, 'Toca Biblia para cambiar entre Lectura y Estudio');
    }, 900);
    sr.textContent = on ? 'Modo Lectura: el texto de corrido.' : 'Modo Estudio: cada versículo con sus conexiones.';
  });""",
    """    modeSwitch(b.dataset.mode === 'lectura');
  });""")
rep("  wireSwipe();\n", "  wireSwipe(); wirePinch();\n")
rep("""  $('rdcT').addEventListener('click', () => { if (pkHas()) pkOpen('cap'); });""",
    """  $('rdcT').addEventListener('click', () => { if (pkHas()) pkOpen('cap'); });
  $('rdcMode').addEventListener('click', () => modeSwitch(!rd.on));""")

# ---- la franja también en Estudio; «Ordenar» y «Filtros» solo con resultados ----
rep("""  const on = rd.on && !$('resCard').hidden && pkHas() && !!$('listBody').querySelector('.rd-v');
  if (s.hidden === on) s.hidden = !on;
  document.body.classList.toggle('rdc-on', on);
  if (!on) return;""",
    """  const res = !$('resCard').hidden, on = res && pkHas() && !!$('listBody').querySelector(rd.on ? '.rd-v' : '.ls-grp[data-v]');
  document.body.classList.toggle('ord-on', res && !rd.on && !!$('listBody').querySelector('.ls-grp, .sr-row'));
  if (s.hidden === on) s.hidden = !on;
  document.body.classList.toggle('rdc-on', on);
  if (!on) return;
  const m = $('rdcMode'), mk = rd.on ? 'e' : 'l';
  if (m.dataset.m !== mk) {                             /* Lectura: tres puntos unidos (a Estudio); Estudio: un libro abierto (a Lectura) */
    m.dataset.m = mk; m.innerHTML = rd.on ? RDC_NET : RDC_BOOK;
    const l = rd.on ? 'Ver las conexiones (Estudio)' : 'Leer de corrido (Lectura)'; m.setAttribute('aria-label', l); m.title = l;
  }""")
rep("""function rdRunLabel() {""",
    """const RDC_NET = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="6" cy="17" r="2.4"/><circle cx="12" cy="6" r="2.4"/><circle cx="18" cy="16" r="2.4"/><path d="M7.2 14.9l3.6-6.8M13.2 8.1l3.6 5.8M8.4 17.2l7.2-.9"/></svg>';
const RDC_BOOK = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 5.5C6.5 4.5 9.5 4.6 12 6.2c2.5-1.6 5.5-1.7 8-.7V19c-2.5-1-5.5-.9-8 .7-2.5-1.6-5.5-1.7-8-.7z"/><path d="M12 6.2v13.5"/></svg>';
function rdRunLabel() {""")
rep("/* Lectura: el capítulo que se lee, en la franja de abajo (tocarlo: los libros; ‹ ›, con ratón) */",
    "/* el capítulo que se lee (Lectura) o se estudia (Estudio), en la franja de abajo (tocarlo: los libros; ‹ ›, con ratón en Lectura; el ícono: el otro modo) */")
open(F, 'w', encoding='utf-8').write(s)
print('ok parte 11')
