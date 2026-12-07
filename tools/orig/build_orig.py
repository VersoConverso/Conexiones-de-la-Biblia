"""Palabras en hebreo, arameo y griego para «Conexiones de la Biblia», a partir de STEPBible-Data (CC BY 4.0).
Entrada: TAHOT (AT), TAGNT (NT, solo palabras del Texto Recibido), TBESH/TBESG (léxicos), KJV (numeración de versículos).
Salida en build/data/orig/: lex.json (léxico), NN.json (palabras de cada libro), conc.txt (dónde aparece cada palabra)."""
import json, re, glob, collections, unicodedata, sys, os
SRC = '../dl2'
OUT = '../build/data/orig'
os.makedirs(OUT, exist_ok=True)
STEP = ('Gen Exo Lev Num Deu Jos Jdg Rut 1Sa 2Sa 1Ki 2Ki 1Ch 2Ch Ezr Neh Est Job Psa Pro Ecc Sng Isa Jer Lam Ezk Dan Hos Jol '
        'Amo Oba Jon Mic Nam Hab Zep Hag Zec Mal Mat Mrk Luk Jhn Act Rom 1Co 2Co Gal Eph Php Col 1Th 2Th 1Ti 2Ti Tit Phm Heb Jas '
        '1Pe 2Pe 1Jn 2Jn 3Jn Jud Rev').split()
kjv = json.load(open('../kjv/en_kjv.json', encoding='utf-8-sig'))
assert len(kjv) == 66
vstart, cstart = [], []                 # primer versículo de cada capítulo; primer capítulo de cada libro
acc = 0
for b in kjv:
    cstart.append(len(vstart))
    for ch in b['chapters']: vstart.append(acc); acc += len(ch)
TOTAL = acc
nvers = [len(ch) for b in kjv for ch in b['chapters']]
def vidx(bi, c, v):
    """índice global KJV; None si no existe"""
    if c < 1 or c > len(kjv[bi]['chapters']): return None
    ci = cstart[bi] + c - 1
    if v < 1 or v > nvers[ci]: return None
    return vstart[ci] + v - 1

# ---------- léxicos ----------
def lexicon(fn, pre):
    out = {}
    for line in open(fn, encoding='utf-8'):
        p = line.rstrip('\n').split('\t')
        if len(p) > 7 and re.match(r'^' + pre + r'\d{4}', p[0]):
            d = p[1].split('=')[0].strip()
            out[d] = {'lemma': p[3].strip(), 'tr': p[4].strip(), 'morph': p[5].strip(), 'gloss': p[6].strip()}
    return out
LH = lexicon(f'{SRC}/TBESH_-_Transl.txt', 'H'); LG = lexicon(f'{SRC}/TBESG_-_Transl.txt', 'G')
def lexent(s):
    e = (LH if s[0] == 'H' else LG).get(s)
    if e is None and re.match(r'^[HG]\d{4}$', s) is None:       # «H0430G» sin entrada: probar sin la letra
        e = (LH if s[0] == 'H' else LG).get(s[:5])
    return e

# ---------- transliteración más fácil de leer en español ----------
VOW = 'aeiouAEIOUāēīōūĀĒĪŌŪ'
ACC = {'a': 'á', 'e': 'é', 'i': 'í', 'o': 'ó', 'u': 'ú', 'ā': 'ā́', 'ē': 'ḗ', 'ī': 'ī́', 'ō': 'ṓ', 'ū': 'ū́'}
def tr_heb(s):
    """«be./re.Shit» → «bereshít»: sílabas juntas y la tónica (en mayúscula) con tilde"""
    s = s.replace('\\', '').strip()
    out = []
    for part in re.split(r'[/]', s):
        syl = [x for x in part.split('.') if x != '']
        if not syl: continue
        stress = [i for i, x in enumerate(syl) if any(ch.isupper() for ch in x)]
        word = ''
        for i, x in enumerate(syl):
            xl = x.lower()
            if stress and i == stress[-1] and len([y for y in syl if any(c in VOW for c in y)]) > 1:
                for k, ch in enumerate(xl):
                    if ch in ACC: xl = xl[:k] + ACC[ch] + xl[k + 1:]; break
            word += xl
        out.append(word)
    return ''.join(out)
HEB_MARKS = re.compile('[֑-ֽ֯׀׃׆]')
def clean_heb(s):
    """sin acentos de cantilación; «/» separa prefijos y sufijos (se guarda); «\\…» es puntuación (se quita)"""
    s = re.sub(r'\\[^/]*', '', s)
    s = HEB_MARKS.sub('', s)
    s = re.sub(r'\s+[פסנ]\s*$', '', s)                 # marcas de párrafo (פ, ס) que vienen pegadas
    s = unicodedata.normalize('NFC', s).strip().strip('/')
    return re.sub(r'/+', '/', s)

# ---------- AT ----------
ids, idlist = {}, []
def lid(s):
    if s not in ids: ids[s] = len(idlist); idlist.append(s)
    return ids[s]
