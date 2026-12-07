"""Archivos de «Hebreo, arameo y griego» para Conexiones de la Biblia.
Toma lo que dejó build_orig.py (palabras por versículo, con la numeración de la KJV que usa la página) y escribe:
  data/orig/b01.txt … b66.txt  una línea por versículo; palabras separadas por tabulador:
                               original|transliteración|significado|gramática|ids
  data/orig/lexH.json, lexG.json  léxico de cada testamento (palabra de diccionario, transliteración, significado,
                               clase de palabra), las etiquetas de gramática y cuántas veces aparece cada número Strong
  data/orig/concH.txt, concG.txt  en qué versículos aparece cada número Strong (diferencias en base 36)
Fuentes: STEPBible-Data (Tyndale House, CC BY 4.0): TAHOT, TAGNT, TBESH, TBESG. Significados del AT y de las palabras
de diccionario del NT: traducción al español de las glosas inglesas de TBESH/TBESG. Traducción palabra por palabra del NT:
columna española de TAGNT (OpenGNT, CC BY-SA 4.0)."""
import json, re, glob, collections, unicodedata, os, sys
W = '..'; O = f'{W}/scripts/orig'; OUT = f'{W}/build/data/orig'
os.makedirs(OUT, exist_ok=True)
T = json.load(open(f'{O}/_tmp_ids.json', encoding='utf-8'))
idlist, es_rend = T['idlist'], T['es_rend']
B = json.load(open(f'{O}/_tmp_books.json', encoding='utf-8'))
NAMES = {**json.load(open(f'{O}/names_es.json', encoding='utf-8')), **json.load(open(f'{O}/names_g.json', encoding='utf-8'))}
NH = sum(1 for s in idlist if s[0] == 'H')
assert all(s[0] == 'H' for s in idlist[:NH]) and all(s[0] == 'G' for s in idlist[NH:])

def lexrows(fn, pre):
    out = {}
    for line in open(fn, encoding='utf-8'):
        p = line.rstrip('\n').split('\t')
        if len(p) > 7 and re.match(r'^' + pre + r'\d{4}', p[0]): out[p[1].split('=')[0].strip()] = p
    return out
LH = lexrows(f'{W}/dl2/TBESH_-_Transl.txt', 'H'); LG = lexrows(f'{W}/dl2/TBESG_-_Transl.txt', 'G')
def lexent(s):
    L = LH if s[0] == 'H' else LG
    return L.get(s) or L.get(s[:5]) or L.get(s[:5] + 'G')

def trdict(todo, pat):
    en = [l.rstrip('\n').split('\t') for l in open(f'{O}/{todo}', encoding='utf-8')]
    d = {}
    for f in sorted(glob.glob(f'{O}/{pat}')):
        for l in open(f, encoding='utf-8'):
            n, s = l.rstrip('\n').split('\t'); d[en[int(n) - 1][0]] = s
    return d
HE = trdict('todo_glosses.tsv', 'es_0*.tsv'); GR = trdict('todo_glosses_g.tsv', 'esg_0*.tsv')

# ---------- prefijos y sufijos del hebreo (H9001…H9049) ----------
PREF = {'H9001': 'y', 'H9002': 'y', 'H9003': 'en', 'H9004': 'como', 'H9005': 'a', 'H9006': 'de', 'H9007': 'que', 'H9008': '¿?', 'H9009': 'el',
        'H9010': 'el', 'H9011': 'hacia', 'H9012': '[énfasis]', 'H9013': '[énfasis]'}
POSS = {'H9020': 'mi', 'H9021': 'tu', 'H9022': 'tu', 'H9023': 'su', 'H9024': 'su', 'H9025': 'nuestro', 'H9026': 'vuestro', 'H9027': 'vuestro', 'H9028': 'su', 'H9029': 'su'}
CLIT = {'H9030': 'me', 'H9031': 'te', 'H9032': 'te', 'H9033': 'lo', 'H9034': 'la', 'H9035': 'nos', 'H9036': 'os', 'H9037': 'os', 'H9038': 'los', 'H9039': 'las'}
TONIC = {'H9030': 'mí', 'H9031': 'ti', 'H9032': 'ti', 'H9033': 'él', 'H9034': 'ella', 'H9035': 'nosotros', 'H9036': 'vosotros', 'H9037': 'vosotras', 'H9038': 'ellos', 'H9039': 'ellas',
         'H9040': 'yo', 'H9041': 'tú', 'H9042': 'tú', 'H9043': 'él', 'H9044': 'ella', 'H9045': 'nosotros', 'H9046': 'vosotros', 'H9047': 'vosotras', 'H9048': 'ellos', 'H9049': 'ellas'}
