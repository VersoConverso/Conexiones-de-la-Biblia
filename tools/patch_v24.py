"""v24: sin el texto bajo el título."""
SRC = '../index.v23_published.html'
DST = '../build/index.html'
h = open(SRC, encoding='utf-8').read()
def rep(old, new):
    global h
    assert h.count(old) == 1, old[:80]
    h = h.replace(old, new)
rep('    <p class="lede">Referencias cruzadas de toda la Biblia, con el texto de la Reina-Valera 1909.</p>\n', '')
rep('.lede { margin: 0; max-width: 66ch; color: var(--ink-2); font-size: 15px; }\n', '')
rep('.has-res .lede { display: none; }\n', '')
rep('h1 { font: 600 clamp(32px, 4.8vw, 48px)/1.02 var(--font-display); letter-spacing: -0.01em; margin: 0 0 8px; text-wrap: balance; }',
    'h1 { font: 600 clamp(32px, 4.8vw, 48px)/1.02 var(--font-display); letter-spacing: -0.01em; margin: 0; text-wrap: balance; }')
assert 'lede' not in h
open(DST, 'w', encoding='utf-8').write(h)
print('ok', len(h.encode('utf-8')))
