"""Nombres propios del NT en la forma de la RV1909 (como names_es.py para el AT).
Para comparar se usan el nombre del léxico (inglés) y cómo lo traduce el texto interlineal español (TAGNT)."""
import json, re, collections, unicodedata, difflib
W = '..'
T = json.load(open(f'{W}/scripts/orig/_tmp_ids.json', encoding='utf-8'))
occ = json.load(open(f'{W}/scripts/orig/_tmp_occ.json', encoding='utf-8'))
idlist, er = T['idlist'], T['es_rend']
LG = {}
for line in open(f'{W}/dl2/TBESG_-_Transl.txt', encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if len(p) > 7 and re.match(r'^G\d{4}', p[0]): LG[p[1].split('=')[0].strip()] = p
rv = open(f'{W}/build/data/rv1909.txt', encoding='utf-8').read().split('\n')
row, last = [], ''
for t in rv:
    if t: last = t
    row.append(t or last)
CAP = re.compile(r"([^\W\d_]+(?:-[^\W\d_]+)*)")
lower_seen = {m.group(1) for t in rv for m in CAP.finditer(t) if m.group(1)[0].islower()}
def caps2(t):
    out = set()
    for m in CAP.finditer(t):
        w = m.group(1)
        if not w[0].isupper() or len(w) < 2: continue
        before = t[:m.start()].rstrip()
        if before and before[-1] not in '.:;?!¿¡(«"': out.add(w)
        elif before and before[-1] in ':;' and w.lower() not in lower_seen: out.add(w)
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
PUN = re.compile(r'[¶?¿!¡.,;:·"“”«»()]')
def clean_es(r):
    r = PUN.sub(' ', r).split()
    while r and r[0].lower() in ('de', 'a', 'el', 'la', 'los', 'las', 'del', 'al', 'en', 'oh', 'y', 'con', 'por', 'para'): r = r[1:]
    return ' '.join(r)
out, how = {}, collections.Counter()
for i, s in enumerate(idlist):
    if s[0] != 'G': continue
    e = LG.get(s) or LG.get(s[:5])
    if not e or not e[5].startswith('N:'): continue
    en = re.sub(r'\(.*?\)|`.*?`', '', e[6]).strip(' -') or e[6]
    en = en.split(':')[-1].strip() or en
    rend = [clean_es(r) for r, c in er.get(str(i), [])]
    rend = [r for r in rend if r]
    refs = [en] + rend[:3]
    V = occ.get(str(i), [])
    if not V: continue
    c = collections.Counter(w for v in V for w in vcaps[v])
    cand = [(w, k / len(V), k / df[w], max(sim(x, w) for x in refs)) for w, k in c.items()]
    pick = None
    good = [x for x in cand if x[1] >= 0.5 and x[3] >= 0.6]
    if good: pick = max(good, key=lambda x: (x[3] + x[1] * 0.3 + x[2] * 0.2)); how['parecido'] += 1
    elif len(V) >= 3:
        strong = [x for x in cand if x[1] >= 0.8 and x[2] >= 0.5]
        if strong: pick = max(strong, key=lambda x: x[1] + x[2]); how['juntos'] += 1
    if pick: out[s] = pick[0]
    else:
        out[s] = rend[0] if rend and rend[0][:1].isupper() else en; how['interlineal/inglés'] += 1
json.dump(out, open(f'{W}/scripts/orig/names_g.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('nombres:', len(out), dict(how))
TEST = {'G2424G': 'Jesús', 'G2491G': 'Juan', 'G4074G': 'Pedro', 'G3972G': 'Pablo', 'G0011': 'Abraham', 'G1138': 'David', 'G3475': 'Moisés', 'G2474': 'Israel',
        'G2419': 'Jerusalem', 'G2449': 'Judea', 'G1056': 'Galilea', 'G4613G': 'Simón', 'G2385G': 'Jacobo', 'G3137G': 'María', 'G2501G': 'José', 'G4091': 'Pilato',
        'G2264G': 'Herodes', 'G0909': 'Bautista', 'G0907': None, 'G4517': 'Roma', 'G2181': 'Efeso', 'G1043': 'Gabriel', 'G2243': 'Elías', 'G2268': 'Isaías', 'G2453': 'Judíos'}
for s, want in TEST.items():
    if want and s in out: print(('  ok ' if out[s] == want else '  ** ') + s, out[s], '(esperado ' + want + ')')