SUFG = {'H9020': 'mi (de mí)', 'H9021': 'tu (de ti)', 'H9022': 'tu (de ti, mujer)', 'H9023': 'su (de él)', 'H9024': 'su (de ella)', 'H9025': 'nuestro', 'H9026': 'vuestro',
        'H9027': 'vuestro (de vosotras)', 'H9028': 'su (de ellos)', 'H9029': 'su (de ellas)', 'H9030': 'me / mí', 'H9031': 'te / ti', 'H9032': 'te / ti (mujer)', 'H9033': 'lo / él',
        'H9034': 'la / ella', 'H9035': 'nos / nosotros', 'H9036': 'os / vosotros', 'H9037': 'os / vosotras', 'H9038': 'los / ellos', 'H9039': 'las / ellas',
        'H9040': 'yo', 'H9041': 'tú', 'H9042': 'tú (mujer)', 'H9043': 'él', 'H9044': 'ella', 'H9045': 'nosotros', 'H9046': 'vosotros', 'H9047': 'vosotras', 'H9048': 'ellos', 'H9049': 'ellas',
        'H9001': 'y', 'H9002': 'y', 'H9003': 'en, con', 'H9004': 'como', 'H9005': 'a, para', 'H9006': 'de, desde', 'H9007': 'que', 'H9008': '¿…? (pregunta)', 'H9009': 'el, la (artículo)',
        'H9010': 'el, la (artículo arameo)', 'H9011': 'hacia', 'H9012': '(énfasis)', 'H9013': '(énfasis)'}
EXTRA = {'H0853': '[obj.] (señala el complemento directo; no se traduce)',
         # la glosa inglesa coincide con una del hebreo, pero aquí el sentido es otro
         'G4771': 'tú', 'G1565': 'aquel', 'G2570G': 'bueno', 'G0018': 'bueno', 'G3367': 'nada', 'G1799': 'delante de', 'G5043': 'hijo',
         'G3860': 'entregar', 'G1577': 'iglesia', 'G1161': 'pero/y', 'G5100': 'alguno', 'G3739': 'el cual', 'G4198': 'ir', 'G6063': 'saber',
         'H6310G': 'boca', 'H3066G': 'en lengua de Judá', 'H3066': 'en lengua de Judá'}

# ---------- significado en español ----------
missing = collections.Counter()
def gloss_es(s, e):
    if s in SUFG: return SUFG[s]
    if s in EXTRA: return EXTRA[s]
    en = e[6].strip() if e else ''
    if e and e[5].startswith('N:'):
        v = NAMES.get(s)
        if v and v[:1].isupper():
            last = e[5].split(' / ')[0].split('-')[-1]
            if last.endswith('G') and v.endswith('s') and not en.endswith('s'): v = v[:-1]   # gentilicio en singular
            return v
        return (HE if s[0] == 'H' else GR).get(en) or (GR if s[0] == 'H' else HE).get(en) or v or en
    g = (HE if s[0] == 'H' else GR).get(en) or (GR if s[0] == 'H' else HE).get(en)
    if g is None: missing[s[0] + ' ' + en] += 1; return en
    return g
def first_alt(g):
    if '/' in g and '(' not in g: g = g.split('/')[0].strip()
    return g
def base_gloss(g):
    """lo que va bajo la palabra: el sentido básico («mano: poder» → «mano») y la primera opción («a/para» → «a»)"""
    if not g.startswith('[') and ':' in g: g = g.split(':')[0].strip() or g
    return first_alt(g)
STOP = set('to be the a an of in on with and or for at by from up out down off over his her their my your our its he she it they we you i me him them us is was were are been will shall not no let do did does have has had who which that this these those [ ] < >'.split())
def toks(x): return [w for w in re.findall(r"[a-z]+", x.lower()) if w not in STOP and len(w) >= 3]
def hit(a, b): return any(x.startswith(y) or y.startswith(x) for x in a for y in b)
def sense_gloss(g, en_gloss, ctx):
    """«base: sentido»: el sentido si la traducción inglesa del versículo lo usa y no la base («first: beginning» → «principio»)"""
    if g.startswith('[') or ':' not in g or ':' not in en_gloss: return base_gloss(g)
    b, s_ = [x.strip() for x in g.split(':', 1)]
    eb, es_ = [x.strip() for x in en_gloss.split(':', 1)]
    c = toks(ctx)
    if s_ and hit(c, toks(es_)) and not hit(c, toks(eb)): return first_alt(s_)
    return first_alt(b or g)
FEM_END = ('ión', 'dad', 'tad', 'tud', 'umbre', 'ie', 'sis')
MASC_A = set('día profeta mapa problema planeta idioma poema tema sistema monarca patriarca tetrarca maná cometa enigma dogma drama clima anatema jehová '
             'tropa pirata guía centinela atleta artista homicida idólatra hipócrita israelita levita fariseo centurión escorpión gorrión'.split())
