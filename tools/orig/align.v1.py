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

def run(ver):
    t0 = time.time()
    lines = open(f'{D}/{"rv1909" if ver == "rv" else "bes"}.txt', encoding='utf-8').read().split('\n')
    assert len(lines) == TOTAL
    units = units_for(lines, ver == 'rv')
    skey, tkey = {'∅': 0}, {}
    U = []                                               # (s, e, fuentes [(id, strong, versículo)], palabras [id de raíz])
    for s, e in units:
        src = [(0, None, -1)]
        for v in range(s, e + 1):
            for k, b in src_v[v]:
                if k not in skey: skey[k] = len(skey)
                src.append((skey[k], b, v))
        toks = TOK.findall(lines[s])
        tg = []
        for w in toks:
            st = stem(w)
            if st not in tkey: tkey[st] = len(tkey)
            tg.append(tkey[st])
        U.append((s, e, src, tg))
    NS, NT = len(skey), len(tkey)
    # filas: por cada palabra española, una por cada palabra original del versículo (y la «nula»)
    rs, rt, grp, spos = [], [], [], []
    g = 0
    for s, e, src, tg in U:
        a, b = len(src), len(tg)
        if not b: continue
        S = np.fromiter((x[0] for x in src), dtype=np.int64, count=a)
        rs.append(np.tile(S, b)); rt.append(np.repeat(np.array(tg, dtype=np.int64), a))
        grp.append(np.repeat(np.arange(g, g + b, dtype=np.int64), a)); spos.append(np.tile(np.arange(a, dtype=np.int32), b))
        g += b
    rs = np.concatenate(rs); rt = np.concatenate(rt); grp = np.concatenate(grp); spos = np.concatenate(spos)
    keys = rs * NT + rt
    uk, pidx = np.unique(keys, return_inverse=True)
    psrc = uk // NT
    del keys
    print(f'{ver}: {len(U)} filas, {NS} palabras originales, {NT} raíces, {len(rs):,} pares, {len(uk):,} distintos · {time.time() - t0:.0f} s', flush=True)
    t = np.ones(len(uk))
    for it in range(6):
        p = t[pidx]
        den = np.bincount(grp, weights=p, minlength=g)
        post = p / den[grp]
        cnt = np.bincount(pidx, weights=post, minlength=len(uk))
        tot = np.bincount(psrc, weights=cnt, minlength=NS)
        t = cnt / tot[psrc]
        print(f'  EM {it + 1} · {time.time() - t0:.0f} s', flush=True)
    # Viterbi: la palabra original que mejor explica cada palabra española
    p = t[pidx]
    starts = np.flatnonzero(np.r_[True, grp[1:] != grp[:-1]])
    mx = np.maximum.reduceat(p, starts)
    ismax = p >= mx[grp] - 1e-15
    first = np.flatnonzero(ismax)
    gfirst, at = np.unique(grp[first], return_index=True)
    best_pos = spos[first[at]]; best_p = p[first[at]]
    # por número Strong y versículo: índices de las palabras españolas que lo traducen
    res = collections.defaultdict(set)
    gi = 0
    for s, e, src, tg in U:
        for j in range(len(tg)):
            sp = best_pos[gi]; pr = best_p[gi]; gi += 1
            if sp == 0 or pr < 0.02: continue
            _, b, v = src[sp]
            if b: res[(b, v)].add(j)
    print(f'  listo · {time.time() - t0:.0f} s', flush=True)
    return res, t, uk, NT, skey, tkey, U, lines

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
        res, t, uk, NT, skey, tkey, U, lines = run(ver)
        write(ver, res)
        pickle.dump(res, open(f'/tmp/align_{ver}.pkl', 'wb'))
