"""Empaqueta las referencias cruzadas de OpenBible en un binario compacto.

Uso: python3 -I build_data.py <en_kjv.json> <cross_references.txt> <carpeta_salida>

Formato de refs.bin (little-endian):
  0   "XREF"
  4   u16 version (1)
  6   u16 numero de capitulos (1189)
  8   u32 numero de referencias (n)
  12  u8[1189] versiculos por capitulo
  ..  relleno hasta multiplo de 4
  ..  u16[n] desde (indice global de versiculo)
  ..  u16[n] hacia  (indice global del primer versiculo)
  ..  u16[n] votos
  ..  u8[n]  largo del rango del destino (versiculos extra)
"""
import array
import json
import os
import struct
import sys
from collections import defaultdict

assert sys.byteorder == "little"

OSIS = ["Gen", "Exod", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs", "2Kgs",
        "1Chr", "2Chr", "Ezra", "Neh", "Esth", "Job", "Ps", "Prov", "Eccl", "Song", "Isa", "Jer", "Lam",
        "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab", "Zeph", "Hag", "Zech",
        "Mal", "Matt", "Mark", "Luke", "John", "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col",
        "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John",
        "2John", "3John", "Jude", "Rev"]
EXPECT_CH = [50, 40, 27, 36, 34, 24, 21, 4, 31, 24, 22, 25, 29, 36, 10, 13, 10, 42, 150, 31, 12, 8, 66,
             52, 5, 48, 12, 14, 3, 9, 1, 4, 7, 3, 3, 3, 2, 14, 4,
             28, 16, 24, 21, 28, 16, 16, 13, 6, 6, 4, 4, 5, 3, 6, 4, 3, 1, 13, 5, 5, 3, 5, 1, 1, 1, 22]
assert len(OSIS) == 66 and len(EXPECT_CH) == 66 and sum(EXPECT_CH) == 1189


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
    with open(kjv_path, encoding="utf-8-sig") as f:
        kjv = json.load(f)
    assert len(kjv) == 66, len(kjv)
    nverses = []
    for bi, book in enumerate(kjv):
        chs = book["chapters"]
        assert len(chs) == EXPECT_CH[bi], (book["name"], len(chs), EXPECT_CH[bi])
        nverses.extend(len(c) for c in chs)
    assert len(nverses) == 1189
    total_verses = sum(nverses)
    print("versiculos totales:", total_verses, "| max por capitulo:", max(nverses))
    assert total_verses == 31102, total_verses
    assert max(nverses) < 256

    book_first_ch = {}
    acc = 0
    for bi, code in enumerate(OSIS):
        book_first_ch[code] = acc
        acc += EXPECT_CH[bi]
    vstart = [0] * 1190
    for i, n in enumerate(nverses):
        vstart[i + 1] = vstart[i] + n
    chap_of_verse = array.array("H")
    for ci, n in enumerate(nverses):
        chap_of_verse.extend([ci] * n)
    assert len(chap_of_verse) == total_verses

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
    best = {}  # (min,max) -> (votes, r, f, t)
    with open(xref_path, encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            a, b, v = line.split("\t")[:3]
            v = int(v)
            stats["filas"] += 1
            fb, fc, fv = parse(a)
            f = vidx(fb, fc, fv)
            if "-" in b:
                s, e = b.split("-")
                tb, tc, tv = parse(s)
                eb, ec, ev = parse(e)
            else:
                tb, tc, tv = parse(b)
                eb, ec, ev = tb, tc, tv
            t = vidx(tb, tc, tv)
            if f is None or t is None:
                stats["descartadas_verso_invalido"] += 1
                continue
            e_idx = vidx(eb, ec, ev)
            if e_idx is None or e_idx < t:
                e_idx = t
            r = min(255, e_idx - t)
            if r > 0:
                stats["con_rango"] += 1
            if chap_of_verse[f] == chap_of_verse[t]:
                stats["mismo_capitulo"] += 1
                continue
            merge(best, stats, (v, r, f, t), lambda a, b: chap_of_verse[a] != chap_of_verse[b])

    rows = sorted(best.values(), key=lambda x: (x[2], x[3]))
    n = len(rows)
    print("referencias guardadas:", n, dict(stats))
    votes_max = max(r[0] for r in rows)
    print("votos max:", votes_max, "| rango max:", max(r[1] for r in rows))
    assert votes_max < 65536

    os.makedirs(out_dir, exist_ok=True)
    f_arr = array.array("H", (r[2] for r in rows))
    t_arr = array.array("H", (r[3] for r in rows))
    v_arr = array.array("H", (r[0] for r in rows))
    r_arr = array.array("B", (r[1] for r in rows))
    head = b"XREF" + struct.pack("<HHI", 1, 1189, n) + bytes(nverses)
    head += b"\x00" * ((-len(head)) % 4)
    path = os.path.join(out_dir, "refs.bin")
    with open(path, "wb") as out:
        out.write(head)
        for arr in (f_arr, t_arr, v_arr, r_arr):
            out.write(arr.tobytes())
    print("refs.bin:", os.path.getsize(path), "bytes")

    # ---- verificacion: releer el binario de forma independiente ----
    with open(path, "rb") as fh:
        blob = fh.read()
    assert blob[:4] == b"XREF"
    ver, nch, nn = struct.unpack_from("<HHI", blob, 4)
    assert (ver, nch, nn) == (1, 1189, n)
    verses = list(blob[12:12 + nch])
    assert verses == nverses
    off = 12 + nch
    off += (-off) % 4
    fa = array.array("H"); fa.frombytes(blob[off:off + 2 * n]); off += 2 * n
    ta = array.array("H"); ta.frombytes(blob[off:off + 2 * n]); off += 2 * n
    va = array.array("H"); va.frombytes(blob[off:off + 2 * n]); off += 2 * n
    ra = array.array("B"); ra.frombytes(blob[off:off + n]); off += n
    assert off == len(blob), (off, len(blob))
    for T in (1, 2, 3, 4, 5, 6, 8, 10, 15, 20, 30, 50, 100):
        pairs = set()
        for i in range(n):
            if va[i] >= T:
                a = chap_of_verse[fa[i]]
                b = chap_of_verse[ta[i]]
                pairs.add((a, b) if a < b else (b, a))
        print(f"  votos>={T:<3} pares de capitulos: {len(pairs)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