EL_FEM = set('agua alma arca águila hacha arma ala área aula asa haba hada habla ancla ansia alba arpa asta hambre ave'.split())
FEM_W = set('mano carne sangre noche muerte fe ley grey voz paz luz cruz vez raíz nariz cerviz perdiz codorniz hoz coz nuez faz tez mujer imagen virgen miel sal '
            'piel cárcel señal hiel cal razón flor labor nube nave llave fuente frente gente mente serpiente simiente torre calle sed red vid pared merced madre '
            'tarde parte suerte corte nieve fiebre leche base clase tribu mies res sien ubre urbe hueste costumbre lumbre muchedumbre'.split())
def article_for(word, code):
    """«el» o «la» para el artículo hebreo: por el género de la palabra española; con adjetivos y participios, por el del hebreo"""
    if code[:1] == 'A' and len(code) > 2: return 'la' if code[2] == 'f' else 'el'
    if code[:1] == 'V' and len(code) > 3 and code[2] in 'rs': return 'la' if code[3] == 'f' else 'el'
    w = re.sub(r'[()¿?¡!\[\]]', '', word).strip().lower().split(' ')[0] if word else ''
    if not w or w in EL_FEM: return 'el'
    if w in FEM_W or w.endswith(FEM_END) or (w.endswith('a') and w not in MASC_A): return 'la'
    return 'el'
assert article_for('tierra', 'Ncfsa') == 'la' and article_for('cielo', 'Ncmpa') == 'el' and article_for('agua', 'Ncmpa') == 'el' and article_for('ciudad', 'Ncfsa') == 'la'
assert article_for('grande', 'Aafsa') == 'la' and article_for('día', 'Ncmsa') == 'el'

# ---------- clase de palabra del léxico ----------
PD = {'Adv': 'adverbio', 'ADV': 'adverbio', 'ADV-C': 'adverbio comparativo', 'ADV-I': 'adverbio interrogativo', 'ADV-N': 'adverbio negativo', 'ADV-T': 'adverbio',
      'Cond': 'partícula condicional', 'COND': 'partícula condicional', 'Conj': 'conjunción', 'CONJ': 'conjunción', 'CONJ-N': 'conjunción negativa',
      'DemP': 'pronombre demostrativo', 'D': 'pronombre demostrativo', 'Intg': 'partícula interrogativa', 'I': 'pronombre interrogativo',
      'Intj': 'interjección', 'INJ': 'interjección', 'Neg': 'partícula negativa', 'PRT-N': 'partícula negativa', 'Part': 'partícula', 'PRT': 'partícula',
      'PRT-I': 'partícula interrogativa', 'P': 'pronombre personal', 'P-1': 'pronombre personal', 'P-2': 'pronombre personal', 'Prep': 'preposición',
      'PREP': 'preposición', 'RelP': 'pronombre relativo', 'R': 'pronombre relativo', 'IndP': 'pronombre indefinido', 'X': 'pronombre indefinido',
      'C-': 'pronombre recíproco', 'F-3': 'pronombre reflexivo', 'K': 'pronombre correlativo', 'Q': 'pronombre correlativo', 'T': 'artículo'}
def pos_label(m):
    m = m.split(' / ')[0].split('/ ')[0].split('+')[0].strip()
    lang, _, t = m.partition(':')
    if lang == 'N':
        if 'PG' in t or 'LG' in t: return 'gentilicio'
        if t.endswith('-P'): return 'nombre propio de persona' + (' (mujer)' if '-F-' in t else '')
        if t.endswith('L'): return 'nombre de lugar'
        if t.endswith('T') or t.endswith('TG'): return 'título o nombre'
        return 'nombre propio'
    t = t.strip()
    if t in PD: return PD[t]
    G = {'M': 'masculino', 'F': 'femenino', 'N': 'neutro', 'M/F': 'masculino o femenino', 'M/N': 'masculino o neutro'}
    if t.startswith('N'):
        if t in ('N-LI',): return 'letra'
        if t.endswith('--T'): return 'título'
        g = t[2:] if t.startswith('N-') else ''
        return 'sustantivo' + (' ' + G[g] if g in G else '')
    if t.startswith('V'): return 'verbo'
    if t.startswith('A-NUI'): return 'número'
    if t in ('A--C',): return 'adjetivo comparativo'
    if t in ('A--S',): return 'adjetivo superlativo'
    if t.startswith('A') and not t.startswith('Adv') and not t.startswith('ADV'): return 'adjetivo'
    D = PD
    _unused = {'Adv': 'adverbio', 'ADV': 'adverbio', 'ADV-C': 'adverbio comparativo', 'ADV-I': 'adverbio interrogativo', 'ADV-N': 'adverbio negativo', 'ADV-T': 'adverbio',
         'Cond': 'partícula condicional', 'COND': 'partícula condicional', 'Conj': 'conjunción', 'CONJ': 'conjunción', 'CONJ-N': 'conjunción negativa',
         'DemP': 'pronombre demostrativo', 'D': 'pronombre demostrativo', 'Intg': 'partícula interrogativa', 'I': 'pronombre interrogativo',
         'Intj': 'interjección', 'INJ': 'interjección', 'Neg': 'partícula negativa', 'PRT-N': 'partícula negativa', 'Part': 'partícula', 'PRT': 'partícula',
         'PRT-I': 'partícula interrogativa', 'P': 'pronombre personal', 'P-1': 'pronombre personal', 'P-2': 'pronombre personal', 'Prep': 'preposición',
         'PREP': 'preposición', 'RelP': 'pronombre relativo', 'R': 'pronombre relativo', 'IndP': 'pronombre indefinido', 'X': 'pronombre indefinido',
         'C-': 'pronombre recíproco', 'F-3': 'pronombre reflexivo', 'K': 'pronombre correlativo', 'Q': 'pronombre correlativo', 'T': 'artículo'}
    if t in D: return D[t]
    if t.startswith('PerP'): return 'pronombre personal'
    if m in ('Prefix',): return 'prefijo'
    if m in ('Suffix',) or re.match(r'^[POS][sp]\d', m): return 'sufijo'
    return ''

