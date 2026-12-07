"""Realinea la RV1909 (numeracion propia) con la numeracion KJV que usa la pagina.

Uso: python3 -I align.py <spa-rv1909.usfx.xml> <en_kjv.json> <refs.bin> <salida.txt|-> [--report]

- Lee el texto RV1909 de eBible/open-bibles (USFX). Los versiculos que la edicion digital deja vacios o
  amontona en otro (numeracion distinta de la KJV) se realinean por longitud (estilo Gale-Church), pero SOLO dentro
  de ventanas alrededor de las anomalias. Fuera de ellas se conserva la correspondencia directa capitulo:versiculo.
- Salida: una linea por versiculo KJV (indice global 0..31101). Linea vacia = "incluido en el versiculo anterior".
"""
import json, math, re, statistics, struct, sys, unicodedata
import xml.etree.ElementTree as ET

usfx_path, kjv_path, refs_path, out_path = sys.argv[1:5]
REPORT = '--report' in sys.argv


def norm(t):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', t)).strip()


# ---------- estructura (KJV) ----------
raw = open(refs_path, 'rb').read()
nch = struct.unpack_from('<H', raw, 6)[0]
cv = list(raw[12:12 + nch])
kj = json.load(open(kjv_path, encoding='utf-8-sig'))
kjv, keys, chap_of, chap_first = [], [], [], []
ci = 0
book_of_chap, chap_no = [], []
for b, book in enumerate(kj):
    for c, ch in enumerate(book['chapters'], 1):
        chap_first.append(len(kjv))
        book_of_chap.append(b)
        chap_no.append(c)
        for v, t in enumerate(ch, 1):
            kjv.append(norm(t))
            keys.append((b, c, v))
            chap_of.append(ci)
        ci += 1
chap_first.append(len(kjv))
assert len(kjv) == 31102 and [len(ch) for bk in kj for ch in bk['chapters']] == cv
names = [b.get('name') or b.get('abbrev') for b in kj]

# ---------- RV1909 (USFX) ----------
data = open(usfx_path, 'rb').read()
assert b'<!ENTITY' not in data and b'<!DOCTYPE' not in data
root = ET.fromstring(data)
SKIP = {'f', 'x', 'fe', 'ef', 'rq', 'ide', 'h', 'toc', 'id', 'cl', 'mt'}
buf, st = {}, {'b': -1, 'c': 0, 'cur': None}


def add(s):
    if s and st['cur'] is not None:
        buf.setdefault(st['cur'], []).append(s)


def walk(e):
    t = e.tag
    if t == 'book':
        st['b'] += 1; st['c'] = 0; st['cur'] = None
    elif t == 'c':
        st['c'] = int(e.get('id')); st['cur'] = None
    elif t == 'v':
        st['cur'] = (st['b'], st['c'], int(re.match(r'\d+', e.get('id')).group()))
    elif t == 've':
        st['cur'] = None
    if t in SKIP:
        return
    add(e.text)
    for ch in e:
        walk(ch)
        add(ch.tail)


for b in root.iter('book'):
    walk(b)
usfx = {k: norm(''.join(v)) for k, v in buf.items()}
rv = [usfx.get(k, '') for k in keys]
assert not (set(usfx) - set(keys)), 'versiculos RV fuera de la estructura KJV'

# ---------- anomalias y ventanas ----------
ratios = [len(a) / max(len(b), 1) for a, b in zip(rv, kjv) if a]
C = statistics.median(ratios)
anom = set()
for i, (a, b) in enumerate(zip(rv, kjv)):
    if not a:
        anom.add(chap_of[i])
    elif len(a) > 1.8 * len(b) + 40 and len(a) >= 120:
        anom.add(chap_of[i])
wins = []
for c in sorted(anom):
    lo, hi = max(c - 1, 0), min(c + 1, nch - 1)
    # no cruzar libros
    while book_of_chap[lo] != book_of_chap[c]:
        lo += 1
    while book_of_chap[hi] != book_of_chap[c]:
        hi -= 1
    if wins and lo <= wins[-1][1] + 1 and book_of_chap[wins[-1][0]] == book_of_chap[c]:
        wins[-1][1] = max(wins[-1][1], hi)
    else:
        wins.append([lo, hi])
if '--all' in sys.argv:
    wins = []
    for b in range(len(kj)):
        cs = [c for c in range(nch) if book_of_chap[c] == b]
        wins.append([cs[0], cs[-1]])
print('mediana de razon de longitud ES/EN: %.3f | capitulos con anomalias: %d | ventanas: %d' % (C, len(anom), len(wins)))

# ---------- alineacion por longitud ----------
S2 = 8.0


def prior(a, b):
    if (a, b) == (1, 1): return 0.89
    if (a, b) == (1, 2): return 0.06
    if (a, b) == (2, 1): return 0.05
    if (a, b) == (2, 2): return 0.01
    if (a, b) == (3, 1): return 0.005
    if a == 1 and b >= 3: return 0.01 * (0.55 ** (b - 3))
    return 0.0


BEADS = [(1, 1), (1, 2), (2, 1), (2, 2), (3, 1)] + [(1, b) for b in range(3, 11)]


def bead_cost(la, lb, a, b):
    d = (la - C * lb) / math.sqrt(max(lb, 1) * S2)
    tail = max(math.erfc(abs(d) / math.sqrt(2)), 1e-12)
    return -math.log(tail) - math.log(prior(a, b))


BONUS = 0.0     # preferencia (en nats) por la correspondencia directa mismo capitulo:versiculo
OFF = 20


