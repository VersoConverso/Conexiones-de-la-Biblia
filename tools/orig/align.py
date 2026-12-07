"""Qué palabras del texto español traducen cada palabra hebrea o griega, para resaltarlas en la concordancia.
No hay una alineación hecha para la RV1909 ni para la BES, así que se aprende de toda la Biblia: modelo 1 de IBM
(EM sobre pares versículo original–versículo español; en el español, la misma raíz de 5 letras que usa la página).
Cada palabra española se une con la palabra original que mejor la explica en su versículo (alineación de Viterbi).
Sale, para cada número Strong, en el mismo orden que concH/concG: los índices de las palabras españolas de cada
versículo donde aparece (tal como la página las cuenta: /[\\p{L}\\p{N}]+/gu), uno por versículo, en base 36.
  data/orig/alH-rv.txt, alG-rv.txt (RV1909) y alH-bes.txt, alG-bes.txt (BES)"""
import json, re, sys, unicodedata, collections, time
import numpy as np
W = '..'; O = f'{W}/scripts/orig'; D = f'{W}/build/data'
T = json.load(open(f'{O}/_tmp_ids.json', encoding='utf-8'))
idlist = T['idlist']; NH = sum(1 for s in idlist if s[0] == 'H')
B = json.load(open(f'{O}/_tmp_books.json', encoding='utf-8'))
kjv = json.load(open(f'{W}/kjv/en_kjv.json', encoding='utf-8-sig'))
vbook = []
for bi, bk in enumerate(kjv): vbook += [bi] * sum(len(ch) for ch in bk['chapters'])
TOTAL = len(vbook); assert TOTAL == 31102
TOK = re.compile(r'[^\W_]+')
def stem(w):
    w = unicodedata.normalize('NFD', w.lower()); w = ''.join(c for c in w if not unicodedata.combining(c))
    if len(w) > 4 and w.endswith('s'): w = w[:-1]
    return w[:5] if len(w) > 5 else w
import snowballstemmer
_SB = snowballstemmer.stemmer('spanish')
def plain(w):
    w = unicodedata.normalize('NFD', w.lower()); return ''.join(c for c in w if not unicodedata.combining(c))
_SBC = {}
def sbstem(w):
    r = _SBC.get(w)
    if r is None: r = _SBC[w] = _SB.stemWord(plain(w))
    return r
OPT = {'stem': 'snow', 'alpha': 0.01, 'iters': 6, 'grow': 'grow', 'final': True, 'tau': 0.7, 'delta': 0.05, 'tau_final': 0.0}
def keyof(i):
    s = idlist[i]
    n = int(s[1:5])
    if s[0] == 'H' and n >= 9000: return s[:5], None          # prefijo o sufijo: se alinea, pero no tiene concordancia
    b = s[0] + str(n)
    return b, b
# palabras originales de cada versículo: (clave, número Strong o None)
src_v = [[] for _ in range(TOTAL)]
for bi in range(66):
    for vs, ws in B[str(bi)].items():
        v = int(vs)
        for w in ws:
            if bi < 39:
                for x in w[2]: src_v[v].append(keyof(x if x >= 0 else -1 - x))
            else: src_v[v].append(keyof(w[2]))

def units_for(lines, joined):
    """filas del texto: en la RV1909, una fila puede juntar varios versículos (como rowAt en la página)"""
    out = []
    v = 0
    while v < TOTAL:
        if not lines[v]: v += 1; continue
        e = v + 1
        while e < TOTAL and not lines[e] and (not joined or e - v < 14): e += 1
        out.append((v, e - 1))
        v = e
    return out

LAM, P0 = 4.0, 0.2
from scipy.special import digamma
def em(src, tgt, grp, spos, tpos, mlen, nlen, NS, NT, iters=None):
    iters = iters or OPT['iters']; al = OPT['alpha']
    """modelo 1 de IBM con preferencia por la diagonal (como fast_align): las palabras tienden a ir en el mismo orden"""
    keys = src * NT + tgt
    uk, pidx = np.unique(keys, return_inverse=True); psrc = uk // NT
    del keys
    G = int(grp[-1]) + 1
    e = np.where(spos > 0, np.exp(-LAM * np.abs(spos / np.maximum(mlen, 1) - tpos / nlen)), 0.0)
    Z = np.bincount(grp, weights=e, minlength=G)
    prior = np.where(spos == 0, P0, (1 - P0) * e / np.maximum(Z[grp], 1e-300))
    del e
    t = np.ones(len(uk))
    for it in range(iters):
        p = t[pidx] * prior
        den = np.bincount(grp, weights=p, minlength=G)
        post = p / den[grp]
        cnt = np.bincount(pidx, weights=post, minlength=len(uk))
        tot = np.bincount(psrc, weights=cnt, minlength=NS)
        if al: t = np.exp(digamma(cnt + al) - digamma(tot[psrc] + al * NT))   # bayesiano variacional (como fast_align -v)
        else: t = cnt / tot[psrc]
    p = t[pidx] * prior
    # la fuente con mayor probabilidad en cada grupo (la primera si hay empate)
    order = np.lexsort((-p, grp))
    first = order[np.r_[True, grp[order][1:] != grp[order][:-1]]]
    den = np.bincount(grp, weights=p, minlength=G)
    return spos[first], p[first] / den[grp[first]]      # la mejor fuente y su probabilidad (entre 0 y 1)