books = collections.defaultdict(lambda: collections.defaultdict(list))   # libro → versículo → palabras
occ = collections.defaultdict(set)                                       # id → versículos
cnt = collections.Counter()
bad = collections.Counter()
REF = re.compile(r'^([1-3]?[A-Z][a-z]{1,2})\.(\d+)\.(\d+)(?:\((\d+)\.(\d+)\))?#(\d+)=([A-Za-z()]+)')
for f in sorted(glob.glob(f'{SRC}/TAHOT_*.txt')):
    for line in open(f, encoding='utf-8'):
        m = REF.match(line)
        if not m: continue
        typ = m.group(7)
        if typ.startswith('X') or typ.startswith('K'): continue
        bk, c, v = m.group(1), int(m.group(2)), int(m.group(3))
        bi = STEP.index(bk)
        if v == 0: v = 1                                  # títulos de los salmos: van con el versículo 1, como en la RV1909
        vi = vidx(bi, c, v)
        if vi is None: bad[f'{bk}.{c}.{v}'] += 1; continue
        p = line.rstrip('\n').split('\t')
        surface, tr, ds, gram = clean_heb(p[1]), tr_heb(p[2]), p[4], p[5].strip()
        morphs = []
        main = -1
        for k, mm in enumerate(ds.split('/')):
            mm = mm.split('\\')[0].strip().rstrip('+')          # «{H1008G}+»: nombre compuesto que sigue en la palabra siguiente
            if not mm: continue
            s = mm.strip('{}').strip()
            if not re.match(r'^H\d{4}[A-Za-z]?$', s): bad['strong ' + s] += 1; continue
            if mm.startswith('{'): main = len(morphs)
            morphs.append(lid(s))
        if not morphs: continue
        if main < 0: main = len(morphs) - 1
        idsw = [x if k != main else -1 - x for k, x in enumerate(morphs)]
        eng = [x.strip() for x in p[3].split('/')]          # traducción inglesa de cada parte (solo para elegir el sentido)
        books[bi][vi].append([surface, tr, idsw, gram, eng[main] if len(eng) == len(morphs) else p[3].strip()])
        mid = morphs[main]; cnt[mid] += 1; occ[mid].add(vi)
        for k, x in enumerate(morphs):
            if k != main: cnt[x] += 1

# ---------- NT (solo palabras del Texto Recibido, como la RV1909) ----------
RG = re.compile(r'^([1-3]?[A-Z][a-z]{1,2})\.(\d+)\.(\d+)((?:[\[({][^\])}]*[\])}])*)#(\d+)=(\S+)')   # NRSV; [c.v] = KJV
es_rend = collections.defaultdict(collections.Counter)
for f in sorted(glob.glob(f'{SRC}/TAGNT_*.txt')):
    for line in open(f, encoding='utf-8'):
        m = RG.match(line)
        if not m: continue
        p = line.rstrip('\n').split('\t')
        if len(p) < 9 or 'TR' not in p[5].split('+'): continue
        bk, c, v = m.group(1), int(m.group(2)), int(m.group(3))
        kj = re.search(r'\[(\d+)\.(\d+)\]', m.group(4) or '')
        if kj: c, v = int(kj.group(1)), int(kj.group(2))       # numeración de la KJV (la de la RV1909)
        bi = STEP.index(bk)
        gm = re.match(r'^(.*?)\s*\((.*?)\)\s*$', p[1].strip())
        surface, tr = (gm.group(1), gm.group(2)) if gm else (p[1].strip(), '')
        st, _, gram = p[3].partition('=')
        st = st.strip(); gram = gram.strip()
        if not re.match(r'^G\d{4}[A-Za-z]?$', st): bad['gstrong ' + st] += 1; continue
        es = p[8].strip()
        vi = vidx(bi, c, v)
        if vi is None: bad[f'{bk}.{c}.{v}'] += 1; continue
        i = lid(st)
        books[bi][vi].append([surface, tr, i, gram, es])
        cnt[i] += 1; occ[i].add(vi)
        if es: es_rend[i][es] += 1

print('palabras AT:', sum(len(ws) for bi in range(39) for ws in books[bi].values()),
      '| NT:', sum(len(ws) for bi in range(39, 66) for ws in books[bi].values()), '| entradas:', len(idlist))
print('problemas:', bad.most_common(12))
missing = [(STEP[bi], vi) for bi in range(66) for ci in range(cstart[bi], cstart[bi] + len(kjv[bi]['chapters'])) for vi in range(vstart[ci], vstart[ci] + nvers[ci]) if vi not in books[bi]]
print('versículos KJV sin palabras:', len(missing), missing[:12])
json.dump({'idlist': idlist, 'cnt': [cnt[i] for i in range(len(idlist))], 'es_rend': {i: es_rend[i].most_common(8) for i in es_rend}},
          open('./orig/_tmp_ids.json', 'w', encoding='utf-8'), ensure_ascii=False)
json.dump({str(bi): {str(vi): ws for vi, ws in sorted(vv.items())} for bi, vv in books.items()}, open('./orig/_tmp_books.json', 'w', encoding='utf-8'), ensure_ascii=False)
json.dump({str(i): sorted(s) for i, s in occ.items()}, open('./orig/_tmp_occ.json', 'w', encoding='utf-8'))
