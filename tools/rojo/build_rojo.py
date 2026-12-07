"""Palabras de Dios, del Ángel de Jehová y de Jesús en rojo: qué partes de cada versículo (RV1909 y BES) las dicen.

Fuentes:
- Glyssen (SIL y Faith Comes By Hearing, licencia MIT): CharacterVerse.txt, quién habla en cada versículo.
- MACULA Quotation and Speaker Data (Clear Bible, CC BY 4.0): profundidad de cita de cada palabra del original
  (dónde empieza y termina cada cita) y, en los diálogos, a quién se atribuye cada una.
- Copenhagen Alliance (eng.json): numeración inglesa ↔ original.
Con eso se ubica cada cita en el texto español: «:» después de un verbo de decir, « », y la puntuación.

Casos:
  A. Solo hablan Dios, el Ángel de Jehová o Jesús: las citas de Clear, ajustadas al español.
  B. Alguien cita a Dios (Moisés, Josué, un profeta): lo que va después de «Jehová me dijo:», «Así dice Jehová:»,
     o el versículo entero si sigue la cita del versículo anterior.
  C. Diálogo (Dios o Jesús y alguien más): cada turno del español («Y le dijo:», «Y ella respondió:») según quién lo
     dice: el nombre en la frase que lo introduce, la atribución de Clear o, en un diálogo de dos, la alternancia.
     Si no se sabe con seguridad, no se pinta.

Salida: build/data/rojo.txt, dos renglones («rv:…» y «bes:…»). Cada uno: entradas separadas por «;»; cada entrada es la
diferencia con el índice del versículo anterior (base 36) y, si no es el versículo entero, «:inicio-fin,inicio-fin…»
(posiciones de caracteres en base 36, fin exclusivo). Sin «:…», el versículo entero.
"""
import sys, re, json, collections
sys.path.insert(0, './rojo')
import vref

EXT = './ext'
DIVC = {'God', 'Jesus', 'Jesus (child)', "Yahweh's angel", 'Holy Spirit, the',
        'figure like that of a man (in vision)', "commander of Yahweh's army"}
DIRECT = {'Normal', 'Dialogue', 'Implicit', 'ImplicitWithPotentialSelfQuote'}
QUOTED = {'Quotation', 'Hypothetical'}
HTURN = DIRECT
DIV_LABELS = {'Yahweh', 'Christ Jesus', 'Jesus', 'God', 'LORD', 'Sovereign', 'Yahweh of', 'Lord', 'angel of', 'word of', 'Spirit'}
AMBIG_LABELS = {'', 'a voice', 'voice', 'one', 'them', 'there', 'days', 'spirit', 'angel', 'angels', 'the.angel', 'he', 'they', 'man', 'the.man', 'men', 'the.men'}

W = r"[\wáéíóúüñÁÉÍÓÚÜÑ]"
# verbos de decir en narración (3.ª persona, gerundio): introducen un turno nuevo
NARR = re.compile(r"(?<!" + W + r")(?:"
    r"dijo|dijeron|díjo(?:le|les|me|nos|te|lo)|dijéronle|dijéronles|dice|dicen|díce(?:le|les|me|nos|te)|dícenle|decía|decían|decíales|decíale|"
    r"diciendo|diciéndo(?:le|les|me|nos)|ha dicho|había dicho|habló|hablaba|habla|hablando|hablóles|hablóle|"
    r"respondió|respondieron|respondiendo|respondiéndo(?:le|les)|respondióle|respondiéronle|respondía|responde|contestó|contestaron|"
    r"preguntó|preguntaron|preguntando|preguntándo(?:le|les)|preguntóle|preguntaba|preguntaban|interrogó|"
    r"añadió|agregó|prosiguió|continuó|exclamó|exclamaron|clamó|clamaron|clamando|gritó|gritaron|gritando|"
    r"llamó|llamóle|llamándo(?:le|lo|la|les)|ordenó|mandó|mandando|mandóles|encargó|enseñaba|enseñando|enseñó|"
    r"declaró|juró|prometió|anunció|oró|bendijo|maldijo|reprendió|replicó|repuso|advirtió|aseguró|insistió|"
    r"profetizó|profetiza|amonestó|amonestándo(?:les|le)|rogó|rogaba|rogaban|suplicó|"
    r"respóndele|respóndeles|respóndenle|respondele|pregúntale|pregúntales|pregúntanle|[aá] decir(?:le|les)?|[aá] preguntar(?:le|les)?|decirle|decirles|preguntarle|preguntarles|dije|respondí|pregunté|contesté|clamé|"
    r"han dicho|dirán|dijere|dijeren|dijeres|dijereis|dijisteis|dijiste|decís|dices|"
    r"(?:ha|había|habían|han) (?:ordenado|mandado|prometido|hablado|declarado|jurado)|"
    r"dirá"
    r")(?!" + W + r")", re.I)
