"""v96 (c): los textos de ayuda (Mis estudios, Mis versículos de memoria, Apariencia en Mis ajustes y el interlineal del
griego y del hebreo) van en un recuadro redondeado con un título corto y una × para cerrarlo. Cerrado, no vuelve en ese
dispositivo; en Mis ajustes, «Volver a mostrar las ayudas» los trae otra vez."""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)
X = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>'
def tip(k, title, text, extra=''):
    return (f'<div class="tip{extra}" data-tip="{k}"><p class="tip-t">{title}</p><p class="tip-d">{text}</p>'
            f'<button type="button" class="tip-x" aria-label="Cerrar esta ayuda" title="Cerrar esta ayuda">{X}</button></div>')

# ---------- 1. el recuadro ----------
rep('.og-hint { margin: 8px 0 0; max-width: 70ch; color: var(--ink-2); font-size: calc(12.5px * var(--fsr)); line-height: 1.4; }',
    '.og-hint { margin: 8px 0 0; max-width: 70ch; color: var(--ink-2); font-size: calc(12.5px * var(--fsr)); line-height: 1.4; }\n'
    '/* ---------- los textos de ayuda: un recuadro redondeado con título y × para cerrarlo (se recuerda en el dispositivo) ---------- */\n'
    '.tip { position: relative; margin: 4px 0 14px; padding: 12px 46px 13px 15px; border: 1px solid var(--border); border-radius: 14px; background: color-mix(in srgb, var(--ink) 4%, var(--surface)); box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06); }\n'
    '.tip[hidden] { display: none; }\n'
    '.tip p.tip-t, .src-body .tip p.tip-t { margin: 0 0 3px; color: var(--ink); font-size: 15.5px; font-weight: 700; line-height: 1.3; }\n'
    '.tip p.tip-d, .src-body .tip p.tip-d, .cfgd .src-body .tip p.tip-d { max-width: none; margin: 0; color: var(--ink-2); font-size: 14px; line-height: 1.45; }\n'
    '.tip-x { position: absolute; top: 6px; right: 6px; display: grid; place-items: center; width: 36px; height: 36px; padding: 0; border: 0; border-radius: 10px; background: none; color: var(--ink); cursor: pointer; }\n'
    '.tip-x .xi { width: 17px; height: 17px; }\n'
    '.tip-x:hover { background: var(--grid); }\n'
    '.tip-x:focus-visible { outline: 2px solid var(--focus); outline-offset: -2px; }\n'
    '.og .tip, .tip.og-tip { margin: 12px 0 2px; }\n'
    '.cfgd .src-body .tip { margin: 12px 0 0; }\n'
    '.cfg-tips { display: inline-flex; align-items: center; min-height: 40px; margin: 8px 0 0; padding: 0 2px; border: 0; background: none; color: var(--ink); font: inherit; font-size: 14px; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }\n'
    '.cfg-tips[hidden] { display: none; }')

# ---------- 2. los textos ----------
rep('    <p>Un estudio reúne pasajes en orden, con un título y tus notas, para una clase, un sermón o un estudio bíblico. Se comparte con un enlace.</p>',
    '    ' + tip('st', 'Qué es un estudio', 'Un estudio reúne pasajes en orden, con un título y tus notas, para una clase, un sermón o un estudio bíblico. Se comparte con un enlace.'))
rep('    <p>Apréndelos poco a poco: léelos, ve ocultando palabras y dilos de memoria. Cada vez que te salen bien, el repaso siguiente se aleja: al día siguiente, a los 2 días, a los 4, a la semana… hasta varios meses.</p>',
    '    ' + tip('mz', 'Cómo se memoriza', 'Apréndelos poco a poco: léelos, ve ocultando palabras y dilos de memoria. Cada vez que te salen bien, el repaso siguiente se aleja: al día siguiente, a los 2 días, a los 4, a la semana… hasta varios meses.'))
