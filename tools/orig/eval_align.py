"""compara variantes de la alineación con las glosas españolas palabra por palabra del NT (TAGNT): no es una
referencia perfecta (la RV usa sinónimos), pero sirve para comparar unas variantes con otras"""
import align as A, sys, json, collections, time
lines = open(f'{A.D}/rv1909.txt', encoding='utf-8').read().split('\n')
units = A.units_for(lines, True)
row = {}
for s, e in units:
    for v in range(s, e + 1): row[v] = s
NT0 = sum(1 for b in A.vbook if b < 39)
def evaluate(out):
    chk = hit = hl = good = bad = 0
    for bi in range(39, 66):
        for vs, ws in A.B[str(bi)].items():
            v = int(vs)
            if v not in row: continue
            toks = A.TOK.findall(lines[row[v]]); sst = [A.sbstem(w) for w in toks]
            G = collections.defaultdict(set)
            for w in ws:
                _, b = A.keyof(w[2])
                if not b: continue
                gs = [A.sbstem(x) for x in A.TOK.findall(w[4]) if A.plain(x) not in A.STOP]
                if len(gs) == 1 and gs[0] in sst: G[b].add(gs[0])
            for b, g in G.items():
                chk += 1
                js = out.get((b, v), ())
                ok = [j for j in js if sst[j] in g]
                hit += bool(ok); hl += len(js); good += len(ok); bad += bool(js) and not ok
    return chk, hit / chk, good / max(1, hl), bad / chk
VARS = {
 'A trunc': dict(stem='trunc', alpha=0, grow='grow', final=False),
 'B snow': dict(stem='snow', alpha=0, grow='grow', final=False),
 'C snow+vb': dict(stem='snow', alpha=0.01, grow='grow', final=False),
 'D C+final': dict(stem='snow', alpha=0.01, grow='grow', final=True),
 'E C+diag': dict(stem='snow', alpha=0.01, grow='diag', final=False),
 'F trunc+vb+final': dict(stem='trunc', alpha=0.01, grow='grow', final=True),
 'G D a.001': dict(stem='snow', alpha=0.001, grow='grow', final=True),
 'H D a.05': dict(stem='snow', alpha=0.05, grow='grow', final=True),
 'I D lam2': dict(stem='snow', alpha=0.01, grow='grow', final=True, LAM=2.0),
 'J D lam7': dict(stem='snow', alpha=0.01, grow='grow', final=True, LAM=7.0),
 'K D p0.03': dict(stem='snow', alpha=0.01, grow='grow', final=True, P0=0.03),
 'L D p0.2': dict(stem='snow', alpha=0.01, grow='grow', final=True, P0=0.2),
 'M D it10': dict(stem='snow', alpha=0.01, grow='grow', final=True, iters=10),
 'N p0.2 lam3': dict(stem='snow', alpha=0.01, grow='grow', final=True, P0=0.2, LAM=3.0),
 'O p0.3': dict(stem='snow', alpha=0.01, grow='grow', final=True, P0=0.3),
 'P p0.2 nofinal': dict(stem='snow', alpha=0.01, grow='grow', final=False, P0=0.2),
 'T0': dict(stem='snow', alpha=0.01, grow='grow', final=True, P0=0.2, tau=0.0),
 'T3': dict(stem='snow', alpha=0.01, grow='grow', final=True, P0=0.2, tau=0.3),
 'T5': dict(stem='snow', alpha=0.01, grow='grow', final=True, P0=0.2, tau=0.5),
 'T7': dict(stem='snow', alpha=0.01, grow='grow', final=True, P0=0.2, tau=0.7),
 'T9': dict(stem='snow', alpha=0.01, grow='grow', final=True, P0=0.2, tau=0.9),
 'D02': dict(stem='snow', alpha=0.01, grow='grow', final=True, P0=0.2, delta=0.02),
 'D05': dict(stem='snow', alpha=0.01, grow='grow', final=True, P0=0.2, delta=0.05),
 'D10': dict(stem='snow', alpha=0.01, grow='grow', final=True, P0=0.2, delta=0.10),
 'D05T7': dict(stem='snow', alpha=0.01, grow='grow', final=True, P0=0.2, delta=0.05, tau=0.7),
 'F0': dict(stem='snow', alpha=0.01, grow='grow', final=True, P0=0.2, delta=0.05, tau=0.7, tau_final=0.0),
 'F3': dict(stem='snow', alpha=0.01, grow='grow', final=True, P0=0.2, delta=0.05, tau=0.7, tau_final=0.3),
 'F5': dict(stem='snow', alpha=0.01, grow='grow', final=True, P0=0.2, delta=0.05, tau=0.7, tau_final=0.5),
 'F0d10': dict(stem='snow', alpha=0.01, grow='grow', final=True, P0=0.2, delta=0.10, tau=0.7, tau_final=0.0),
}
for name in (sys.argv[1:] or VARS):
    o = dict(VARS[name]); A.LAM = o.pop('LAM', 4.0); A.P0 = o.pop('P0', 0.08); o.setdefault('iters', 6); o.setdefault('tau', 0.0); o.setdefault('delta', 0.0); o.setdefault('tau_final', o['tau'])
    A.OPT.update(o); t0 = time.time()
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()): out, cnt, func = A.run('rv')
    tot = sum(1 for k in out)
    chk, rec, prec, bad = evaluate(out)
    print(f'{name:12s} enlaces {tot:7d} · NT verificables {chk} · encuentra {rec:.3f} · precisión {prec:.3f} · solo erróneas {bad:.3f} · {time.time()-t0:.0f} s', flush=True)
