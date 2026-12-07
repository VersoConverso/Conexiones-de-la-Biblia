"""Alinea la Reina-Valera 1909 (dominio publico) con el indice global de versiculos de refs.bin.

Uso: python3 -I build_text.py <SpaRV.csv> <spa-rv1909.usfx.xml> <refs.bin> <salida.txt>

- Fuente principal: scrollmapper/bible_databases (SpaRV.csv).
- Verificacion cruzada: seven1m/open-bibles (spa-rv1909.usfx.xml, procedente de eBible.org).
- Salida: una linea por versiculo, en el orden global 0..31101 (el mismo de refs.bin).
"""
import csv, re, struct, sys, unicodedata
import xml.etree.ElementTree as ET

csv_path, usfx_path, refs_path, out_path = sys.argv[1:5]


def norm(t):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', t)).strip()


# ---------- estructura de la pagina ----------
raw = open(refs_path, 'rb').read()
assert raw[:4] == b'XREF'
nch = struct.unpack_from('<H', raw, 6)[0]
cv = list(raw[12:12 + nch])
assert nch == 1189 and sum(cv) == 31102, (nch, sum(cv))
chap_start = [0]
for n in cv:
    chap_start.append(chap_start[-1] + n)

# ---------- CSV (fuente principal) ----------
with open(csv_path, encoding='utf-8', newline='') as f:
    rows = list(csv.DictReader(f))
assert len(rows) == 31102, len(rows)

keys, texts = [], []
book_names = []
ptr = 0
i = 0
while i < len(rows):
    b, c = rows[i]['Book'], rows[i]['Chapter']
    j = i
    while j < len(rows) and rows[j]['Book'] == b and rows[j]['Chapter'] == c:
        j += 1
    n = j - i
    vs = [int(r['Verse']) for r in rows[i:j]]
    assert vs == list(range(1, n + 1)), ('versiculos no consecutivos', b, c, vs[:6])
    assert ptr < nch and n == cv[ptr], ('conteo distinto', b, c, n, cv[ptr])
    if not book_names or book_names[-1] != b:
        book_names.append(b)
    bi = len(book_names) - 1
    for r in rows[i:j]:
        keys.append((bi, int(c), int(r['Verse'])))
        texts.append(norm(r['Text']))
    ptr += 1
    i = j
assert ptr == nch and len(texts) == 31102 and len(book_names) == 66
print('CSV: 31,102 versiculos, 1,189 capitulos, 66 libros; conteo por capitulo identico al de la pagina')

# ---------- USFX (verificacion cruzada) ----------
data = open(usfx_path, 'rb').read()
assert b'<!ENTITY' not in data and b'<!DOCTYPE' not in data
root = ET.fromstring(data)
SKIP = {'f', 'x', 'fe', 'ef', 'rq', 'ide', 'h', 'toc', 'id', 'cl', 'mt'}
buf = {}
state = {'book': -1, 'chap': 0, 'cur': None}


def add(s):
    if s and state['cur'] is not None:
        buf.setdefault(state['cur'], []).append(s)


def walk(e):
    tag = e.tag
    if tag == 'book':
        state['book'] += 1
        state['chap'] = 0
        state['cur'] = None
    elif tag == 'c':
        state['chap'] = int(e.get('id'))
        state['cur'] = None
    elif tag == 'v':
        m = re.match(r'\d+', e.get('id'))
        state['cur'] = (state['book'], state['chap'], int(m.group()))
    elif tag == 've':
        state['cur'] = None
    if tag in SKIP:
        return
    add(e.text)
    for ch in e:
        walk(ch)
        add(ch.tail)


for b in root.iter('book'):
    walk(b)
usfx = {k: norm(''.join(v)) for k, v in buf.items()}
print('USFX: %d versiculos' % len(usfx))

same = diff = missing = 0
diffs = []
for k, t in zip(keys, texts):
    u = usfx.get(k)
    if u is None:
        missing += 1
        diffs.append((k, t, None))
    elif u == t:
        same += 1
    else:
        diff += 1
        diffs.append((k, t, u))
