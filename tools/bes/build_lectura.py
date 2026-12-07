"""Datos del modo Lectura (data/lectura.json), con la numeración de la King James que usa la página:
- poesia: qué versículos son poesía (en la BES van con \\q1 o \\q2: Salmos, Proverbios, Job…), para mostrarlos en renglones.
  Tramos «inicio.largo» en base 36, separados por comas.
- titulos: en los 116 salmos con título, cuántas letras del versículo 1 son el título, en la RV1909 y en la BES, para mostrarlo
  aparte. En la BES se sabe exacto (\\d); en la RV1909 el título termina en el primer fin de oración (. ? !) seguido de mayúscula.
  «versículo.letrasRV.letrasBES» en base 36, separados por comas."""
import json, re, glob, unicodedata, sys
sys.path.insert(0, './bes')
W = '..'
src = open(f'{W}/scripts/bes/build_bes.py', encoding='utf-8').read()
ns = {}
exec(src[src.index('CODES ='):src.index('verses = {}')], {'re': re, 'json': json}, ns)   # CODES y clean(), sin volver a escribir bes.txt
CODES, clean = ns['CODES'], ns['clean']
kjv = json.load(open(f'{W}/kjv/en_kjv.json', encoding='utf-8-sig'))
idx, i = {}, 0
for b, bk in enumerate(kjv):
    for ci, ch in enumerate(bk['chapters']):
        for vi in range(len(ch)): idx[(b, ci + 1, vi + 1)] = i; i += 1
TOTAL = i
RV = open(f'{W}/build/data/rv1909.txt', encoding='utf-8').read().split('\n')
BE = open(f'{W}/build/data/bes.txt', encoding='utf-8').read().split('\n')
poem = bytearray(TOTAL); titles = {}
for f in sorted(glob.glob(f'{W}/bes_src/*.usfm')):
    txt = unicodedata.normalize('NFC', open(f, encoding='utf-8-sig').read())
    b = CODES.index(re.search(r'^\\id\s+(\S+)', txt, re.M).group(1))
    c = None; mark = 'p'; title = ''
    for line in txt.split('\n'):
        line = line.rstrip()
        mk = re.match(r'^\\(\S+)\s?(.*)$', line)
        if not mk: continue
        tag, rest = mk.group(1), mk.group(2)
        if tag == 'c': c = int(rest.split()[0]); mark = 'p'; title = ''; continue
        if tag == 'd': title = (title + ' ' + rest).strip(); continue
        if tag in ('q', 'q1', 'q2', 'q3'): mark = 'q'
        elif tag in ('p', 'm', 'pi', 'nb', 'pmo', 'li', 'li1'): mark = 'p'
        mv = re.match(r'^\\v\s+(\d+)', rest) if tag != 'v' else re.match(r'^(\d+)', rest)
        if not mv: continue
        k = idx.get((b, c, int(mv.group(1))))
        if k is None: continue
        if mark == 'q': poem[k] = 1
        if int(mv.group(1)) == 1 and title and CODES[b] == 'PSA':
            titles[k] = clean(title); title = ''
# títulos: letras del título dentro del versículo 1 (con el espacio que sigue)
tl = []
for k, t in sorted(titles.items()):
    be = BE[k]; nb = len(t) + 1 if be.startswith(t + ' ') else 0
    rv = RV[k]; m = re.search(r'[.?!]»?\s+(?=[¡¿«]?[A-ZÁÉÍÓÚÑ])', rv[:420])   # fin de oración seguido de mayúscula
    nr = m.end() if m else 0
    if nr and not 0.45 < nr / nb < 2.2: print('  revisar', k, nr, nb, '|', rv[:nr], '|', be[:nb])
    assert nb and nr, (k, t, be[:60], rv[:60])
    tl.append((k, nr, nb))
# tramos de poesía
spans, k = [], 0
while k < TOTAL:
    if poem[k]:
        s = k
        while k < TOTAL and poem[k]: k += 1
        spans.append((s, k - s))
    else: k += 1
b36 = lambda n: '0' if n == 0 else (b36(n // 36).lstrip('0') if n >= 36 else '') + '0123456789abcdefghijklmnopqrstuvwxyz'[n % 36]
out = {'poesia': ','.join(b36(s) + '.' + b36(n) for s, n in spans), 'titulos': ','.join('.'.join(b36(x) for x in t) for t in tl)}
open(f'{W}/build/data/lectura.json', 'w', encoding='utf-8').write(json.dumps(out, separators=(',', ':')))
print('versículos de poesía:', sum(poem), 'en', len(spans), 'tramos · títulos:', len(tl), '· bytes:', len(json.dumps(out)))
for k, nr, nb in tl[:3] + tl[-2:]:
    print(' ', k, '| RV:', RV[k][:nr], '| BES:', BE[k][:nb])
