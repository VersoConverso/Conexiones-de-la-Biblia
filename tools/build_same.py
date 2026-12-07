"""Referencias de OpenBible dentro de un MISMO capítulo (las que build_data.py deja fuera del mapa).

Uso: python3 -I build_same.py <en_kjv.json> <cross_references.txt> <carpeta_salida>

Mismas reglas que build_data.py (numeración King James, rango del destino, pares repetidos en sentido
inverso unidos conservando el de más votos), más una: se quitan las que apuntan a un rango que contiene
al propio versículo de origen (p. ej. Isaías 53:5 -> Isaías 53:4-6), que no conectan nada nuevo.

Formato de refs-cap.bin (little-endian):
  0   "XRSC"
  4   u16 version (1)
  6   u16 reservado (0)
  8   u32 numero de referencias (n)
  12  u16[n] desde, u16[n] hacia (primer versiculo), u16[n] votos, u8[n] largo extra del rango
"""
import array
import base64
import json
import os
import struct
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_data import OSIS, EXPECT_CH  # noqa: E402  (mismas tablas de libros)


def merge(best, stats, row, ok):
    """Une las conexiones de un mismo par de versículos (A→B y B→A, o repetidas): queda la de más votos.
    Si la que se descarta abarca más versículos que la que queda, esos versículos de más se guardan como
    conexión aparte, con sus propios votos. Ejemplo: «Dn 7:25 → Ap 11:2-3» (3 votos) y «Ap 11:2 → Dn 7:25»
    (6 votos): queda Ap 11:2 ↔ Dn 7:25 con 6 y se agrega Dn 7:25 → Ap 11:3 con 3.
    ok(f, t) dice si un resto pertenece a este archivo (entre capítulos o dentro del mismo)."""
    pending = [row]
    while pending:
        row = pending.pop()
        v, r, f, t = row
        key = (f, t) if f < t else (t, f)
        cur = best.get(key)
        if cur is None:
            best[key] = row
            continue
        stats["unidas_mismo_par"] += 1
        win, lose = (cur, row) if (v, r) <= (cur[0], cur[1]) else (row, cur)
        best[key] = win
        lv, lr, lf, lt = lose
        start = lt + win[1] + 1 if win[2] == lf else lt + 1   # primer versículo del rango que la otra no cubre
        if start > lt + lr:
            continue
        if not ok(lf, start):
            stats["resto_de_rango_fuera_de_este_archivo"] += 1
            continue
        stats["resto_de_rango_conservado"] += 1
        pending.append((lv, lt + lr - start, lf, start))


def main(kjv_path, xref_path, out_dir):
    kjv = json.load(open(kjv_path, encoding="utf-8-sig"))
    nverses = [len(c) for book in kjv for c in book["chapters"]]
    assert len(nverses) == 1189 and sum(nverses) == 31102
    book_first_ch, acc = {}, 0
    for bi, code in enumerate(OSIS):
        book_first_ch[code] = acc
        acc += EXPECT_CH[bi]
    vstart = [0] * 1190
    for i, n in enumerate(nverses):
        vstart[i + 1] = vstart[i] + n
    chap_of = array.array("H")
    for ci, n in enumerate(nverses):
        chap_of.extend([ci] * n)

    def vidx(code, ch, v):
        if code not in book_first_ch or not (1 <= ch <= EXPECT_CH[OSIS.index(code)]):
            return None
        ci = book_first_ch[code] + ch - 1
        if not (1 <= v <= nverses[ci]):
            return None
        return vstart[ci] + v - 1

    def parse(s):
        b, c, v = s.split(".")
        return b, int(c), int(v)

    stats = defaultdict(int)
    best = {}
    with open(xref_path, encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            a, b, v = line.split("\t")[:3]
            v = int(v)
            f = vidx(*parse(a))
            s, e = (b.split("-") + [b])[:2] if "-" in b else (b, b)
            t = vidx(*parse(s))
            if f is None or t is None:
                stats["verso_invalido"] += 1
                continue
            if chap_of[f] != chap_of[t]:
                continue                                    # entre capítulos: ya está en refs.bin
            stats["mismo_capitulo"] += 1
            e_idx = vidx(*parse(e))
            if e_idx is None or e_idx < t:
                e_idx = t
            r = min(255, e_idx - t)
            if t <= f <= t + r:
                stats["rango_que_incluye_al_origen"] += 1
                continue
            merge(best, stats, (v, r, f, t), lambda a, b: chap_of[a] == chap_of[b])

    rows = sorted(best.values(), key=lambda x: (x[2], x[3]))
    n = len(rows)
    print("referencias dentro del mismo capitulo guardadas:", n, dict(stats))
    assert max(r[0] for r in rows) < 65536
    os.makedirs(out_dir, exist_ok=True)
    blob = b"XRSC" + struct.pack("<HHI", 1, 0, n)
    for code, idx in (("H", 2), ("H", 3), ("H", 0), ("B", 1)):
        blob += array.array(code, (r[idx] for r in rows)).tobytes()
    open(os.path.join(out_dir, "refs-cap.bin"), "wb").write(blob)
    open(os.path.join(out_dir, "refs-cap.b64.txt"), "w").write(base64.b64encode(blob).decode("ascii"))
    print("refs-cap.bin:", len(blob), "bytes | base64:", os.path.getsize(os.path.join(out_dir, "refs-cap.b64.txt")))

    # ---- verificación: releer el binario de forma independiente ----
    raw = base64.b64decode(open(os.path.join(out_dir, "refs-cap.b64.txt")).read())
    assert raw == blob and raw[:4] == b"XRSC"
    ver, _, nn = struct.unpack_from("<HHI", raw, 4)
    assert (ver, nn) == (1, n)
    off = 12
    fa = array.array("H"); fa.frombytes(raw[off:off + 2 * n]); off += 2 * n
    ta = array.array("H"); ta.frombytes(raw[off:off + 2 * n]); off += 2 * n
    va = array.array("H"); va.frombytes(raw[off:off + 2 * n]); off += 2 * n
    ra = array.array("B"); ra.frombytes(raw[off:off + n]); off += n
    assert off == len(raw)
    seen = set()
    for i in range(n):
        assert chap_of[fa[i]] == chap_of[ta[i]] and va[i] >= 1
        assert not (ta[i] <= fa[i] <= ta[i] + ra[i])
        k = (min(fa[i], ta[i]), max(fa[i], ta[i]))
        assert k not in seen
        seen.add(k)
    for T in (1, 2, 3, 5, 10):
        print(f"  votos>={T:<3} {sum(1 for x in va if x >= T)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