extra = [k for k in usfx if k not in set(keys)]
print('Comparacion CSV vs USFX: iguales=%d distintos=%d ausentes_en_usfx=%d extra_en_usfx=%d' % (same, diff, missing, len(extra)))
for k, t, u in diffs[:12]:
    print('  ', k, '\n     CSV :', t[:160], '\n     USFX:', (u or '')[:160])

# ---------- anclas (texto publicado por Blue Letter Bible, RVR09) ----------
anchors = {
    ('Matthew', 1, 1): 'LIBRO de la generación de Jesucristo, hijo de David, hijo de Abraham.',
    ('Matthew', 5, 1): 'Y VIENDO las gentes, subió al monte; y sentándose, se llegaron á él sus discípulos.',
    ('Matthew', 5, 2): 'Y abriendo su boca, les enseñaba, diciendo:',
    ('Exodus', 1, 1): 'ESTOS son los nombres de los hijos de Israel, que entraron en Egipto con Jacob; cada uno entró con su familia.',
    ('Exodus', 1, 22): 'Entonces Faraón mandó á todo su pueblo, diciendo: Echad en el río todo hijo que naciere, y á toda hija reservad la vida.',
    ('Psalms', 1, 6): 'Porque Jehová conoce el camino de los justos; mas la senda de los malos perecerá.',
    ('Psalms', 15, 1): 'Salmo de David. JEHOVÁ, ¿quién habitará en tu tabernáculo? ¿quién residirá en el monte de tu santidad?',
    ('Psalms', 15, 5): 'Quien su dinero no dió á usura, ni contra el inocente tomó cohecho. El que hace estas cosas, no resbalará para siempre.',
    ('Ephesians', 1, 1): 'PABLO, apóstol de Jesucristo por la voluntad de Dios, á los santos y fieles en Cristo Jesús que están en Efeso:',
    ('James', 1, 1): 'JACOBO, siervo de Dios y del Señor Jesucristo, á las doce tribus que están esparcidas, salud.',
    ('I Peter', 1, 1): 'PEDRO, apóstol de Jesucristo, á los extranjeros esparcidos en Ponto, en Galacia, en Capadocia, en Asia, y en Bithinia,',
    ('I Peter', 1, 25): 'Mas la palabra del Señor permanece perpetuamente. Y esta es la palabra que por el evangelio os ha sido anunciada.',
}
bad = 0
for (bk, c, v), want in anchors.items():
    got = texts[keys.index((book_names.index(bk), c, v))]
    ok = norm(want) == got
    bad += (not ok)
    if not ok:
        print('ANCLA DISTINTA', bk, c, v, '\n   esperado:', want, '\n   obtenido:', got)
print('Anclas externas: %d/%d coinciden exactamente' % (len(anchors) - bad, len(anchors)))

# ---------- revision de caracteres y mayusculas ----------
alpha = set()
for t in texts:
    alpha.update(t)
odd = sorted(ch for ch in alpha if not (ch.isalpha() or ch in ' .,;:!?¿¡()-—–"\'«»'))
print('Caracteres no alfabeticos / inusuales:', ''.join(odd) or '(ninguno)')
caps_start = sum(1 for t in texts if re.match(r"^(?:[A-ZÁÉÍÓÚÜÑ]{2,}|Y [A-ZÁÉÍÓÚÜÑ]{2,})\b", t))
caps_mid = [(k, t) for k, t in zip(keys, texts) if re.search(r"(?<=\s)[A-ZÁÉÍÓÚÜÑ]{3,}\b", t[1:]) and not re.match(r"^[A-ZÁÉÍÓÚÜÑ]{2,}", t)]
print('Versiculos que empiezan con mayusculas sostenidas:', caps_start, '| con mayusculas sostenidas en medio:', len(caps_mid))
for k, t in caps_mid[:8]:
    print('   ', k, t[:140])

with open(out_path, 'w', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join(texts))
print('Escrito', out_path, '(%d lineas)' % len(texts))
