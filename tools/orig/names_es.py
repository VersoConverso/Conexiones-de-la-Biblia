"""Nombres propios del AT en la forma de la RV1909. Para cada nombre: palabras con mayúscula dentro de la frase
(no al empezar) en sus versículos; se elige la que acompaña a casi todos sus versículos y se parece al nombre.
Si ninguna es segura, se deja el nombre como lo trae el léxico (en inglés)."""
import json, re, collections, unicodedata, difflib, sys
W = '..'
T = json.load(open(f'{W}/scripts/orig/_tmp_ids.json', encoding='utf-8'))
occ = json.load(open(f'{W}/scripts/orig/_tmp_occ.json', encoding='utf-8'))
idlist = T['idlist']
LH = {}
for line in open(f'{W}/dl2/TBESH_-_Transl.txt', encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if len(p) > 7 and re.match(r'^H\d{4}', p[0]): LH[p[1].split('=')[0].strip()] = p
rv = open(f'{W}/build/data/rv1909.txt', encoding='utf-8').read().split('\n')
row, last = [], ''
for t in rv:
    if t: last = t
    row.append(t or last)
CAP = re.compile(r"([^\W\d_]+(?:-[^\W\d_]+)*)")      # letras con cualquier acento (la RV1909 usa «Ezechîas», «Châm»)
def caps(t):
    out = set()
    for m in CAP.finditer(t):
        if not m.group(1)[0].isupper() or len(m.group(1)) < 2: continue
        k = m.start()
        before = t[:k].rstrip()
        if not before or before[-1] in '.:;?!¿¡(«"': continue          # mayúscula por empezar frase: no cuenta
        out.add(m.group(1))
    return out
lower_seen = {m.group(1) for t in rv for m in CAP.finditer(t) if m.group(1)[0].islower()}
def caps2(t):                                            # también tras «:» o «;» si nunca se escribe con minúscula (listas de nombres)
    out = caps(t)
    for m in CAP.finditer(t):
        w = m.group(1)
        if w[0].isupper() and len(w) > 1 and w.lower() not in lower_seen:
            before = t[:m.start()].rstrip()
            if before and before[-1] in ':;': out.add(w)
    return out
vcaps = [caps2(t) for t in row]
df = collections.Counter(w for s in vcaps for w in s)
def norm(s):
    s = unicodedata.normalize('NFD', s.lower()); s = ''.join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r'[^a-z]', '', s)
    for a, b in (('ph', 'f'), ('th', 't'), ('ch', 'c'), ('sh', 's'), ('kh', 'c'), ('qu', 'c'), ('k', 'c'), ('q', 'c'), ('z', 's'), ('y', 'i'), ('j', 'i'), ('w', 'u'), ('v', 'b'), ('h', ''), ('ll', 'l'), ('ss', 's'), ('tt', 't'), ('bb', 'b'), ('dd', 'd'), ('nn', 'n'), ('mm', 'm'), ('rr', 'r')):
        s = s.replace(a, b)
    return s
def sim(a, b): return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()
out, how = {}, collections.Counter()
for i, s in enumerate(idlist):
    if s[0] != 'H' or s not in LH or not LH[s][5].startswith('N:'): continue
    en = re.sub(r'\(.*?\)|`.*?`', '', LH[s][6]).strip(' -') or LH[s][6]
    en = en.split(':')[-1].strip() or en
    V = occ.get(str(i), [])
    if not V: continue
    c = collections.Counter(w for v in V for w in vcaps[v])
    cand = []
    for w, k in c.items():
        R, P = k / len(V), k / df[w]
        cand.append((w, R, P, sim(en, w)))
    pick = None
    good = [x for x in cand if x[1] >= 0.5 and x[3] >= 0.6]                        # está en la mitad de sus versículos y se parece
    if good: pick = max(good, key=lambda x: (x[3] + x[1] * 0.3 + x[2] * 0.2)); how['parecido'] += 1
    elif len(V) >= 3:
        strong = [x for x in cand if x[1] >= 0.8 and x[2] >= 0.5]                  # casi siempre juntos y casi solo ahí
        if strong: pick = max(strong, key=lambda x: x[1] + x[2]); how['juntos'] += 1
    if pick: out[s] = pick[0]
    else: out[s] = en; how['inglés'] += 1
json.dump(out, open(f'{W}/scripts/orig/names_es.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('nombres:', len(out), dict(how))
TEST = {'H4872': 'Moisés', 'H0085': 'Abraham', 'H3327': 'Isaac', 'H3290': 'Jacob', 'H3063G': 'Judá', 'H3091G': 'Josué', 'H0452G': 'Elías', 'H0477': 'Eliseo',
        'H2396G': 'Ezechîas', 'H3470G': 'Isaías', 'H3414G': 'Jeremías', 'H3168': 'Ezequiel', 'H1840G': 'Daniel', 'H5019': 'Nabucodonosor', 'H3389': 'Jerusalem',
        'H4714G': 'Egipto', 'H0894': 'Babilonia', 'H1835G': 'Dan', 'H1410G': 'Gad', 'H4124G': 'Moab', 'H0123G': 'Edom', 'H1568G': 'Galaad', 'H3383': 'Jordán',
        'H6726': 'Sión', 'H8010': 'Salomón', 'H8050': 'Samuel', 'H7586G': 'Saúl', 'H1732': 'David', 'H5146': 'Noé', 'H8035': 'Sem', 'H2526G': 'Châm', 'H3315': 'Japhet',
        'H2332': 'Eva', 'H8352': 'Seth', 'H2585G': 'Henoch', 'H8283': 'Sara', 'H7259': 'Rebeca', 'H7354': 'Rachêl', 'H3812': 'Lea', 'H3130G': 'José',
        'H1144G': 'Benjamín', 'H7205': 'Rubén', 'H8095G': 'Simeón', 'H3878G': 'Leví', 'H0175': 'Aarón', 'H6547': 'Faraón', 'H5514': 'Sinaí', 'H3667G': 'Canaán',
        'H3478G': 'Israel', 'H0669G': 'Ephraim', 'H4519G': 'Manasés', 'H8111G': 'Samaria', 'H0804G': 'Asiria', 'H3566': 'Ciro', 'H1867': 'Darío', 'H0635': 'Esther',
        'H4782': 'Mardoqueo', 'H2001': 'Amán', 'H0347': 'Job', 'H7327': 'Ruth', 'H1162': 'Booz', 'H5281': 'Noemi', 'H1008G': 'Beth-el', 'H0164G': 'Aod', 'H3078': 'Joachîn'}
ok = bad = 0
for s, want in TEST.items():
    got = out.get(s)
    if got is None: continue
    if got == want: ok += 1
    else: bad += 1; print('  ', s, LH.get(s, [''] * 7)[6], '→', got, '(esperado', want + ')')
print('prueba:', ok, 'bien de', ok + bad)