# ---------- gramática del AT (códigos de OSHB, con los añadidos de STEPBible) ----------
GEN = {'m': 'masculino', 'f': 'femenino', 'b': 'común', 'c': 'común'}
NUM = {'s': 'singular', 'p': 'plural', 'd': 'dual'}
STA = {'a': '', 'c': 'constructo', 'd': 'determinado'}
PER = {'1': '1.ª persona', '2': '2.ª persona', '3': '3.ª persona'}
STEM_H = {'q': 'Qal', 'N': 'Nifal', 'p': 'Piel', 'P': 'Pual', 'h': 'Hifil', 'H': 'Hofal', 't': 'Hitpael', 'o': 'Polel', 'O': 'Polal', 'r': 'Hitpolel', 'm': 'Poel',
          'M': 'Poal', 'k': 'Palel', 'K': 'Pulal', 'Q': 'Qal pasivo', 'l': 'Pilpel', 'L': 'Polpal', 'f': 'Hitpalpel', 'D': 'Nitpael', 'j': 'Pealal', 'i': 'Pilel',
          'u': 'Hotpaal', 'c': 'Tifil', 'v': 'Hishtafel', 'w': 'Nitpalel', 'y': 'Nitpoel', 'z': 'Hitpoel'}
STEM_A = {'q': 'Peal', 'Q': 'Peil', 'u': 'Hitpeel', 'p': 'Pael', 'P': 'Itpaal', 'M': 'Hitpaal', 'a': 'Afel', 'h': 'Hafel', 's': 'Safel', 'e': 'Shafel', 'H': 'Hofal',
          'i': 'Itpeel', 't': 'Hishtafel', 'v': 'Ishtafel', 'w': 'Hitafel', 'o': 'Polel', 'z': 'Itpoel', 'r': 'Hitpolel', 'f': 'Hitpalpel', 'b': 'Hefal', 'c': 'Tifel',
          'm': 'Poel', 'l': 'Palpel', 'L': 'Itpalpel', 'O': 'Itpolel', 'G': 'Itafal'}
CNJ = {'p': 'perfecto', 'q': 'perfecto consecutivo', 'i': 'imperfecto', 'w': 'imperfecto consecutivo', 'u': 'imperfecto con vav', 'h': 'cohortativo',
       'j': 'yusivo', 'v': 'imperativo', 'r': 'participio activo', 's': 'participio pasivo', 'a': 'infinitivo absoluto', 'c': 'infinitivo constructo'}
def gns(x):                          # género, número y estado: «mpc» → «masculino plural · constructo»
    out = []
    g = GEN.get(x[0:1], ''); n = NUM.get(x[1:2], ''); s = STA.get(x[2:3], '')
    a = ' '.join(t for t in (g, n) if t)
    if a: out.append(a)
    if s: out.append(s)
    return out
def png(x):                          # persona, género y número: «3ms»
    a = ' '.join(t for t in (PER.get(x[0:1], ''), GEN.get(x[1:2], ''), NUM.get(x[2:3], '')) if t)
    return [a] if a else []
