#!/usr/bin/env python3
"""Parte data/bes.txt y data/rv1909.txt en un archivo por libro (data/bes/01.txt … 66.txt) y deja en
../chv.b64 los versículos de cada capítulo (1189 bytes en base64) para ponerlos en la página.
Uso: python3 split_books.py CARPETA_BUILD"""
import base64, os, re, struct, sys

root = sys.argv[1]
page = open(os.path.join(root, 'index.html'), encoding='utf-8').read()
chaps = [int(n) for n in re.findall(r"\['[^']*','[^']*','[^']*',\d,(\d+)\]", page[page.index('const BOOKS'):page.index('const NB =')])]
assert len(chaps) == 66 and sum(chaps) == 1189, (len(chaps), sum(chaps))

raw = base64.b64decode(open(os.path.join(root, 'data/refs.b64.txt')).read().strip())
assert struct.unpack_from('<I', raw, 0)[0] == 0x46455258
chv = raw[12:12 + 1189]
total = sum(chv)
print('versículos', total)

starts, c, v = [], 0, 0
for b, n in enumerate(chaps):
    starts.append(v)
    v += sum(chv[c:c + n]); c += n
starts.append(v)
assert v == total

for name in ('bes', 'rv1909'):
    text = open(os.path.join(root, 'data', name + '.txt'), encoding='utf-8').read()
    assert not text.endswith('\n')
    lines = text.split('\n')
    assert len(lines) == total, (name, len(lines))
    d = os.path.join(root, 'data', name)
    os.makedirs(d, exist_ok=True)
    parts = []
    for b in range(66):
        part = '\n'.join(lines[starts[b]:starts[b + 1]])
        parts.append(part)
        with open(os.path.join(d, '%02d.txt' % (b + 1)), 'w', encoding='utf-8', newline='') as f:
            f.write(part)
    assert '\n'.join(parts) == text
    sizes = [len(p.encode('utf-8')) for p in parts]
    print(name, 'archivos', len(parts), 'min', min(sizes), 'max', max(sizes), 'total', sum(sizes))

open('../chv.b64', 'w').write(base64.b64encode(chv).decode())
print('chv.b64', len(base64.b64encode(chv)))