DIVSUBJ = re.compile(r"(?<!" + W + r")(?:"
    r"(?:el |los )?[áa]ngel(?:es)? (?:de Jehová|del Señor|del SEÑOR|de Dios)|(?:el )?Príncipe del ejército de Jehová|"
    r"(?:el )?(?:comandante|jefe|capitán|príncipe) del ejército del Señor|"
    r"Dios|Jehová|Señor|SEÑOR|Jesús|Jesucristo|Cristo|Espíritu Santo|Espíritu"
    r")(?!" + W + r")")
PREP_END = re.compile(r"(?:^|\s)(?:a|á|al|de|del|con|por|ante|en|para|contra|sobre|tras|hacia|según|sin|desde|hasta|entre|"
                      r"delante de|junto a|cerca de)\s+(?:(?:el|la|los|las|tu|su|sus|mi|mis|nuestro|nuestra|vuestro|vuestra|este|esta|aquel|aquella)\s+)?$", re.I)
STOP = set('''Y E O U Mas Pero Entonces Luego Después Así Pues Porque Cuando Como Mientras Al Él El Ella Ellos Ellas Le Les Lo La
Los Las Me Te Se Nos Os Yo Tú Usted Ustedes Vosotros Nosotros Este Esta Estos Estas Aquel Aquella Aquellos Otra Otro Otros Uno Una
Todos Toda Todo Todas Allí Aquí Ahora Hoy Ya Sí No Oh He Ah Ay En De Del Con Por Para Sin Sobre Tras Hacia Según Desde Hasta
Entre Mi Tu Su Sus Mis Tus Que Qué Quien Quién Cual Cuál Si Ni También Tampoco Aun Aún Todavía Cada Ambos Varios Algunos
Además Finalmente Inmediatamente Enseguida Asimismo Esto Eso Aquello Ese Esa Esos Esas Cierto Ciertos Viendo Oyendo
Respondiendo Diciendo Habiendo Estando Siendo Llegando Saliendo Entrando Volviendo Mirando Tomando Llamando'''.split())
VERBY = re.compile(r"(?:ó|ió|ndo|ndose|ndole|ndoles|ronle|ronles|óle|óles|ele|eles|aba|aban|ía|ían|ieron|aron|ará|erá|irá)$")
NOSUBJ = set('''que cual cuales cuál primera segunda tercera cuarta quinta otra otro otras otros misma mismo vez veces hora noche
mañana tarde día días tiempo voz palabra palabras mano manos cabeza vista boca ojos rostro tierra cosa cosas verdad puerta casa pan
copa vaso cielo cielos mar camino ciudad monte templo agua fuego nombre sábado fiesta pascua'''.split())
CLIT = re.compile(r"[\s,]*(?:(?:le|les|lo|la|los|las|se|me|te|nos|os)\s+)*[\s,]*", re.I)
ART = re.compile(r"(?<!" + W + r")(el|la|los|las)\s+(" + W + r"+)")
FEMPL = re.compile(r"(?<!" + W + r")(ella|ellas|ellos|nosotros|vosotros|ustedes)(?!" + W + r")", re.I)

# ---------------- Glyssen ----------------
gly = collections.defaultdict(list)
for line in open(EXT + '/CharacterVerse.txt', encoding='utf-8'):
    if line.startswith('#') or line.startswith('Control') or not line.strip(): continue
    p = line.rstrip('\n').split('\t') + [''] * 10
    book, ch, vf, char, deliv, alias, qt, dflt, par, qpos = p[:10]
    if not ch.isdigit() or book not in vref.BIDX: continue
    a, b = (vf.split('-') + [vf])[:2] if '-' in vf else (vf, vf)
    if not a.isdigit() or not b.isdigit(): continue
    for v in range(int(a), int(b) + 1):
        g = vref.gidx(book, int(ch), v)
        if g is not None: gly[g].append({'c': char, 'qt': qt, 'pos': qpos, 'div': char in DIVC})

# ---------------- Copenhagen: original -> inglés ----------------
eng = json.load(open(EXT + '/eng.json'))['mappedVerses']
def expand(r):
    b, cv = r.split(' ')
    c, vv = cv.split(':')
    a, z = (vv.split('-') + [vv])[:2] if '-' in vv else (vv, vv)
    if not (a.isdigit() and z.isdigit() and c.isdigit()): return None
    return [(b, int(c), v) for v in range(int(a), int(z) + 1)]
org2eng = {}
for e, o in eng.items():
    ee, oo = expand(e), expand(o)
    if ee and oo and len(ee) == len(oo):
        for x, y in zip(ee, oo): org2eng[y] = x
def g_of(bk, ch, vs):
    key = (vref.USFM[bk - 1], ch, vs)
    return vref.gidx(*org2eng.get(key, key))