def ot_part(lang, p):
    k, r = p[:1], p[1:]
    if k == 'C': return 'conjunción'
    if k == 'c': return 'conjunción (vav consecutiva)'
    if k == 'D': return 'adverbio'
    if k == 'R': return 'preposición con artículo' if r.startswith('d') else 'preposición'
    if k == 'T':
        return {'a': 'partícula afirmativa' if lang == 'H' else 'artículo (arameo)', 'c': 'partícula conjuntiva', 'd': 'artículo', 'e': 'partícula exhortativa',
                'i': 'partícula interrogativa', 'j': 'interjección', 'm': 'partícula demostrativa', 'n': 'partícula negativa',
                'o': 'marca de complemento directo', 'r': 'partícula relativa'}.get(r[:1], 'partícula')
    if k == 'N':
        t, rest = r[:1], r[1:]
        if t == 'p':
            return {'m': 'nombre propio de persona', 'f': 'nombre propio de mujer', 'l': 'nombre de lugar', 't': 'nombre divino'}.get(rest[:1], 'nombre propio')
        head = {'c': 'sustantivo', 'g': 'gentilicio', 't': 'sustantivo (título)'}.get(t, 'sustantivo')
        return ' · '.join([head] + gns(rest))
    if k == 'A':
        head = {'a': 'adjetivo', 'c': 'número', 'g': 'gentilicio', 'o': 'número ordinal'}.get(r[:1], 'adjetivo')
        return ' · '.join([head] + gns(r[1:]))
    if k == 'P':
        head = {'d': 'pronombre demostrativo', 'f': 'pronombre indefinido', 'i': 'pronombre interrogativo', 'p': 'pronombre personal', 'r': 'pronombre relativo'}.get(r[:1], 'pronombre')
        return ' · '.join([head] + png(r[1:]))
    if k == 'S':
        t = r[:1]
        if t == 'd': return 'sufijo de dirección («hacia»)'
        if t == 'h': return 'sufijo enfático'
        if t == 'n': return 'sufijo enfático'
        return ' · '.join(['sufijo pronominal'] + png(r[1:]))
    if k == 'V':
        stem = (STEM_A if lang == 'A' else STEM_H).get(r[:1], '')
        c = r[1:2]; rest = r[2:]
        out = ['verbo ' + stem if stem else 'verbo', CNJ.get(c, '')]
        if c in 'rs': out += gns(rest)
        elif c not in 'ac': out += png(rest)
        return ' · '.join(t for t in out if t)
    return ''
def ot_label(code):
    lang = code[:1]
    parts = [x for x in code[1:].split('/') if x]
    labs = [ot_part(lang, p) for p in parts]
    for i, p in enumerate(parts):
        if p.startswith('Rd') and i + 1 < len(parts) and parts[i + 1].startswith('S'): labs[i] = 'preposición'
    return lang + '|' + ' + '.join(labs)

# ---------- gramática del NT (códigos de Robinson, con los añadidos de STEPBible) ----------
CASE = {'N': 'nominativo', 'G': 'genitivo', 'D': 'dativo', 'A': 'acusativo', 'V': 'vocativo'}
NUMG = {'S': 'singular', 'P': 'plural'}
GENG = {'M': 'masculino', 'F': 'femenino', 'N': 'neutro'}
TENSE = {'P': 'presente', 'I': 'imperfecto', 'F': 'futuro', 'A': 'aoristo', 'R': 'perfecto', 'L': 'pluscuamperfecto'}
VOICE = {'A': 'activo', 'M': 'medio', 'P': 'pasivo', 'E': 'medio o pasivo', 'D': 'medio (deponente)', 'O': 'pasivo (deponente)', 'N': 'medio o pasivo (deponente)',
         'Q': 'activo (impersonal)', 'X': ''}
MOOD = {'I': 'indicativo', 'S': 'subjuntivo', 'O': 'optativo', 'M': 'imperativo', 'N': 'infinitivo', 'P': 'participio', 'R': 'participio imperativo'}
def cng(x):                          # caso, número y género: «NSM»
    a = ' '.join(t for t in (CASE.get(x[0:1], ''), NUMG.get(x[1:2], ''), GENG.get(x[2:3], '')) if t)
    return [a] if a else []
