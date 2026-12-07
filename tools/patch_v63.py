r"""v63 (sin publicar todavía): si debajo del versículo que se estudia se ve su nota o «En tu estudio», un título marca
dónde empiezan sus conexiones (solo si están desplegadas); la nota y «En tu estudio» tienen una × para ocultarlas, y sin
ninguna de las dos, el título ya no aparece."""
import os
W = '..'
s = open(f'{W}/index.v62_published.html', encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:160])
    s = s.replace(old, new)

# ================= estilos =================
rep('''.lv-ntp .lv-note { margin: 0; }
.lv-ntp .lv-nt { display: block; overflow: visible; }
.lv-plab { margin: 0 0 6px; font: 600 calc(12px * var(--fsr))/1.3 var(--font-body); color: var(--ink-2); }''',
'''.lv-nbox { display: flex; align-items: flex-start; border-left: 3px solid var(--mkc, var(--axis)); border-radius: 0 6px 6px 0; background: var(--grid); }
.lv-ntp .lv-note { flex: 1 1 auto; min-width: 0; margin: 0; border: 0; border-radius: 0; background: none; }
.lv-ntp .lv-nt { display: block; overflow: visible; }
.lv-plab { margin: 0 0 6px; font: 600 calc(12px * var(--fsr))/1.3 var(--font-body); color: var(--ink-2); }
.lv-phd { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin: 0 0 6px; }
.lv-phd .lv-plab { margin: 0; }
/* la × que oculta la nota o «En tu estudio» */
.lv-px { flex: none; display: inline-flex; align-items: center; justify-content: center; width: 30px; height: 30px; padding: 0; border: 0; border-radius: 6px; background: none; color: var(--ink-2); cursor: pointer; }
.lv-px .xi { width: 16px; height: 16px; }
@media (hover: hover) { .lv-px:hover { color: var(--ink); background: rgba(127, 127, 127, 0.14); } }
.lv-nbox .lv-px { margin: 2px 2px 0 0; }
.lv-phd .lv-px { margin: -6px 2px -6px 0; }   /* alineada con la × de la nota */
/* dónde empiezan las conexiones, si arriba hay nota o estudios (solo desplegadas) */
.lv-clab { margin: 12px 0 2px; font: 600 calc(12px * var(--fsr))/1.3 var(--font-body); color: var(--ink-2); }
.ls-grp.closed > .lv-clab { display: none; }''')
rep('''.ls-grp.lv > .ls-box { padding-left: 20px; }''', '''.ls-grp.lv > .ls-box, .ls-grp.lv > .lv-clab { padding-left: 20px; }''')
rep('''  .ls-grp.lv > .ls-box { padding-left: 14px; }''', '''  .ls-grp.lv > .ls-box, .ls-grp.lv > .lv-clab { padding-left: 14px; }''')

# ================= los paneles, con su × =================
rep('''function lvNotePanel(v) {
  const p = el('div', 'lv-ntp'), b = el('button', 'lv-note'); b.type = 'button'; b.dataset.v = String(v);
  b.append(el('span', 'lv-ni', '✎'), el('span', 'lv-nt'));
  p.append(b);
  return p;
}''', '''function lvHideBtn(v, label) {                         /* la × que oculta la nota o «En tu estudio» */
  const x = el('button', 'lv-px'); x.type = 'button'; x.dataset.v = String(v); x.innerHTML = XI_SVG; x.setAttribute('aria-label', label); x.title = label;
  return x;
}
function lvNotePanel(v) {
  const p = el('div', 'lv-ntp'), bx = el('div', 'lv-nbox'), b = el('button', 'lv-note'); b.type = 'button'; b.dataset.v = String(v);
  b.append(el('span', 'lv-ni', '✎'), el('span', 'lv-nt'));
  bx.append(b, lvHideBtn(v, 'Ocultar la nota'));
  p.append(bx);
  return p;
}''')
rep('''  p.append(el('p', 'lv-plab', sts.length === 1 ? 'En tu estudio' : 'En tus estudios'));''',
    '''  const hd = el('div', 'lv-phd'); hd.append(el('p', 'lv-plab', sts.length === 1 ? 'En tu estudio' : 'En tus estudios'), lvHideBtn(v, 'Ocultar en qué estudios está'));
  p.append(hd);''')
# el título de las conexiones
rep('''      np.querySelector('.lv-note').setAttribute('aria-label', 'Tu nota en ' + refText(v, 0) + ': ' + n + ' (toca para cambiarla)');
    } else if (np) np.remove();''', '''      np.querySelector('.lv-note').setAttribute('aria-label', 'Tu nota en ' + refText(v, 0) + ': ' + n + ' (toca para cambiarla)');
    } else if (np) np.remove();
    let cl = g ? g.querySelector(':scope > .lv-clab') : null;   /* dónde empiezan sus conexiones, si arriba se ve su nota o sus estudios */
    if ((ntOn || stOn) && g) {
      if (!cl) { cl = el('p', 'lv-clab', 'Conexiones de ' + refText(v, 0)); const bx = g.querySelector(':scope > .ls-box'); if (bx) bx.before(cl); else g.append(cl); }
    } else if (cl) cl.remove();''')
# tocar la ×
rep('''  const lt = t.closest('.lv-sb, .lv-nb'); if (lt) { lvToggle(lt); return; }''',
    '''  const lt = t.closest('.lv-sb, .lv-nb'); if (lt) { lvToggle(lt); return; }
  const px = t.closest('.lv-px');
  if (px) {                                             /* la × de la nota o de «En tu estudio»: la oculta (como su botón de arriba) */
    const v = +px.dataset.v, st = !!px.closest('.lv-stp');
    (st ? lvStOpen : lvNtOpen).delete(v); mkPaintV(v);
    const hb = $('listBody').querySelector('.ls-grp[data-v="' + v + '"] > .lv-head ' + (st ? '.lv-sb' : '.lv-nb')); if (hb) hb.focus({ preventScroll: true });
    return;
  }''')

open(f'{W}/build/index.html.tmp', 'w', encoding='utf-8').write(s); os.replace(f'{W}/build/index.html.tmp', f'{W}/build/index.html')
print('ok')