# ---------------- Clear: profundidad de cita por palabra ----------------
depths = collections.defaultdict(list)       # g -> [depth]
wpos = collections.defaultdict(dict)         # g -> {id numérico: índice}
for line in open(EXT + '/speaker-quotations/tsv/alignment-quotations-clear.tsv', encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if len(p) < 5 or not p[0].isdigit(): continue
    nid = p[1]
    if not re.fullmatch(r'\d{11,12}', nid): continue
    bk, ch, vs = int(nid[0:2]), int(nid[2:5]), int(nid[5:8])
    g = g_of(bk, ch, vs)
    if g is None: continue
    wpos[g][nid] = len(depths[g])
    depths[g].append(int(p[0]))

# atribuciones de Clear (quién dice cada cita, según la frase que la introduce)
proj = collections.defaultdict(list)          # g -> [(rs, re, etiqueta)]
for i, line in enumerate(open(EXT + '/speaker-quotations/tsv/Clear-Aligned-Projections.tsv', encoding='utf-8')):
    if i == 0: continue
    p = line.rstrip('\n').split('\t')
    if len(p) < 13: continue
    s, e, lab = p[11].strip()[1:], p[12].strip()[1:], p[6].strip()
    if not s.isdigit() or not e.isdigit(): continue
    bk, ch, vs = int(s[0:2]), int(s[2:5]), int(s[5:8])
    g = g_of(bk, ch, vs)
    if g is None: continue
    if s not in wpos[g] and s + '1' in wpos[g]: s, e = s + '1', e + '1'
    if s not in wpos[g]: continue
    n = len(depths[g])
    ie = wpos[g].get(e, n - 1)
    proj[g].append((wpos[g][s] / n, (ie + 1) / n, lab))

def runs_of(ds, lo=2):
    """tramos [rs, re] (relativos 0..1) con profundidad >= lo; las palabras sin alinear (0) toman la de sus vecinas"""
    n = len(ds)
    if not n: return []
    q = [d >= lo for d in ds]
    for i, d in enumerate(ds):
        if d == 0:
            l = next((ds[j] >= lo for j in range(i - 1, -1, -1) if ds[j] != 0), None)
            r = next((ds[j] >= lo for j in range(i + 1, n) if ds[j] != 0), None)
            q[i] = (l if l is not None else bool(r)) and (r if r is not None else bool(l))
    out, i = [], 0
    while i < n:
        if q[i]:
            j = i
            while j < n and q[j]: j += 1
            out.append([i / n, j / n]); i = j
        else: i += 1
    return out

def merge_runs(runs, ds, t):
    if len(runs) < 2: return runs
    n, L, out = len(ds), len(t), [list(runs[0])]
    for r in runs[1:]:
        a, b = out[-1][1], r[0]
        gap = [d for d in ds[int(round(a * n)):int(round(b * n))] if d]
        sl = t[max(0, int(a * L) - 6):min(L, int(b * L) + 6)]
        narr = [m for m in NARR.finditer(sl) if not FGAP.search(sl[max(0, m.start() - 2):m.end() + 30])]
        if len(gap) <= 5 and not narr and ':' not in sl.strip(' :'): out[-1][1] = r[1]
        else: out.append(list(r))
    return out

def depth_at(ds, a, b):
    """profundidad típica (la menor que no sea 0) entre las posiciones relativas a..b"""
    n = len(ds)
    if not n: return None
    i0, i1 = max(0, int(a * n)), min(n - 1, int(b * n))
    xs = [d for d in ds[i0:i1 + 1] if d]
    if not xs:
        xs = [d for d in ds[max(0, i0 - 2):i1 + 3] if d]
    return min(xs) if xs else None

# ---------------- texto español ----------------
RV, BES = vref.texts()
TXT = {'rv': RV, 'bes': BES}

def clause_start(t, c):
    k = c
    while k > 0 and t[k - 1] not in '.?!;:»”':
        k -= 1
    while k < c and t[k] in ' «“': k += 1
    return k

PLURAL = re.compile(r"(?<!" + W + r")(?:dijeron|dijéronle|dijéronles|dicen|dícenle|decían|respondieron|respondiéronle|respóndenle|pregúntanle|contestaron|"
                    r"preguntaron|preguntaban|exclamaron|clamaron|gritaron|rogaban|hablaban|han dicho|dirán|dijeren)(?!" + W + r")", re.I)
COORD = re.compile(r",?\s+(?:y|e|pero|mas|entonces)\s+", re.I)

def subject(cl, strict=False):
    """D: lo dice Dios, el Ángel de Jehová o Jesús; H: otra persona; U: no se sabe.
    Se mira la parte de la frase que tiene el verbo de decir («…, y el gobernador le preguntó»); si ahí no hay sujeto,
    el de la parte anterior («Respondió Jesús, y díjole»)."""
    if PALABRA.search(cl): return 'D'
    if re.search(r"(?<!" + W + r")(?:dije|respondí|pregunté|contesté|clamé)(?!" + W + r")", cl, re.I): return 'H'
    parts = [x for x in COORD.split(cl) if x.strip()]
    iv = max([n for n, x in enumerate(parts) if NARR.search(x)] or [len(parts) - 1])
    vm = list(NARR.finditer(parts[iv])) if parts else []
    if vm and PLURAL.fullmatch(vm[-1].group(0)): return 'H'
    for n in range(iv, -1, -1):
        r = subject1(parts[n], strict)
        if r != 'U': return r
    return 'U'

def subject1(cl, strict=False):
    for m in DIVSUBJ.finditer(cl):
        if PREP_END.search(cl[:m.start()]): continue
        return 'D'
    words = list(re.finditer(W + r"+", cl))
    for n, m in enumerate(words):
        w = m.group(0)
        if not w[0].isupper() or w in STOP or NARR.fullmatch(w) or w.isupper(): continue
        if n == 0 and VERBY.search(w): continue
        if PREP_END.search(cl[:m.start()]): continue
        return 'H'
    if strict: return 'U'
    if FEMPL.search(cl): return 'H'
    for m in INDEF.finditer(cl):
        if not PREP_END.search(cl[:m.start()]): return 'H'
    vs = [(v.start(), v.end()) for v in NARR.finditer(cl)]
    for m in ART.finditer(cl):
        if PREP_END.search(cl[:m.start()]): continue
        if m.group(2).lower() in NOSUBJ: continue
        before = any(CLIT.fullmatch(cl[m.end():a]) for a, b in vs if a >= m.end())
        after = any(CLIT.fullmatch(cl[b:m.start()]) for a, b in vs if b <= m.start())
        first = not vs and re.fullmatch(r"\s*(?:(?:y|e|entonces|mas|pero|luego)\s+)?", cl[:m.start()], re.I)
        if before or after or first: return 'H'
    return 'U'

# lo que Dios le encarga decir a alguien («les has de decir:», «diles:») no es un turno nuevo: sigue hablando Dios
INSTR = re.compile(r"(?:^\s*(?:Y\s+)?Habla\s+[aá]\s|(?<!" + W + r")(?:Ve|Anda),?\s+y\s+(?:di|habla)(?!" + W + r"))|(?<!" + W + r")(?:has de decir|habéis de decir|habrás de decir|dirás|diréis|diles|dile|di|decid|decidles|"
                   r"decirles has|decirle has|les dirás|le dirás|anúnciales|proclama|clama)(?!" + W + r")", re.I)
# «…, dice Jehová:» en medio de lo que Dios dice: es parte de lo que dice, no lo introduce
FIRSTP = re.compile(r"\s*(?:(?:Y|Entonces|Mas|Pero|Luego)\s+)?(?:yo\s+)?(?:dije|respondí|pregunté|clamé|exclamé|oré|contesté)(?!" + W + r")", re.I)
PALABRA = re.compile(r"palabra (?:de Jehová|del Señor|de Dios|del SEÑOR)", re.I)
SECOND = re.compile(r"(?<!" + W + r")(?:tú|vosotros|ustedes|" + W + r"+(?:aste|iste|asteis|isteis))(?!" + W + r")", re.I)
INDEF = re.compile(r"(?<!" + W + r")(?:ninguno|ninguna|nadie|alguno|alguna|algunos|algunas|todos|muchos|otros|unos)(?!" + W + r")", re.I)
FSTART = re.compile(r"\s*(?:(?:Por tanto|Pues|Porque|Y|Mas|Entonces|Por eso)[,\s]+)?(?:así|esto)\s+(?:dice|ha dicho|dijo)\s+(?:el\s+)?(?:Señor|Jehová)", re.I)
FGAP = re.compile(r"[\s,;:]*(?:dice|ha dicho|dijo|afirma|declara)\s+(?:el\s+)?(?:Señor|Jehová|SEÑOR)(?:\s+" + W + r"+)*[\s,;:.]*")
FORMULA = re.compile(r",\s*(?:dice|ha dicho|dijo|afirma|declara)\s+(?:el\s+)?(?:Señor|Jehová|SEÑOR)(?!" + W + r")")

def sp_turns(t, all_=False):
    """introducciones de lo que alguien dice: «…dijo:», «…respondió: «»; devuelve [(k, q, sujeto)]"""
    out = []
    for i, ch in enumerate(t):
        if ch not in ':«': continue
        if ch == '«':
            j = i - 1
            while j >= 0 and t[j] == ' ': j -= 1
            if j >= 0 and t[j] == ':': continue           # «dijo: «…»»: ya cuenta el «:»
        k = clause_start(t, i)
        cl = t[k:i]
        pal = PALABRA.search(cl)
        if (not NARR.search(cl) and not pal) or INSTR.search(cl): continue
        if SECOND.search(cl):
            if all_: out.append((k, i + 1, 'S'))
            continue
        fm = FORMULA.search(cl)
        if fm and len(re.findall(W + r"+", cl[:fm.start()])) >= 4: continue
        q = i + 1
        while q < len(t) and t[q] in ' «“': q += 1
        sj = subject(cl)
        j = k
        while sj == 'U' and j > 0 and t[:j].rstrip().endswith(';'):
            j0 = clause_start(t, len(t[:j].rstrip()) - 1)
            sj = subject(t[j0:len(t[:j].rstrip()) - 1], strict=True); j = j0
        out.append((k, q, sj))
    return out

def trim(t, s, e):
    while s < e and t[s] in ' «—,;:': s += 1
    while e > s and t[e - 1] in ' »—': e -= 1
    # una comilla “ ” suelta en un extremo queda fuera
    seg = t[s:e]
    if seg.startswith('“') and seg.count('“') > seg.count('”'): s += 1
    seg = t[s:e]
    if seg.endswith('”') and seg.count('”') > seg.count('“'): e -= 1
    m = re.search(r"[\s.,;]*\(?Selah\.?\)?[\s.]*$", t[s:e])
    if m: e = s + m.start()
    while e > s and t[e - 1] in ' »—': e -= 1
    # «…?».  → el punto de después de la comilla es de la narración
    j = t.rfind('»', s, e)
    if j >= 0 and all(c in ' .,;:»”' for c in t[j:e]): e = j
    j = t.rfind('”', s, e)
    if j >= 0 and all(c in ' .,;:»”' for c in t[j:e]) and t[s:j].count('“') <= t[s:j].count('”'): e = j
    while e > s and t[e - 1] in ' ': e -= 1
    return [s, e] if e - s >= 2 else None

def guillemet_spans(t, open0):
    spans, d, s = [], (1 if open0 else 0), (0 if open0 else None)
    for i, ch in enumerate(t):
        if ch == '«':
            if d == 0: s = i + 1
            d += 1
        elif ch == '»' and d > 0:
            d -= 1
            if d == 0 and s is not None: spans.append([s, i]); s = None
    if d > 0 and s is not None: spans.append([s, len(t)])
    return spans, d > 0

def is_intro_colon(t, i):
    return t[i] in ':«' and bool(NARR.search(t[clause_start(t, i):i]))

FCOMMA = re.compile(r"(?:dice|ha dicho|dijo)\s+(?:el\s+)?(?:Señor|Jehová|SEÑOR)(?:\s+" + W + r"+){0,5}\s*,\s*")

def start_cands(t):
    out = []
    for i, ch in enumerate(t):
        if ch in ':«':
            j = i + 1
            while j < len(t) and t[j] in ' «“': j += 1
            out.append((j, is_intro_colon(t, i)))
    for m in FCOMMA.finditer(t):
        out.append((m.end(), True))
    return out

def end_cands(t, s):
    out = []
    for i, ch in enumerate(t):
        if i < s + 2: continue
        if ch in '»:;': out.append(i)
        elif ch in '.?!': out.append(i + 1)
    return out

def snap_start(t, rs):
    L = len(t)
    if rs <= 0.04: return 0
    best = None
    for j, intro in start_cands(t):
        d = abs(j / L - rs)
        if d > 0.3: continue
        sc = d - (0.25 if intro else 0)
        if best is None or sc < best[0]: best = (sc, j)
    if best is None and rs <= 0.15: return 0
    return best[1] if best else None

def snap_end(t, s, re_, lim=None):
    L = len(t) if lim is None else lim
    if re_ * len(t) >= L - 0.04 * len(t): return L
    c = [(abs(x / len(t) - re_), x) for x in end_cands(t, s) if x <= L]
    c = [x for x in c if x[0] <= 0.3]
    if c: return min(c)[1]
    return L if re_ > 0.7 else None

def map_run(t, rs, re_):
    s = snap_start(t, rs)
    if s is None: return None
    e = snap_end(t, s, re_)
    if e is None: return None
    return trim(t, s, e)

def ends_open(t, spans, k):
    """¿la cita en rojo llega al final del versículo (y sigue en el siguiente)?"""
    if not spans: return False
    e = spans[-1][1]
    rest = t[e:]
    if k == 'bes' and '»' in rest: return False
    return all(c in ' .,;:!?»”' for c in rest)

def cut_end(t, ds, runs, s, e):
    """¿termina antes la cita (sigue narración sin otra introducción)? según Clear"""
    L = len(t)
    if not runs: return e
    r = min(runs, key=lambda x: abs(x[0] - s / L))
    n = len(ds)
    rest = [d for d in ds[int(r[1] * n):max(int(r[1] * n) + 1, int(e / L * n))] if d]
    if r[1] < e / L - 0.08 and abs(r[0] - s / L) < 0.3 and rest and sum(d <= 1 for d in rest) >= 0.6 * len(rest):
        e2 = snap_end(t, s, r[1], lim=e)
        if e2: return e2
    return e

HUMAN_LABELS = {'people', 'men', 'woman', 'women', 'king', 'servant', 'servants', 'disciples', 'prophets', 'prophet', 'sons of', 'people of',
                'men of', 'father of', 'king of', 'young man', 'brothers of', 'nation', 'nations', 'the.king', 'the.people', 'the.servants',
                'father', 'mother', 'brothers', 'brother', 'the.woman', 'the.women', 'house of', 'son of', 'man of', 'elders', 'the.elders'}
RELNARR = re.compile(r"(?<!" + W + r")(?:que|cual|cuales)\s+(?:" + W + r"+\s+){0,2}?(?:" + NARR.pattern[len("(?<!" + W + r")"):] + ")", re.I)
def who_a(cl, sj):
    """en los versículos donde habla Dios y cita a otros: ¿la cita que introduce esta frase es de otra persona?"""
    if sj == 'S': return 'H'
    vm = list(NARR.finditer(cl))
    if not vm: return sj
    last = vm[-1]
    if PLURAL.fullmatch(last.group(0)) or SECOND.fullmatch(last.group(0)): return 'H'
    rel = list(re.finditer(r"(?<!" + W + r")(?:que|cual|cuales)\s+" + W + r"+", cl[:last.start()]))
    if last.group(0).lower().endswith('ndo') and rel and not DIVSUBJ.search(cl[rel[-1].start():last.start()]): return 'H'
    m = RELNARR.search(cl)
    if m and not DIVSUBJ.search(m.group(0)): return 'H'
    return sj

def label_class(lab):
    if lab in DIV_LABELS or 'Jesus' in lab or 'Yahweh' in lab: return 'D'
    if lab in AMBIG_LABELS: return 'U'
    if lab[:1].isupper() or lab in HUMAN_LABELS: return 'H'
    return 'U'

# ---------------- cálculo ----------------
stats = collections.Counter()
res = {'rv': {}, 'bes': {}}
why = {'rv': {}, 'bes': {}}
carry = {'rv': None, 'bes': None}
qopen = {'rv': False, 'bes': False}
for g in range(31102):
    E = gly.get(g, [])
    dd = [e for e in E if e['div'] and e['qt'] in DIRECT]
    dq = [e for e in E if e['div'] and e['qt'] in QUOTED]
    hd = [e for e in E if not e['div'] and e['c'] != 'Needs Review' and e['qt'] in HTURN]
    hn = [e for e in E if not e['div'] and e['qt'] in QUOTED]
    hp = [e for e in E if not e['div'] and e['c'] != 'Needs Review' and e['qt'] == 'Potential']
    ds = depths.get(g, [])
    runs = runs_of(ds)
    nz = [d for d in ds if d]
    base = min(nz) if nz else None
    for k, T in TXT.items():
        t = T[g] if g < len(T) else ''
        if not t: continue
        gs, still = guillemet_spans(t, qopen[k]) if k == 'bes' else ([], False)
        prev_open = qopen[k]
        if k == 'bes': qopen[k] = still
        L = len(t)
        spans, case = [], None
        mode = 'A' if dd and not hd else 'C' if dd else 'B'
        if mode == 'A' and k == 'rv' and BES[g] and L > 1.5 * len(BES[g]) and sp_turns(t): mode = 'C'
        if not dd and not dq:
            tr = sp_turns(t)
            end = tr and tr[-1][1] >= len(t.rstrip())
            carry[k] = 'pend' if end and tr[-1][2] == 'D' else 'pendU' if end and tr[-1][2] == 'U' else None
            continue
        if mode == 'A':
            # A. solo habla Dios / Jesús
            case = 'A'
            whole = any(e['pos'] == 'EntireVerse' for e in dd)
            runs = merge_runs(runs, ds, t)
            cov = sum(b - a for a, b in runs)
            if runs and cov >= 0.8 and runs[0][0] <= 0.1 and runs[-1][1] >= 0.9 and not sp_turns(t): whole = True
            if runs and not (whole and runs[0][0] <= 0.1 and runs[-1][1] >= 0.9 and cov >= 0.75):
                use_g = k == 'bes' and gs and len(gs) == len(runs) and not hn and \
                    all(abs(a / L - r[0]) < 0.25 for (a, b), r in zip(gs, runs))
                spans = [trim(t, a, b) for a, b in gs] if use_g else [map_run(t, a, b) for a, b in runs]
                case += 'c' if use_g else 'r'
            elif whole or (runs and runs[0][0] <= 0.1 and runs[-1][1] >= 0.9):
                spans = [trim(t, 0, L)]; case += 'w'
            else:
                hp = hp  # (sin datos de Clear)
                # sin datos de Clear: lo que dice Glyssen y el español
                pos = {e['pos'] for e in dd}
                tr = sp_turns(t)
                if tr and ('EndOfVerse' in pos or 'ContainedWithinVerse' in pos or not pos - {'', 'Unspecified'}):
                    k0, q0, sj = tr[0]
                    if sj != 'H': spans = [trim(t, q0, L)]
                    case += 'i'
                elif not tr and carry[k] in ('red', 'pend'):
                    spans = [trim(t, 0, L)]; case += 'k'
                else:
                    case += '-'
            # quizá habla también alguien más (el profeta: «Y dije:»): fuera lo que dice esa persona
            if (hp or hn) and (base == 1 or (base is None and hp)):
                tr = [x for x in sp_turns(t, True) if base is None or (depth_at(ds, x[0] / L - 0.12, x[1] / L + 0.12) or 1) <= base]
                cut = [(x[0], tr[n + 1][0] if n + 1 < len(tr) else L) for n, x in enumerate(tr) if who_a(t[x[0]:x[1]], x[2]) == 'H']
                out = []
                for sp in spans:
                    if not sp: continue
                    parts = [list(sp)]
                    for a, b in cut:
                        nxt = []
                        for c, d in parts:
                            if b <= c or a >= d: nxt.append([c, d]); continue
                            if c < a: nxt.append([c, a])
                            if b < d: nxt.append([b, d])
                        parts = nxt
                    out += [trim(t, c, d) for c, d in parts]
                if cut: case += 'p'
                spans = out
        elif mode == 'C':
            # C. diálogo
            case = 'C'
            tr = [x for x in sp_turns(t) if base is None or (depth_at(ds, x[0] / L - 0.12, x[1] / L + 0.12) or 1) <= base]
            segs = []
            if not tr or tr[0][0] > 0:
                segs.append({'s': 0, 'e': tr[0][0] if tr else L, 'lead': True, 'who': None})
            for n, (k0, q0, sj) in enumerate(tr):
                segs.append({'s': q0, 'e': tr[n + 1][0] if n + 1 < len(tr) else L, 'lead': False, 'who': sj})
            # quién: atribución de Clear para los que no se saben
            P = proj.get(g, [])
            ts = [sg for sg in segs if not sg['lead']]
            for sg in ts: sg['ref'] = 'U'
            for p0 in P:                                   # cada atribución, al turno más cercano (si está cerca)
                if not ts: break
                n = min(range(len(ts)), key=lambda m: abs(ts[m]['s'] / L - p0[0]))
                d = abs(ts[n]['s'] / L - p0[0])
                if d < 0.15 and d <= ts[n].get('refd', 1): ts[n]['ref'], ts[n]['refd'] = label_class(p0[2]), d
            for sg in ts:
                if sg['who'] != 'U': sg['ref'] = 'U'
            # diálogo de dos (Dios o Jesús y una persona): se turnan
            parties = {'DIV'} | {e['c'] for e in hd}
            alt = {}
            if len(parties) == 2:
                known = {n: (sg['who'] if sg['who'] != 'U' else sg['ref']) for n, sg in enumerate(ts) if 'U' != (sg['who'] if sg['who'] != 'U' else sg['ref'])}
                for _ in range(4):
                    for n, sg in enumerate(ts):
                        if n in known: continue
                        nb = [known[m] for m in (n - 1, n + 1) if m in known]
                        if nb and all(x == nb[0] for x in nb): known[n] = 'H' if nb[0] == 'D' else 'D'; alt[n] = known[n]
            for n, sg in enumerate(ts):
                if sg['who'] != 'U': continue
                a, r = alt.get(n, 'U'), sg['ref']
                sg['who'] = a if a == r or r == 'U' else r if a == 'U' else 'U'
            # el principio del versículo: sigue la cita del anterior
            lead = segs[0] if segs and segs[0]['lead'] else None
            if lead:
                d0 = depth_at(ds, 0, 0.05)
                cont = (d0 is not None and d0 >= 2 and carry[k] in ('red', 'pend')) or (d0 is None and carry[k] == 'pend')
                if FIRSTP.match(t): cont = False
                ltx = t[lead['s']:lead['e']]
                if not cont and not NARR.search(FGAP.sub(' ', ltx)) and (FORMULA.search(ltx) or \
                        ((d0 is None or d0 >= 2) and carry[k] == 'pendU' and re.search(r"Hijo del? hombre", ltx))):
                    cont = True
                lead['who'] = 'D' if cont else 'H'
            for n in range(len(segs) - 1, 0, -1):
                a, b = segs[n - 1], segs[n]
                if a['who'] == 'D' and b['who'] == 'D' and not b['lead'] and FSTART.match(t[a['e']:b['s']]):
                    a['e'] = b['e']; a['keep'] = True; del segs[n]
            for sg in segs:
                if sg['who'] != 'D': continue
                s, e = sg['s'], sg['e'] if sg.get('keep') else cut_end(t, ds, runs, sg['s'], sg['e'])
                sp = trim(t, s, e)
                if sp: spans.append(sp)
            case += ''.join(sg['who'] or '?' for sg in segs)
        elif not [e for e in dq if e['qt'] == 'Quotation'] and (hn or [e for e in E if e['c'] == 'Needs Review']):
            case = 'B?'
        else:
            # B. alguien cita a Dios
            case = 'B'
            tr = [x for x in sp_turns(t) if base is None or (depth_at(ds, x[0] / L - 0.12, x[1] / L + 0.12) or 1) <= max(2, base)]
            red_t = [x for x in tr if x[2] == 'D']
            us = [x for x in tr if x[2] == 'U']
            if not red_t and len(us) == 1 and not [x for x in tr if x[2] == 'H']:
                cl = t[us[0][0]:us[0][1]]
                if len(re.findall(W + r"+", cl)) <= 8 or DIVSUBJ.search(cl): red_t = us
            for n, x in enumerate(tr):
                if x not in red_t: continue
                e = cut_end(t, ds, runs, x[1], tr[n + 1][0] if n + 1 < len(tr) else L)
                sp = trim(t, x[1], e)
                if sp: spans.append(sp)
            if not tr:
                d0 = depth_at(ds, 0, 0.05)
                if carry[k] in ('red', 'pend', 'pendU') and (d0 is None or d0 >= 2) and not FIRSTP.match(t):
                    spans = [trim(t, 0, L)]; case += 'k'
                else: case += '0'
            else:
                case += ''.join(x[2] for x in tr)
        spans = [s for s in spans if s]
        spans.sort()
        merged = []
        for s in spans:
            if merged and s[0] <= merged[-1][1]: merged[-1][1] = max(merged[-1][1], s[1])
            else: merged.append(list(s))
        spans = merged
        for n in range(len(spans) - 1, 0, -1):
            if FGAP.fullmatch(t[spans[n - 1][1]:spans[n][0]]): spans[n - 1][1] = spans[n][1]; del spans[n]
        stats[case[:2]] += 1
        why[k][g] = case
        if spans:
            res[k][g] = spans
            carry[k] = 'red' if ends_open(t, spans, k) else None
        else:
            stats['sin_rojo_' + k] += 1
            tr = sp_turns(t)
            carry[k] = 'pend' if tr and tr[-1][1] >= len(t.rstrip()) and tr[-1][2] in 'DU' else None
# ajustes a mano: pasajes que la tradición de las Biblias «letra roja» pone en rojo y que los datos no traen
#   Juan 3:16-21 (Jesús a Nicodemo), Hechos 20:35 (Pablo cita a Jesús), Lucas 9:55-56 (texto de la RV1909 y la BES)
def ovr_after(word):
    def f(t):
        i = t.rfind(word + ':')
        return [trim(t, i + len(word) + 1, len(t))] if i >= 0 else []
    return f
def ovr_until(word):
    def f(t):
        i = t.find(word)
        return [trim(t, 0, i + len(word))] if i >= 0 else []
    return f
OVR = [('JHN 3:16', None), ('JHN 3:17', None), ('JHN 3:18', None), ('JHN 3:19', None), ('JHN 3:20', None), ('JHN 3:21', None),
       ('ACT 20:35', ovr_after('dijo')), ('LUK 9:55', ovr_after('diciendo')), ('LUK 9:56', ovr_until('salvarlas.'))]
for r, f in OVR:
    g = vref.parse_usfm_ref(r)
    for k, T in TXT.items():
        sp = [trim(T[g], 0, len(T[g]))] if f is None else f(T[g])
        sp = [x for x in sp if x]
        if sp: res[k][g] = sp; why[k][g] = 'M'
# ajustes a mano: la presentación del narrador o del profeta («que decía:», «Así dice el Señor:») no va en rojo en la
#   BES donde la RV1909 ya la deja fuera (Apocalipsis 1:11 y diez de Jeremías, Ezequiel y Zacarías)
def cut_intro(t, sp):
    c = t.find(':'); j = c + 1
    while j < len(t) and t[j] == ' ': j += 1
    return [[j, sp[0][1]]] + [list(x) for x in sp[1:]] if sp and sp[0][0] == 0 and c > 0 and sp[0][1] > j else sp
INTRO_BES = ['JER 7:20', 'JER 11:11', 'JER 16:5', 'EZK 32:3', 'ZEC 2:8', 'ZEC 8:3', 'ZEC 8:4', 'ZEC 8:6', 'ZEC 8:9', 'ZEC 8:14', 'REV 1:11']
for r in INTRO_BES:
    g = vref.parse_usfm_ref(r)
    if g in res['bes']: res['bes'][g] = cut_intro(TXT['bes'][g], res['bes'][g]); why['bes'][g] = 'I'
print(sorted(stats.items()))
print('versículos en rojo: rv', len(res['rv']), 'bes', len(res['bes']))

def b36(n):
    s = ''
    while True:
        n, r = divmod(n, 36); s = '0123456789abcdefghijklmnopqrstuvwxyz'[r] + s
        if not n: return s
out = []
for k in ('rv', 'bes'):
    parts, last = [], 0
    T = TXT[k]
    for g in sorted(res[k]):
        sp = res[k][g]
        full = len(sp) == 1 and list(sp[0]) == [0, len(T[g])]
        parts.append(b36(g - last) + ('' if full else ':' + ','.join(b36(a) + '-' + b36(b) for a, b in sp)))
        last = g
    out.append(k + ':' + ';'.join(parts))
open('../build/data/rojo.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
json.dump({'res': {k: {str(g): v for g, v in res[k].items()} for k in res}, 'why': {k: {str(g): v for g, v in why[k].items()} for k in why}},
          open('/tmp/rojo_res.json', 'w'))
import os; print('rojo.txt', os.path.getsize('../build/data/rojo.txt'), 'bytes')