def nt_part(p):
    seg = p.split('-')
    h = seg[0]; s1 = seg[1] if len(seg) > 1 else ''; ext = '-'.join(seg[2:])
    SIMPLE = {'PREP': 'preposición', 'CONJ': 'conjunción', 'ADV': 'adverbio', 'PRT': 'partícula', 'COND': 'partícula condicional', 'INJ': 'interjección',
              'HEB': 'palabra hebrea', 'ARAM': 'palabra aramea'}
    if h in SIMPLE:
        lab = SIMPLE[h]
        add = {'N': 'negativa' if h in ('PRT', 'CONJ') else 'negativo', 'I': 'interrogativa' if h == 'PRT' else 'interrogativo', 'C': 'comparativo',
               'HEB': '(hebreo)', 'ARAM': '(arameo)', 'T': ''}.get(s1, '')
        return (lab + ' ' + add).strip()
    if h == 'V':
        m = re.match(r'^(2?)([PIFARL])([AMPEDONQX])([ISOMNPR])$', s1)
        if not m: return 'verbo'
        two, t, v, md = m.groups()
        tense = ('segundo ' if two else '') + TENSE[t]
        out = ['verbo']
        if md in 'PR': out.append(' '.join(x for x in (MOOD[md], tense, VOICE[v]) if x)); out += cng(ext.split('-')[0])
        elif md == 'N': out.append(' '.join(x for x in (MOOD[md], tense, VOICE[v]) if x))
        else:
            out.append(' '.join(x for x in (tense, MOOD[md], VOICE[v]) if x))
            pn = ext.split('-')[0]
            if re.match(r'^[123][SP]$', pn): out.append(PER[pn[0]] + ' ' + NUMG[pn[1]])
        return ' · '.join(out)
    if h == 'N':
        if s1 in ('PRI',): return 'nombre propio (indeclinable)'
        if s1 in ('LI',): return 'letra'
        if s1 in ('OI',): return 'número (indeclinable)'
        head = {'P': 'nombre propio de persona', 'L': 'nombre de lugar', 'T': 'título', 'PG': 'gentilicio', 'LG': 'gentilicio',
                'ARAM': 'sustantivo (arameo)', 'HEB': 'sustantivo (hebreo)'}.get(ext, 'sustantivo')
        return ' · '.join([head] + cng(s1))
    if h == 'A':
        if s1 in ('NUI',): return 'número (indeclinable)'
        head = {'C': 'adjetivo comparativo', 'S': 'adjetivo superlativo', 'N': 'adjetivo negativo', 'LG': 'gentilicio', 'PG': 'gentilicio'}.get(ext, 'adjetivo')
        return ' · '.join([head] + cng(s1))
    if h == 'T': return ' · '.join(['artículo'] + cng(s1))
    PRON = {'P': 'pronombre personal', 'R': 'pronombre relativo', 'C': 'pronombre recíproco', 'D': 'pronombre demostrativo', 'K': 'pronombre correlativo',
            'I': 'pronombre interrogativo', 'X': 'pronombre indefinido', 'Q': 'pronombre correlativo o interrogativo', 'F': 'pronombre reflexivo', 'S': 'adjetivo posesivo'}
    if h in PRON:
        out = [PRON[h]]
        m = re.match(r'^([123])([NGDAV][SP][MFN]?|[SP][NGDAV][SP][MFN])?$', s1)
        if h == 'S' and re.match(r'^[123][SP][NGDAV][SP][MFN]$', s1):
            out.append(PER[s1[0]] + ' ' + NUMG[s1[1]] + ' (poseedor)'); out += cng(s1[2:])
        elif re.match(r'^[123][NGDAV][SP][MFN]?$', s1):
            out.append(PER[s1[0]]); out += cng(s1[1:])
        else: out += cng(s1)
        return ' · '.join(out)
    return ''
def nt_label(code):
    parts = [re.sub(r'^G\d{4}[A-Za-z]?=', '', x.strip()) for x in code.split(' + ')]
    return 'G|' + ' + '.join(nt_part(p) for p in parts)

# ---------- transliteraciones ----------
VOW = 'aeiouāēīōū'
ACC = {'a': 'á', 'e': 'é', 'i': 'í', 'o': 'ó', 'u': 'ú', 'ā': 'ā́', 'ē': 'ḗ', 'ī': 'ī́', 'ō': 'ṓ', 'ū': 'ū́'}
def tr_lemma_heb(tr, heb):
    """«re.shit» → «reshít»: la tónica es la última sílaba, o la penúltima si el léxico la marca (֫)"""
    syl = [x for x in tr.replace('-', '.').split('.') if x]
    voc = [i for i, x in enumerate(syl) if any(c in VOW for c in x.lower())]
    if len(voc) < 2: return ''.join(syl).lower()
    k = voc[-2] if '֫' in heb else voc[-1]
    x = syl[k].lower()
    for j, ch in enumerate(x):
        if ch in ACC: syl[k] = x[:j] + ACC[ch] + x[j + 1:]; break
    return ''.join(s.lower() if i != k else s for i, s in enumerate(syl))
GRL = {'α': 'a', 'β': 'b', 'γ': 'g', 'δ': 'd', 'ε': 'e', 'ζ': 'z', 'η': 'e', 'θ': 'th', 'ι': 'i', 'κ': 'k', 'λ': 'l', 'μ': 'm', 'ν': 'n', 'ξ': 'x', 'ο': 'o',
       'π': 'p', 'ρ': 'r', 'σ': 's', 'ς': 's', 'τ': 't', 'υ': 'u', 'φ': 'f', 'χ': 'j', 'ψ': 'ps', 'ω': 'o', 'ϊ': 'i', 'ϋ': 'u'}