def pairs(U, a_of, b_of):
    """filas (palabra destino × palabras fuente del mismo versículo, con la «nula» en la posición 0)"""
    S, Tg, Gp, Sp, Tp, M, N = [], [], [], [], [], [], []
    g = 0
    for u in U:
        A, Bt = a_of(u), b_of(u)                         # A: fuentes (sin la nula), Bt: destinos
        m, n = len(A), len(Bt)
        if not n: continue
        src = np.array([0] + A, dtype=np.int64)
        S.append(np.tile(src, n)); Tg.append(np.repeat(np.array(Bt, dtype=np.int64), m + 1))
        Gp.append(np.repeat(np.arange(g, g + n, dtype=np.int64), m + 1))
        Sp.append(np.tile(np.arange(m + 1, dtype=np.float64), n)); Tp.append(np.repeat(np.arange(1, n + 1, dtype=np.float64), m + 1))
        M.append(np.full(n * (m + 1), m, dtype=np.float64)); N.append(np.full(n * (m + 1), n, dtype=np.float64))
        g += n
    c = np.concatenate
    return c(S), c(Tg), c(Gp), c(Sp), c(Tp), c(M), c(N)

def run(ver):
    t0 = time.time()
    lines = open(f'{D}/{"rv1909" if ver == "rv" else "bes"}.txt', encoding='utf-8').read().split('\n')
    assert len(lines) == TOTAL
    units = units_for(lines, ver == 'rv')
    skey, tkey = {'∅': 0}, {'∅': 0}
    U = []                       # (s, e, fuentes [(id, strong, versículo)], palabras [id de raíz], raíces)
    for s, e in units:
        src = []
        for v in range(s, e + 1):
            for k, b in src_v[v]:
                if k not in skey: skey[k] = len(skey)
                src.append((skey[k], b, v))
        toks = TOK.findall(lines[s]); tg = []; st_ = []
        for w in toks:
            st = sbstem(w) if OPT['stem'] == 'snow' else stem(w)
            if st not in tkey: tkey[st] = len(tkey)
            tg.append(tkey[st]); st_.append(plain(w))
        U.append((s, e, src, tg, st_))
    NS, NT = len(skey), len(tkey)
    # asociación en toda la Biblia (coeficiente de Dice): ¿esta palabra original y esta raíz suelen ir en los mismos versículos?
    inv_f, inv_e = collections.defaultdict(set), collections.defaultdict(set)
    for u, (s, e, src, tg, st_) in enumerate(U):
        for x in {x[0] for x in src}: inv_f[x].add(u)
        for x in set(tg): inv_e[x].add(u)
    _dc = {}
    def dice(a, b):
        k = (a, b)
        if k not in _dc:
            fa, eb = inv_f[a], inv_e[b]
            _dc[k] = 2 * len(fa & eb if len(fa) < len(eb) else eb & fa) / (len(fa) + len(eb))
        return _dc[k]
    DELTA = OPT['delta']
    print(f'{ver}: {len(U)} filas, {NS} palabras originales, {NT} raíces · {time.time() - t0:.0f} s', flush=True)
    # ida: cada palabra española busca su palabra original; vuelta: cada palabra original busca su palabra española
    f, fp = em(*pairs(U, lambda u: [x[0] for x in u[2]], lambda u: u[3]), NS, NT)
    print(f'  ida · {time.time() - t0:.0f} s', flush=True)
    r, rp = em(*pairs(U, lambda u: u[3], lambda u: [x[0] for x in u[2]]), NT, NS)
    print(f'  vuelta · {time.time() - t0:.0f} s', flush=True)
    # simetrizar: lo que coincide en las dos direcciones, y se crece a las vecinas (grow, sin diagonales)
    res = collections.defaultdict(set); cnt = collections.defaultdict(collections.Counter)
    fi = ri = 0
    NB = ((-1, 0), (0, -1), (1, 0), (0, 1)) + (((-1, -1), (-1, 1), (1, -1), (1, 1)) if OPT['grow'] == 'diag' else ())
    for s, e, src, tg, st_ in U:
        n, m = len(tg), len(src)
        af = f[fi:fi + n]; afp = fp[fi:fi + n]; fi += n   # cada dirección solo tiene los versículos con palabras de su lado
        ar = r[ri:ri + m]; arp = rp[ri:ri + m]; ri += m
        if not n or not m: continue
        F = {(int(af[j]) - 1, j) for j in range(n) if af[j] > 0}
        R = {(i, int(ar[i]) - 1) for i in range(m) if ar[i] > 0}
        A = F & R
        if s in OPT.get('debug', ()):
            print('  F', sorted((src[i][1] or '·', TOK.findall(lines[s])[j]) for i, j in F))
            print('  R', sorted((src[i][1] or '·', TOK.findall(lines[s])[j]) for i, j in R))
        # para crecer, solo enlaces de una dirección con bastante seguridad
        tau = OPT['tau']
        Un = {(i, j) for (i, j) in F if afp[j] >= tau} | {(i, j) for (i, j) in R if arp[i] >= tau} | A
        tf = OPT['tau_final']
        Uf = {(i, j) for (i, j) in F if afp[j] >= tf} | {(i, j) for (i, j) in R if arp[i] >= tf}
        ai = {i for i, _ in A}; aj = {j for _, j in A}
        added = True
        while added:
            added = False
            for (i, j) in sorted(A):
                for di, dj in NB:
                    p = (i + di, j + dj)
                    if p in Un and p not in A and st_[p[1]] not in STOP and (p[0] not in ai or p[1] not in aj) and dice(src[p[0]][0], tg[p[1]]) >= DELTA:
                        A.add(p); ai.add(p[0]); aj.add(p[1]); added = True
        if OPT['final']:                                  # final-and: enlaces de una sola dirección entre palabras sin pareja
            for (i, j) in sorted(Uf - A):
                if i not in ai and j not in aj and st_[j] not in STOP and dice(src[i][0], tg[j]) >= DELTA:
                    A.add((i, j)); ai.add(i); aj.add(j)
        for i, j in A:
            _, b, v = src[i]
            if b: res[(b, v)].add(j); cnt[b][st_[j]] += 1
    # las palabras de función (artículos, preposiciones, «y», «que»…) solo se resaltan
    # si son la traducción habitual de esa palabra original (por ejemplo, el artículo griego)
    stems = {}
    for s, e, src, tg, st_ in U: stems[s] = st_
    row = {}
    for s, e, *_ in U:
        for v in range(s, e + 1): row[v] = s
    # una palabra de función (artículo, preposición, «y», «que»…) solo entra si las dos direcciones la eligieron
    # (nunca al crecer) y es una traducción frecuente de esa palabra original, como «que» para כִּי o «en» para ἐν
    ok = {b: {w for w, k in c.items() if w in STOP and k >= SHARE * sum(c.values())} for b, c in cnt.items()}
    func = {b for b, w in ok.items() if w}
    out = {}
    for (b, v), js in res.items():
        st_ = stems[row[v]]
        keep = {j for j in js if st_[j] not in STOP or st_[j] in ok[b]}
        if keep: out[(b, v)] = keep
    assert fi == len(f) and ri == len(r), (fi, len(f), ri, len(r))
    print(f'  listo · {time.time() - t0:.0f} s · {len(func)} palabras de función', flush=True)
    return out, cnt, func