rep('      <p class="cfg-note">Sistema: claro u oscuro, según tu teléfono o tu computadora. Cada dispositivo recuerda el suyo, como el tamaño de letra.</p>',
    '      ' + tip('tema', 'Qué hace «Sistema»', 'Sistema: claro u oscuro, según tu teléfono o tu computadora. Cada dispositivo recuerda el suyo, como el tamaño de letra.') + '\n'
    '      <button type="button" class="cfg-tips" id="cfgTips" hidden>Volver a mostrar las ayudas</button>')
rep("""  box.append(ws, el('p', 'og-hint', (t === 'H' ? 'Debajo de cada palabra va su significado básico, no la traducción del versículo.'
    : 'Debajo de cada palabra va una traducción literal.') + ' Toca una palabra para ver su forma, su significado y dónde más aparece.'));""",
"""  box.append(ws, tipBox('og', 'Cómo leer el interlineal', (t === 'H' ? 'Debajo de cada palabra va su significado básico, no la traducción del versículo.'
    : 'Debajo de cada palabra va una traducción literal.') + ' Toca una palabra para ver su forma, su significado y dónde más aparece.', 'og-tip'));""")

# ---------- 3. cerrar y volver a mostrar ----------
rep('function wireCfg() {',
"""/* ---------- los textos de ayuda ----------
   Cada recuadro tiene su clave (data-tip). Al tocar su ×, se cierra y ya no sale en ese dispositivo (como el tamaño de letra);
   «Volver a mostrar las ayudas», en Mis ajustes, los trae todos otra vez. */
const TIP_KEY = 'conexiones-biblia-ayudas-cerradas';
function tipsClosed() { try { const a = JSON.parse(localStorage.getItem(TIP_KEY) || '[]'); return Array.isArray(a) ? a : []; } catch (_) { return []; } }
function tipsSave(a) { try { if (a.length) localStorage.setItem(TIP_KEY, JSON.stringify(a)); else localStorage.removeItem(TIP_KEY); } catch (_) { /* sin almacenamiento: solo por ahora */ } }
function tipsApply() {
  const c = tipsClosed();
  for (const d of document.querySelectorAll('.tip[data-tip]')) d.hidden = c.includes(d.dataset.tip);
  const b = document.getElementById('cfgTips'); if (b) b.hidden = !c.length;
}
function tipBox(k, title, text, cls) {
  const d = el('div', 'tip' + (cls ? ' ' + cls : '')), x = el('button', 'tip-x');
  d.dataset.tip = k; d.hidden = tipsClosed().includes(k);
  x.type = 'button'; x.setAttribute('aria-label', 'Cerrar esta ayuda'); x.title = 'Cerrar esta ayuda';
  x.innerHTML = '<svg class="xi" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>';
  d.append(el('p', 'tip-t', title), el('p', 'tip-d', text), x);
  return d;
}
function wireTips() {
  document.addEventListener('click', (e) => {
    const x = e.target.closest && e.target.closest('.tip-x'); if (!x) return;
    const d = x.closest('.tip'), k = d && d.dataset.tip; if (!k) return;
    const c = tipsClosed(); if (!c.includes(k)) c.push(k);
    tipsSave(c); tipsApply();
  });
  const b = document.getElementById('cfgTips');
  if (b) b.addEventListener('click', () => { tipsSave([]); tipsApply(); });
  tipsApply();
}
function wireCfg() {
  wireTips();""")

rep("    ['Ir arriba:', ' la flecha que aparece al subir en un texto largo ahora está más abajo, a un tercio de la pantalla, más a la mano del pulgar; con el teclado abierto, hasta abajo.'],\n"
    "    ['Buscar por libro y capítulo:', ' el libro abierto está dentro del buscador, en el extremo izquierdo.'],",
    "    ['Ir arriba:', ' la flecha que aparece al subir en un texto largo ahora está más abajo, a un tercio de la pantalla, más a la mano del pulgar; con el teclado abierto, hasta abajo.'],\n"
    "    ['Ayudas:', ' los textos de ayuda (Mis estudios, Memorizar, Apariencia y el interlineal) van en un recuadro con una × para cerrarlo. Si quieres verlos otra vez, en Mis ajustes: «Volver a mostrar las ayudas».'],")
open(out, 'w', encoding='utf-8').write(s)
print('ok')