GVOW = set('αεηιουω')
def gr_tr(word):
    """translitera como la Concordancia Strong en español: χ y el espíritu áspero → «j», tilde donde va el acento griego"""
    w = unicodedata.normalize('NFD', word)
    out = []
    for token in re.split(r'([^\ẁ-ͯͅ]+)', w):
        if not token or not re.search(r'[Ͱ-Ͽἀ-῿]', unicodedata.normalize('NFC', token)): continue
        base = [c for c in token if not unicodedata.combining(c)]
        marks = []                                    # marcas de cada letra base
        for c in token:
            if unicodedata.combining(c): marks[-1].append(c) if marks else None
            else: marks.append([])
        cap = base[0].isupper()
        rough = any('̔' in m for i, m in enumerate(marks[:2]) if base[i].lower() in GVOW)
        s = ''
        low = [c.lower() for c in base]
        i = 0
        while i < len(low):
            c = low[i]; nx = low[i + 1] if i + 1 < len(low) else ''
            if c == 'γ' and nx in 'γκξχ': s += 'n'; i += 1; continue
            t = GRL.get(c, c if c.isascii() else '')
            if c in GVOW and any(a in marks[i] for a in ('́', '̀', '͂')) and t in ACC: t = ACC[t]
            s += t; i += 1
        if rough and not low[0] == 'ρ': s = 'j' + s
        if cap: s = s[:1].upper() + s[1:]
        out.append(s)
    return ' '.join(out)
for a, b in (('λόγος', 'lógos'), ('Χριστός', 'Jristós'), ('ἀγάπη', 'agápe'), ('ἅγιος', 'jágios'), ('Ἰησοῦς', 'Iesoús'), ('οὗτος', 'joútos'), ('ἄγγελος', 'ángelos'),
             ('υἱός', 'juiós'), ('θεός', 'theós'), ('ψυχή', 'psujé'), ('ῥῆμα', 'réma')):
    assert gr_tr(a) == b, (a, gr_tr(a), b)
assert tr_lemma_heb('re.shit', 'רֵאשִׁית') == 'reshít' and tr_lemma_heb('o.hel', 'אֹ֫הֶל') == 'óhel', (tr_lemma_heb('o.hel', 'אֹ֫הֶל'))

HEB_MARKS = re.compile('[֑-ֽ֯׀׃׆]')
def clean_lemma(s): return unicodedata.normalize('NFC', HEB_MARKS.sub('', s)).strip()

# ---------- léxico ----------
def hkey(x): return re.sub(r'[\u05be\s/\-]', '', unicodedata.normalize('NFC', HEB_MARKS.sub('', x)).replace('\u05ba', '\u05b9'))
form_tr = {}
for bi in range(39):
    for ws in B[str(bi)].values():
        for w in ws:
            if len(w[2]) == 1:
                i = -1 - w[2][0]
                form_tr.setdefault(i, {}).setdefault(hkey(w[0]), w[1].rstrip('-'))
lex, base_of, bases = [], [], {}
for s in idlist:
    e = lexent(s)
    g = gloss_es(s, e)
    lemma = unicodedata.normalize('NFC', clean_lemma(e[3])) if e else ''
    if s[0] == 'H': ltr = (form_tr.get(len(lex), {}).get(hkey(e[3])) or tr_lemma_heb(e[4], e[3])) if e else ''
    else: ltr = gr_tr(e[3]) if e else ''
    pos = pos_label(e[5].strip()) if e else ''
    if s in SUFG: pos = 'prefijo' if s in PREF and s not in ('H9010', 'H9011', 'H9012', 'H9013') else 'sufijo'
    m = re.match(r'^([HG])(\d{4})', s)
    b = None if (s.startswith('H9') and int(s[1:5]) >= 9000) else m.group(1) + str(int(m.group(2)))
    lex.append([lemma, ltr, g, pos]); base_of.append(b)
    if b and b not in bases: bases[b] = len(bases)

# ---------- palabras de cada versículo ----------
kjv = json.load(open(f'{W}/kjv/en_kjv.json', encoding='utf-8-sig'))
vstart, acc = [], 0
for bk in kjv: vstart.append(acc); acc += sum(len(ch) for ch in bk['chapters'])
vstart.append(acc)
def b36(n):
    d = '0123456789abcdefghijklmnopqrstuvwxyz'; s = ''
    while True:
        s = d[n % 36] + s; n //= 36
        if not n: return s
grams = {'H': {}, 'G': {}}
def gram_index(t, code):
    g = grams[t]
    if code not in g: g[code] = len(g)
    return g[code]
PUN_ES = re.compile(r'[¶¿?¡!.,;:·"“”]')
def contract(a, b):
    if b == 'el' and a in ('a', 'de'): return a + 'l'
    return None
