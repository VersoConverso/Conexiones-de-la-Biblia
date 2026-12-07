#!/usr/bin/env python3
"""Mide cuánto tarda en verse el texto al abrir la app (Lectura) en un teléfono lento.
Uso: python3 perf.py URL [veces]
  A: primera visita, red lenta (200 KB/s, 150 ms) y CPU 4x más lenta
  B: datos ya bajados (red rápida) y CPU 4x más lenta: lo que cuesta procesar
  C: primera visita con un enlace a Estudio (#juan-3:16), red lenta y CPU 4x
  D: primera visita con un enlace de Memorizar (Hebreos 4:12), red lenta y CPU 4x"""
import asyncio, sys, statistics
from playwright.async_api import async_playwright

URL = sys.argv[1]
N = int(sys.argv[2]) if len(sys.argv) > 2 else 2

INIT = r"""
(() => {
  window.__perf = { lt: 0, ltN: 0 };
  try {
    new PerformanceObserver((l) => { for (const e of l.getEntries()) { window.__perf.lt += Math.max(0, e.duration - 50); window.__perf.ltN++; } })
      .observe({ type: 'longtask', buffered: true });
  } catch (_) {}
  const mark = () => {
    const p = window.__perf;
    if (!p.text) { const v = document.querySelector('#listBody .rd-v'); if (v && v.textContent.length > 20) p.text = performance.now(); }
    if (!p.mz) { const t = document.getElementById('mzTx'); if (t && t.textContent.length > 30) p.mz = performance.now(); }
    if (!p.est) { const g = document.querySelector('#listBody .ls-grp .lv, #listBody .ls-grp'); if (g && document.querySelector('#listBody .ls-grp')) p.est = performance.now(); }
  };
  new MutationObserver(mark).observe(document, { subtree: true, childList: true, characterData: true });
})();
"""


async def run(b, scen):
    ctx = await b.new_context(viewport={'width': 400, 'height': 800}, service_workers='block')
    await ctx.add_init_script(INIT)
    if scen == 'C':
        await ctx.add_init_script("try{localStorage.setItem('conexiones-biblia-modo','estudio')}catch(_){}")
    p = await ctx.new_page()
    cdp = await ctx.new_cdp_session(p)
    await cdp.send('Network.enable')
    await cdp.send('Network.setCacheDisabled', {'cacheDisabled': True})
    if scen in ('A', 'C', 'D'):
        await cdp.send('Network.emulateNetworkConditions', {'offline': False, 'latency': 150,
                       'downloadThroughput': 200 * 1024, 'uploadThroughput': 100 * 1024})
    await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
    got = {}
    p.on('response', lambda r: got.__setitem__(r.url.split('/')[-1], 1))
    url = URL + ('#juan-3:16' if scen == 'C' else open('../mzhash.txt').read() if scen == 'D' else '')
    await p.goto(url, wait_until='commit')
    key = {'C': 'est', 'D': 'mz'}.get(scen, 'text')
    for _ in range(1200):
        v = await p.evaluate('window.__perf && window.__perf.' + key)
        if v:
            break
        await asyncio.sleep(0.1)
    perf = await p.evaluate('window.__perf')
    nav = await p.evaluate("(() => { const n = performance.getEntriesByType('navigation')[0]; return n ? n.domContentLoadedEventEnd : 0 })()")
    await asyncio.sleep(0.3)
    files = sorted(k for k in got if k.endswith('.txt') or k.endswith('.json'))
    await ctx.close()
    return perf.get(key) or -1, nav, perf['lt'], files


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for scen in (sys.argv[3].split(',') if len(sys.argv) > 3 else ('A', 'B', 'C', 'D')):
            ts, ds, ls = [], [], []
            for _ in range(N):
                t, d, lt, files = await run(b, scen)
                ts.append(t); ds.append(d); ls.append(lt)
            print('%s  texto=%6.0f ms  DOMContentLoaded=%6.0f ms  bloqueo=%5.0f ms  (%s)' % (
                scen, statistics.median(ts), statistics.median(ds), statistics.median(ls), ' '.join(files)), flush=True)
        await b.close()

asyncio.run(main())
