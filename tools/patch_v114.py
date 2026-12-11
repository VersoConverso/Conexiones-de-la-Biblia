"""v114: la hoja del versículo (Lectura): colores bajo el texto, una fila de íconos sin recuadro
(Nota, Estudio, Memorizar, Compartir, Más), «Conexiones N ›» como renglón, griego/hebreo en una línea."""
import re, sys
F = sys.argv[1]
s = open(F, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: sys.exit(f'ERROR: se esperaba {n} y hay {c}: {old[:70]!r}')
    s = s.replace(old, new)

# ---- HTML ----
a = s.index('  <button class="btn rds-main"'); b = s.index('  <section class="rds-sec" id="rdsRefsSec"')
old = s[a:b]
def btn(i):
    m = re.search(r'<button class="rds-i" type="button" id="%s"[^>]*>(<svg.*?</svg>)<span>' % i, old, re.S)
    if not m: sys.exit('ERROR: no hay botón ' + i)
    return m.group(1)
svg = {i: btn(i) for i in ('rdsChap', 'rdsListen', 'rdsCopy', 'rdsShare', 'rdsProj', 'rdsNoteBtn', 'rdsStAdd', 'rdsMz')}
dots = ''.join(re.findall(r'<button type="button" class="mk-b" data-mk="(?:amarillo|verde|azul|rosa|morado)".*?</button>', old, re.S))
if dots.count('mk-b') != 5: sys.exit('ERROR: colores')
def ib(i, label, title=None):
    return '<button class="rds-i" type="button" id="%s"%s>%s<span>%s</span></button>' % (i, ' aria-label="%s" title="%s"' % (title, title) if title else '', svg[i], label)
def mi(i, label):
    return '<button class="rds-mi" type="button" id="%s">%s<span>%s</span></button>' % (i, svg[i], label)
more = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle class="f" cx="5.5" cy="12" r="1.7"/><circle class="f" cx="12" cy="12" r="1.7"/><circle class="f" cx="18.5" cy="12" r="1.7"/></svg>'
chev = '<svg class="rds-chev" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9.5 6l6 6-6 6"/></svg>'
new = (
'  <section class="rds-mk" aria-label="Marcador, nota y estudio">\n'
'    <div class="mk-row" id="rdsMk" role="group" aria-label="Color del marcador">' + dots + '</div>\n'
'    <div class="mk-acts" role="group" aria-label="Acciones con el versículo">'
+ ib('rdsNoteBtn', 'Nota', 'Escribir una nota') + ib('rdsStAdd', 'Estudio', 'Agregar a un estudio') + ib('rdsMz', 'Memorizar')
+ ib('rdsShare', 'Compartir')
+ '<button class="rds-i" type="button" id="rdsMoreBtn" aria-expanded="false" aria-controls="rdsMoreBox" aria-label="Más opciones" title="Más opciones">' + more + '<span>Más</span></button></div>\n'
'    <p class="rds-st" id="rdsSt" role="status"></p>\n'
'    <div class="rds-more" id="rdsMoreBox" role="group" aria-label="Más con el versículo" hidden>'
+ mi('rdsChap', 'Leer capítulo') + mi('rdsListen', 'Escuchar') + mi('rdsCopy', 'Copiar') + mi('rdsProj', 'Proyectar') + '</div>\n'
'    <p class="mk-in" id="rdsIn" hidden></p>\n'
'    <textarea class="mk-note" id="rdsNote" rows="3" placeholder="Tu nota sobre este versículo" aria-label="Tu nota" hidden></textarea>\n'
'    <p class="mk-st" id="rdsNoteSt" role="status"></p>\n'
'  </section>\n'
'  <button class="rds-row" type="button" id="rdsStudy"><span class="rds-rl" id="rdsStudyT">Conexiones</span><span class="rds-rn" id="rdsStudyN"></span>' + chev + '</button>\n')
s = s[:a] + new + s[b:]
rep('<div class="rds-lab"><h3 id="rdsRefsH">Conexiones más votadas</h3>', '<div class="rds-lab"><h3 id="rdsRefsH">Conexiones más votadas</h3>')

# ---- CSS ----
rep('.rds.mk-only :is(#rdsMeta, #rdsStudy, .rds-acts, .rds-sec) { display: none; }',
    '.rds.mk-only :is(#rdsMeta, #rdsStudy, #rdsShare, #rdsMoreBtn, .rds-more, .rds-sec) { display: none; }')
i0 = s.index('.btn.rds-main {'); i1 = s.index('\n', s.index('.btn.rds-main[hidden]'))
s = s[:i0] + (
'.rds-row { display: flex; align-items: baseline; gap: 8px; width: 100%; margin: 14px 0 0; padding: 0 0 6px; border: 0; border-bottom: 1px solid var(--grid); border-radius: 0; background: none; color: var(--ink-2); font: 600 12px/1.3 var(--font-body); letter-spacing: 0.03em; text-transform: uppercase; text-align: left; cursor: pointer; }   /* como la etiqueta «Pasajes» de Grupo de pasajes */\n'
'.rds-row[hidden] { display: none; }\n'
'.rds-row:hover { color: var(--ink); }\n'
'.rds-rl { flex: none; }\n'
'.rds-rn { flex: 1 1 auto; font-weight: 500; }\n'
'.rds-rn:empty { display: none; }\n'
'.rds-chev { flex: none; align-self: center; margin-left: auto; width: 16px; height: 16px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }') + s[i1:]
# íconos sin recuadro
j = s.index('.rds-i { display: flex;'); j2 = s.index('\n', j)
line = s[j:j2]
line2 = line.replace('min-height: 60px; padding: 9px 2px 6px; border: 1px solid var(--axis); border-radius: 10px; background: var(--surface);', 'min-height: 56px; padding: 8px 2px 4px; border: 0; border-radius: 10px; background: none;')
if line == line2: sys.exit('ERROR: .rds-i')
s = s[:j] + line2 + s[j2:]
rep('.rds-i span { font-size: clamp(9.5px, 19.5cqi, 12.5px); }', '.rds-i span { font-size: clamp(9.5px, 16.5cqi, 12.5px); color: var(--ink-2); font-weight: 500; }\n'
 '.rds-i svg { width: 24px; height: 24px; }\n'
 '.rds-sec.no-lab .rds-lab { display: none; }\n'
 '.rds-sec.no-lab .rds-refs li:first-child { border-top: 0; }\n'
 '.rds-more { margin: 2px 0 0; border-top: 1px solid var(--grid); }\n'
 '.rds-more[hidden] { display: none; }\n'
 '.rds-mi { display: flex; align-items: center; gap: 12px; width: 100%; min-height: 44px; padding: 0 4px; border: 0; border-bottom: 1px solid var(--grid); background: none; color: var(--ink); font: 500 15px/1.2 var(--font-body); text-align: left; cursor: pointer; }\n'
 '.rds-mi:hover { background: var(--grid); }\n'
 '.rds-mi[hidden] { display: none; }\n'
 '.rds-mi svg { flex: none; width: 21px; height: 21px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linejoin: round; stroke-linecap: round; }\n'
 '.rds-mi svg .f { fill: currentColor; stroke: none; }\n'
 '.rds-i svg .f { fill: currentColor; stroke: none; }')
rep('.rds-acts { display: grid; grid-auto-flow: column; grid-auto-columns: minmax(0, 1fr); gap: 6px; margin: 10px 0 0; }\n', '')
rep('.rds-lab h3 { margin: 0; font: 600 12px/1.3 var(--font-body); color: var(--ink-2); }',
    '.rds-lab { padding-bottom: 6px; border-bottom: 1px solid var(--grid); margin-bottom: 0; }\n.rds-lab h3 { margin: 0; font: 600 12px/1.3 var(--font-body); letter-spacing: 0.03em; text-transform: uppercase; color: var(--ink-2); }   /* mayúsculas, como «Pasajes» */')
rep('.rds-ws { display: flex; flex-wrap: wrap; gap: 6px; }',
    '.rds-ws { display: flex; flex-wrap: nowrap; gap: 6px; margin-top: 8px; overflow-x: auto; overscroll-behavior-x: contain; scrollbar-width: none; padding-bottom: 2px; }   /* en una sola línea: se desliza a un lado */\n.rds-ws::-webkit-scrollbar { display: none; }\n.rds-ws .rds-w { flex: none; white-space: nowrap; }\n.rds-ws .rds-wait { margin: 0; }')
rep('.mk-row { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px; }', '.mk-row { display: flex; flex-wrap: wrap; justify-content: flex-start; gap: 16px; padding: 0 2px; }')
rep('.mk-b { display: grid; place-items: center; width: 42px; height: 42px; padding: 0; border: 1px solid var(--axis); border-radius: 50%; background: var(--surface); cursor: pointer; }',
    '.mk-b { display: grid; place-items: center; width: 42px; height: 42px; padding: 0; border: 2px solid transparent; border-radius: 50%; background: none; cursor: pointer; }')
rep('.mk-b[aria-pressed="true"] { border: 2px solid var(--ink); }', '.mk-b[aria-pressed="true"] { border-color: var(--ink); }')
rep('.mk-acts { display: grid; grid-auto-flow: column; grid-auto-columns: minmax(0, 1fr); gap: 6px; margin-top: 12px; }', '.mk-acts { display: grid; grid-auto-flow: column; grid-auto-columns: minmax(0, 1fr); gap: 2px; margin-top: 8px; }')

# ---- JS ----
rep("function mkNoteLabel(n) { const b = $('rdsNoteBtn'); b.hidden = false; b.querySelector('span').textContent = n.trim() ? 'Editar la nota' : 'Escribir una nota'; }",
    "function mkNoteLabel(n) { const b = $('rdsNoteBtn'); b.hidden = false; b.title = b.ariaLabel = n.trim() ? 'Editar la nota' : 'Escribir una nota'; }   /* el rótulo es siempre «Nota» */")
rep("{ $('rdsNote').hidden = true; const nb = $('rdsNoteBtn'); nb.hidden = false; nb.querySelector('span').textContent = 'Editar la nota'; }   /* su nota", "{ $('rdsNote').hidden = true; mkNoteLabel('x'); }   /* su nota")
rep("$('rdsNote').hidden = true; const nb = $('rdsNoteBtn'); nb.hidden = false; nb.querySelector('span').textContent = 'Editar la nota';\n", "$('rdsNote').hidden = true; mkNoteLabel('x');\n")
rep("  $('rdsMkNone').disabled = !c;\n", '')
rep("  $('rdsStudyT').textContent = rd.on ? 'Conexiones' : 'Ver en el capítulo';\n",
    "  $('rdsStudyT').textContent = rd.on ? 'Conexiones' : 'Ver en el capítulo'; $('rdsStudyN').textContent = '';\n  rdsMore(false);\n")
rep("  $('rdsRefsSec').hidden = ctx === 'head' && !rd.on;", "  $('rdsRefsSec').hidden = ctx === 'head' && !rd.on;\n  $('rdsRefsSec').classList.toggle('no-lab', rd.on);   /* en Lectura, el renglón «Conexiones» ya es su título */")
rep("const all = $('rdsAll'); all.hidden = !items.length || (items.length <= top.length && (rd.on || rdsCur.ctx === 'head')); all.textContent = 'Ver las ' + fmt(items.length);",
    "const all = $('rdsAll'); all.hidden = rd.on || !items.length || (items.length <= top.length && rdsCur.ctx === 'head'); all.textContent = 'Ver las ' + fmt(items.length);\n  if (rd.on) $('rdsStudyN').textContent = items.length ? fmt(items.length) : '';")
rep("    $('rdsAll').hidden = true;\n    const bad", "    $('rdsAll').hidden = true; $('rdsStudyN').textContent = '';\n    const bad")
rep("function rdSheetClose() {", """function rdsMore(on) {
  const bx = $('rdsMoreBox'), bt = $('rdsMoreBtn'); bx.hidden = !on; bt.setAttribute('aria-expanded', String(!!on));
}
function rdSheetClose() {""")
rep("  $('rdsAll').addEventListener('click', () => rdStudy(false));", "  $('rdsAll').addEventListener('click', () => rdStudy(false));\n  $('rdsMoreBtn').addEventListener('click', () => rdsMore($('rdsMoreBox').hidden));")
rep("  version: 113, fecha: '11 de diciembre de 2026',", "  version: 114, fecha: '11 de diciembre de 2026',")
rep("  consejos: [\n    ['Lectura y Estudio:'", "  consejos: [\n    ['La hoja del versículo:', ' los colores van debajo del texto y los íconos (Nota, Estudio, Memorizar, Compartir y Más) en una sola fila. «Conexiones» es un renglón con su cantidad; el griego o el hebreo, en una línea que se desliza.'],\n    ['Lectura y Estudio:'")
open(F, 'w', encoding='utf-8').write(s)
print('ok v114')