def ot_gloss(ids, parts, ctx):
    """significado básico de cada parte, en el orden del español: «y-a-su-hijo», «matar-lo», «a-él», «hacia-la-tierra»"""
    sids = [idlist[x if x >= 0 else -1 - x] for x in ids]
    m = next(i for i, x in enumerate(ids) if x < 0)
    e = lexent(sids[m])
    main_code = parts[m] if m < len(parts) else ''
    pron = sids[m] in TONIC or sids[m] in POSS
    if sids[m] in TONIC: mid = TONIC[sids[m]]                       # «לָנוּ»: STEP marca el sufijo como palabra principal → «a-nosotros»
    elif sids[m] in PREF: mid = PREF[sids[m]]
    else: mid = sense_gloss(lex[-1 - ids[m]][2], e[6].strip() if e else '', ctx)
    art = article_for(mid, main_code)
    pre = []
    for i in range(m):
        s, code = sids[i], parts[i] if i < len(parts) else ''
        g = PREF.get(s) or base_gloss(lex[ids[i]][2])
        pre.append(art if s == 'H9009' else g)
        if code.startswith('Rd') and s in ('H9003', 'H9004', 'H9005', 'H9006') and not pron: pre.append(art)
    before, after = [], []
    for i in range(m + 1, len(ids)):
        s = sids[i]
        if s in ('H9012', 'H9013'): continue
        if s == 'H9010': before.append(art)
        elif s == 'H9011': before.append(PREF[s])
        elif s in POSS: before.append(POSS[s] + ('' if POSS[s] not in ('nuestro', 'vuestro') or art != 'la' else '')[:0] if art != 'la' or POSS[s] not in ('nuestro', 'vuestro') else POSS[s][:-1] + 'a')
        elif s in CLIT:
            if main_code.startswith('V'): after.append(CLIT[s])
            else: after.append(TONIC[s])
        elif s in TONIC: after.append(TONIC[s])
        else: after.append(base_gloss(lex[ids[i]][2]))
    if sids[m] == 'H0853':
        mid = '[obj.]' if not after else 'a'
    seq = pre + before + [mid] + after
    out = []
    for g in seq:                                    # «a-el» → «al», «de-el» → «del»
        if out and contract(out[-1], g): out[-1] = contract(out[-1], g); continue
        out.append(g)
    return '-'.join(out)
counts = collections.defaultdict(lambda: [0, set()])
for bi in range(66):
    t = 'H' if bi < 39 else 'G'
    lines = []
    vv = B[str(bi)]
    for vi in range(vstart[bi], vstart[bi + 1]):
        ws = vv.get(str(vi), [])
        out = []
        for w in ws:
            if t == 'H':
                surf, tr, ids, code, ctx = w
                surf = surf.replace('/ /', ' /')
                parts = [x for x in code[1:].split('/') if x]
                gl = ot_gloss(ids, parts, ctx)
                idtxt = ','.join(('*' if x < 0 else '') + b36(x if x >= 0 else -1 - x) for x in ids)
                main = next(-1 - x for x in ids if x < 0)
                gi = gram_index('H', code)
            else:
                surf, _, i, code, es = w
                surf = unicodedata.normalize('NFC', surf.replace('¶', '').strip())
                tr = gr_tr(surf)
                gl = re.sub(r'\s+', ' ', PUN_ES.sub('', es)).strip() or base_gloss(lex[i][2])
                idtxt = b36(i - NH); main = i
                gi = gram_index('G', code)
            for f in (surf, tr, gl): assert '|' not in f and '\t' not in f, f
            out.append('|'.join((surf, tr, gl, b36(gi), idtxt)))
            b = base_of[main]
            if b: c = counts[b]; c[0] += 1; c[1].add(vi)
        lines.append('\t'.join(out))
    with open(f'{OUT}/b{bi + 1:02d}.txt', 'w', encoding='utf-8') as f: f.write('\n'.join(lines) + '\n')

# ---------- léxicos, gramática y concordancia de cada testamento ----------
for t, lo, hi in (('H', 0, NH), ('G', NH, len(idlist))):
    bl = [b for b in bases if b[0] == t]
    bidx = {b: k for k, b in enumerate(bl)}
    labels = [None] * len(grams[t])
    for code, k in grams[t].items(): labels[k] = ot_label(code) if t == 'H' else nt_label(code)
    poss = sorted({lex[i][3] for i in range(lo, hi)})
    pidx = {p: k for k, p in enumerate(poss)}
    ent = [[lex[i][0], lex[i][1], lex[i][2], pidx[lex[i][3]], bidx[base_of[i]] if base_of[i] else -1] for i in range(lo, hi)]
    data = {'off': lo, 'pos': poss, 'gram': labels, 'base': [[b, counts[b][0], len(counts[b][1])] for b in bl], 'e': ent}
    with open(f'{OUT}/lex{t}.json', 'w', encoding='utf-8') as f: json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    with open(f'{OUT}/conc{t}.txt', 'w', encoding='utf-8') as f:
        for b in bl:
            vs = sorted(counts[b][1]); prev = 0; d = []
            for v in vs: d.append(b36(v - prev)); prev = v
            f.write(','.join(d) + '\n')
print('sin traducir:', sum(missing.values()), missing.most_common(15))
print('gramática:', {t: len(g) for t, g in grams.items()}, '| números Strong:', len(bases))
for t in 'HG':
    bad = [c for c, k in grams[t].items() if '' in (ot_label(c) if t == 'H' else nt_label(c))[2:].split(' + ')]
    print('etiquetas vacías', t, len(bad), bad[:10])
