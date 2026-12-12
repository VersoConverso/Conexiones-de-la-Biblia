"""v118 parte 1 (Lectura): la barra de la cita queda fija en lugar del buscador (no se mueve; el buscador flota al tocarla)."""
import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    if s.count(a) != n: sys.exit('NO ENCONTRADO (%d): %s' % (s.count(a), a[:70]))
    s = s.replace(a, b)
rep("const run = $('rdRun'), on = !$('resCard').hidden && !rd.headSeen && !!$('listBody').querySelector(rd.on ? '.rd-v' : '.ls-grp[data-v], .sr-row');\n  run.hidden = !on;",
    "const run = $('rdRun'), has = !$('resCard').hidden && !!$('listBody').querySelector(rd.on ? '.rd-v' : '.ls-grp[data-v], .sr-row'), on = has && (rd.on || !rd.headSeen);   /* v118: en Lectura, siempre */\n  run.hidden = !on;\n  document.body.classList.toggle('rd-fix', on && rd.on);          /* en Lectura la barra de la cita ocupa el lugar del buscador; este flota al tocarla */")
rep("    qSp = el('div', 'tb-space'); qSp.style.height = tb.offsetHeight + 'px'; qSp.setAttribute('aria-hidden', 'true');\n    tb.style.setProperty('--qw', tb.offsetWidth + 'px');\n    tb.before(qSp);",
    "    const hid = !tb.offsetHeight;                                   /* v118: en Lectura el buscador no ocupa lugar, no hace falta guardárselo */\n    tb.style.setProperty('--qw', (tb.offsetWidth || $('rdRun').offsetWidth + 32) + 'px');\n    if (!hid) { qSp = el('div', 'tb-space'); qSp.style.height = tb.offsetHeight + 'px'; qSp.setAttribute('aria-hidden', 'true'); tb.before(qSp); }\n   ")
rep("window.addEventListener('resize', () => { if (qOn() && qSp) $('toolbar').style.setProperty('--qw', qSp.offsetWidth + 'px'); });",
    "window.addEventListener('resize', () => { if (qOn()) $('toolbar').style.setProperty('--qw', (qSp ? qSp.offsetWidth : $('rdRun').offsetWidth + 32) + 'px'); });")
rep("body.rd-on.bars-hid .rd-run {",
    "body.rd-fix #toolbar:not(.flot) { display: none; }   /* v118: Lectura, la barra de la cita en lugar del buscador */\nbody.rd-fix .rd-run { margin-bottom: 0; }\nbody.rd-fix .wrap { padding-top: 0; }              /* y ocupa su lugar: no tapa el subtítulo */\nbody.rd-on.bars-hid .rd-run {")
rep("    if (!box.hidden && t.isConnected && !(t.closest && t.closest('.jumpbox, #recent'))) showRecent(false);", "    if (!box.hidden && t.isConnected && !(t.closest && t.closest('.jumpbox, #recent, #rdRunQ'))) showRecent(false);   /* v118: el toque en la cita de la barra las abre */")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
