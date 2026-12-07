"""Comprueba que medir una fila contraída o expandida da la misma respuesta, y que la cita mide más de 2 líneas."""
from playwright.sync_api import sync_playwright
import sys; sys.path.insert(0, '.')
from fontpeek import ctx, wait
BASE = 'http://127.0.0.1:8765/index.html'
JS = """(() => {
  const rows = [...document.querySelectorAll('#listBody .lv-row')]; let mism = [], minRatio = 9, peek = 0;
  for (const li of rows) {
    const t = li.querySelector('.lv-txt'), lh = parseFloat(getComputedStyle(t).lineHeight);
    li.classList.remove('open', 'trunc'); const c1 = t.scrollHeight > t.clientHeight + 2;
    const box = t.getBoundingClientRect();
    for (const m of t.querySelectorAll('mark')) for (const r of m.getClientRects()) if (r.top > box.top + 2.5 * lh && r.top + parseFloat(getComputedStyle(m).fontSize) * 0.06 < box.bottom - 0.05) peek++;
    li.classList.add('open'); const o1 = t.offsetHeight > lh * 3 + 2;
    const fh = li.querySelector('.lv-ref').getBoundingClientRect().height;
    li.classList.remove('open');
    if (getComputedStyle(li.querySelector('.lv-ref')).float === 'left') minRatio = Math.min(minRatio, fh / lh);
    if (c1 !== o1) mism.push(li.querySelector('a.lv-go').dataset.go + ' c' + +c1 + ' o' + +o1);
  }
  return [rows.length, mism, Math.round(minRatio * 100) / 100, peek];
})()"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w in (320, 360, 412, 1024):
        mob = w < 700
        c = ctx(b, viewport={'width': w, 'height': 800}, device_scale_factor=2, is_mobile=mob, has_touch=mob)
        pg = c.new_page(); pg.goto(BASE); pg.wait_for_timeout(1000)
        for tam in ('s', 'm', 'l', 'xl'):
            pg.evaluate(f"localStorage.setItem('conexiones-biblia-tamano', '{tam}')")
            for q in ('1-juan-4:1', 'mateo-5:3-8', 'romanos-8:28-30'):
                pg.goto(BASE + '#' + q); pg.reload(); wait(pg)
                pg.evaluate("document.querySelectorAll('#listBody .lv-more').forEach(b => b.click())"); pg.wait_for_timeout(400)
                r = pg.evaluate(JS)
                print(w, tam, q, 'filas', r[0], 'distintas', r[1], 'cita/línea mín', r[2], 'asoman', r[3])
        c.close()
    b.close()