SHARE = 0.04
STOP = set('el la lo los las un una uno unos unas de del al a en y e o u ni que con por para se su sus le les me te nos os mi mis tu tus'.split())

def b36(n):
    d = '0123456789abcdefghijklmnopqrstuvwxyz'; s = ''
    while True:
        s = d[n % 36] + s; n //= 36
        if not n: return s
def write(ver, res):
    for t in 'HG':
        lex = json.load(open(f'{D}/orig/lex{t}.json', encoding='utf-8'))
        conc = open(f'{D}/orig/conc{t}.txt', encoding='utf-8').read().split('\n')
        out, n_ent, n_hit = [], 0, 0
        for k, (strong, _, _) in enumerate(lex['base']):
            acc, ent = 0, []
            for d in conc[k].split(',') if conc[k] else []:
                acc += int(d, 36)
                toks = sorted(res.get((strong, acc), ()))
                n_ent += 1; n_hit += bool(toks)
                ent.append('.'.join(b36(j) for j in toks))
            out.append(','.join(ent))
        open(f'{D}/orig/al{t}-{ver}.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
        print(f'  al{t}-{ver}.txt: {n_hit}/{n_ent} versículos con palabra resaltada ({100 * n_hit / max(1, n_ent):.1f} %)')

if __name__ == '__main__':
    import pickle
    for ver in (sys.argv[1:] or ['rv', 'bes']):
        res, cnt, func = run(ver)
        write(ver, res)
        pickle.dump((res, cnt, func), open(f'/tmp/align_{ver}.pkl', 'wb'))
