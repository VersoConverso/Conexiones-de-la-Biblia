"""Genera los íconos de la app (franja dorada) en la carpeta dada: icon.svg, icon-192/512, icon-maskable-512, apple-touch-icon, favicon-32.
También imprime el <svg> en línea para el encabezado de la página."""
import sys, os
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
INK, GOLD, PAGE = '#191919', '#e3a72f', '#f1ede4'
LT = 'M256,352 C228,333 158,322 100,328'; RT = 'M256,352 C284,333 354,322 412,328'
PG = f'{LT} L100,392 C158,386 228,394 256,414 Z {RT} L412,392 C354,386 284,394 256,414 Z'
ARCS = ('<path d="M118,324.7 A64,44 0 0 1 246,344.4" fill="none" stroke="#e76624" stroke-width="24" stroke-linecap="round"/>'
        '<path d="M150,324.7 A124,150 0 0 1 398,324.9" fill="none" stroke="#338ced" stroke-width="24" stroke-linecap="round"/>'
        '<path d="M300,333 A35,32 0 0 1 370,324.5" fill="none" stroke="#00a888" stroke-width="24" stroke-linecap="round"/>')
def mark(cid, scale=1.0):
    return (f'<g transform="translate(256,256) scale({scale}) translate(-256,-291)">'
            f'<path d="M100,328 L72.96,349.97 L72.96,415.66 C158,407.97 226,417.66 256,442.73 C286,417.66 354,407.97 439.04,415.66 L439.04,349.97 L412,328 C354,322 284,333 256,352 C228,333 158,322 100,328 Z" fill="{GOLD}"/>'
            f'<defs><clipPath id="{cid}"><path d="{PG}"/></clipPath></defs><path d="{PG}" fill="{PAGE}"/>'
            f'<g clip-path="url(#{cid})"><path d="{LT}" fill="none" stroke="{INK}" stroke-width="7.475"/><path d="{RT}" fill="none" stroke="{INK}" stroke-width="7.475"/>'
            f'<rect x="253.907" y="340" width="4.186" height="90" fill="{INK}"/></g>{ARCS}</g>')
TILE = f'<rect width="512" height="512" rx="114" fill="{INK}"/>' + mark('pg')
icon = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">' + TILE + '</svg>'
full = lambda s: f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" fill="{INK}"/>' + mark('pg', s) + '</svg>'
open(os.path.join(OUT, 'icon.svg'), 'w').write(icon)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for name, svg, px, transp in [('icon-512', icon, 512, True), ('icon-192', icon, 192, True), ('favicon-32', icon, 32, True),
                                  ('icon-maskable-512', full(0.8), 512, False), ('apple-touch-icon', full(0.9), 180, False)]:
        pg = b.new_page(viewport={'width': px, 'height': px})
        pg.set_content('<html><body style="margin:0;background:transparent">' + svg.replace('<svg ', f'<svg width="{px}" height="{px}" ') + '</body></html>')
        pg.screenshot(path=os.path.join(OUT, name + '.png'), omit_background=transp); pg.close()
print('<svg class="brand-ic" viewBox="0 0 512 512" aria-hidden="true" focusable="false">' + f'<rect width="512" height="512" rx="114" fill="{INK}"/>' + mark('brandPg') + '</svg>')