def align(rowsA, rowsB, idA, idB):
    """rowsA: textos RV (no vacios); rowsB: textos KJV. idA/idB: indices globales. Devuelve cuentas (i0,i1,j0,j1)."""
    m, n = len(rowsA), len(rowsB)
    la = [0]; lb = [0]
    for t in rowsA: la.append(la[-1] + len(t))
    for t in rowsB: lb.append(lb[-1] + len(t))
    W = 2 * OFF + 1
    INF = float('inf')
    D = [[INF] * W for _ in range(m + 1)]
    back = [[None] * W for _ in range(m + 1)]
    D[0][OFF] = 0.0
    for i in range(m + 1):
        Di = D[i]
        for d in range(W):
            cur = Di[d]
            if cur == INF: continue
            j = i + d - OFF
            if j < 0 or j > n: continue
            for a, b in BEADS:
                i2, j2 = i + a, j + b
                if i2 > m or j2 > n: continue
                d2 = d + (b - a)
                if d2 < 0 or d2 >= W: continue
                c = cur + bead_cost(la[i2] - la[i], lb[j2] - lb[j], a, b)
                if (a, b) == (1, 1) and idA[i] == idB[j]:
                    c -= BONUS
                if c < D[i2][d2]:
                    D[i2][d2] = c; back[i2][d2] = (i, d)
    dend = n - m + OFF
    assert 0 <= dend < W and D[m][dend] < INF, 'sin alineacion posible'
    beads = []
    i, d = m, dend
    while not (i == 0 and d == OFF):
        pi, pd = back[i][d]
        pj = pi + pd - OFF
        j = i + d - OFF
        beads.append((pi, i, pj, j))
        i, d = pi, pd
    return beads[::-1]


out = list(rv)  # por defecto: correspondencia directa capitulo:versiculo
MIN_RUN = 6     # un corrimiento sostenido de al menos 6 versiculos prueba una numeracion distinta (ruido: 1-3)


def ref(i):
    b, c, v = keys[i]
    return '%s %d:%d' % (names[b], c, v)


def runs_of(rep):
    """agrupa cuentas 1:1 consecutivas con el mismo corrimiento no nulo"""
    res, k = [], 0
    while k < len(rep):
        a0, a1, b0, b1 = rep[k]
        if a0 == a1 and b0 == b1:
            e = k
            while e + 1 < len(rep) and rep[e + 1][0] == rep[e + 1][1] and rep[e + 1][2] == rep[e + 1][3] \
                    and rep[e + 1][0] - rep[e + 1][2] == a0 - b0 and rep[e + 1][0] == rep[e][0] + 1:
                e += 1
            res.append((k, e))
            k = e + 1
        else:
            k += 1
    return res


accepted = 0
for lo, hi in wins:
    g0, g1 = chap_first[lo], chap_first[hi + 1]
    idxA = [i for i in range(g0, g1) if rv[i]]
    idxB = list(range(g0, g1))
    has_empty = any(not rv[i] for i in range(g0, g1))
    beads = align([rv[i] for i in idxA], [kjv[j] for j in idxB], idxA, idxB)
    rep = []
    for (i0, i1, j0, j1) in beads:
        same = (i1 - i0 == j1 - j0) and all(idxA[i0 + k] == idxB[j0 + k] for k in range(i1 - i0))
        if not same:
            rep.append((idxA[i0], idxA[i1 - 1], idxB[j0], idxB[j1 - 1], i0, i1, j0, j1))
    rr = [(r[0], r[1], r[2], r[3]) for r in rep]
    runs = runs_of(rr)
    longest = max([e - k + 1 for k, e in runs if rr[k][0] - rr[k][2] != 0] or [0])
    ok = bool(rep) and (longest >= MIN_RUN or has_empty)
    title = '%s %d-%d' % (names[book_of_chap[lo]], chap_no[lo], chap_no[hi])
    if REPORT and rep:
        print('\n== %s | no triviales=%d | corrimiento sostenido max=%d | vacios=%s | %s' % (title, len(rep), longest, has_empty, 'ACEPTADA' if ok else 'rechazada (identidad)'))
        k = 0
        shown = {k0: e for k0, e in runs}
        while k < len(rr):
            a0, a1, b0, b1 = rr[k]
            if k in shown:
                e = shown[k]
                print('  CORRIMIENTO %+d: RV %s .. %s -> KJV %s .. %s  (%d)' % (a0 - b0, ref(rr[k][0]), ref(rr[e][0]), ref(rr[k][2]), ref(rr[e][2]), e - k + 1))
                k = e + 1
            else:
                print('  FUSION RV %s%s -> KJV %s%s' % (ref(a0), '' if a0 == a1 else '..' + ref(a1), ref(b0), '' if b0 == b1 else '..' + ref(b1)))
                k += 1
    if not ok or '--all' in sys.argv:
        continue
    accepted += 1
    for i in range(g0, g1):
        out[i] = ''
    for (i0, i1, j0, j1) in beads:
        if i1 - i0 == j1 - j0:
            for k in range(i1 - i0):
                out[idxB[j0 + k]] = rv[idxA[i0 + k]]
        else:
            out[idxB[j0]] = ' '.join(rv[idxA[x]] for x in range(i0, i1))

empty = sum(1 for t in out if not t)
print('\nVentanas aceptadas: %d | versiculos sin texto propio tras alinear (incluidos en el anterior): %d' % (accepted, empty))
if out_path != '-':
    with open(out_path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out))
    print('Escrito', out_path)
