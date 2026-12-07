"""Índice global de versículos (orden KJV, 0..31101) a partir de refs.bin, y códigos USFM de los libros."""
import struct
W = '..'
USFM = ('GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO ECC SNG ISA JER LAM EZK DAN HOS JOL AMO OBA JON MIC NAM HAB ZEP HAG ZEC MAL '
        'MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD REV').split()
CHAPS = [50,40,27,36,34,24,21,4,31,24,22,25,29,36,10,13,10,42,150,31,12,8,66,52,5,48,12,14,3,9,1,4,7,3,3,3,2,14,4,
         28,16,24,21,28,16,16,13,6,6,4,4,5,3,6,4,3,1,13,5,5,3,5,1,1,1,22]
raw = open(W + '/build/data/refs.bin', 'rb').read() if False else None
def _load():
    import os
    for p in (W + '/build/data/refs.bin', W + '/data_v33/refs.bin', W + '/build/refs.bin'):
        if os.path.exists(p): return open(p, 'rb').read()
    raise SystemExit('refs.bin no encontrado')
raw = _load()
nch = struct.unpack_from('<H', raw, 6)[0]
CV = list(raw[12:12 + nch])
assert nch == 1189 and sum(CV) == 31102
CH0 = [0]
for n in CV: CH0.append(CH0[-1] + n)
BK0 = [0]
for n in CHAPS: BK0.append(BK0[-1] + n)        # primer capítulo (global) de cada libro
assert BK0[-1] == 1189
BIDX = {c: i for i, c in enumerate(USFM)}
def gidx(book, ch, vs):
    """book: código USFM o índice; ch, vs: 1-based. Devuelve índice global o None."""
    b = BIDX[book] if isinstance(book, str) else book
    if not (1 <= ch <= CHAPS[b]): return None
    c = BK0[b] + ch - 1
    if not (1 <= vs <= CV[c]): return None
    return CH0[c] + vs - 1
def ref(g):
    import bisect
    c = bisect.bisect_right(CH0, g) - 1
    b = bisect.bisect_right(BK0, c) - 1
    return '%s %d:%d' % (USFM[b], c - BK0[b] + 1, g - CH0[c] + 1)
def parse_usfm_ref(s):
    """'GEN 1:3' -> índice global"""
    b, cv = s.split(' ')
    c, v = cv.split(':')
    return gidx(b, int(c), int(v))
def texts():
    bes = open(W + '/build/data/bes.txt', encoding='utf-8').read().split('\n')
    rv = open(W + '/build/data/rv1909.txt', encoding='utf-8').read().split('\n')
    return rv[:31102], bes[:31102]
