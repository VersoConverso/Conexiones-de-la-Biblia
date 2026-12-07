"""Biblia en Español Sencillo 2026 (AudioBiblia.org, dominio público), de USFM a una línea por versículo
con la numeración de la King James que usa la página (31 102 versículos), igual que data/rv1909.txt.
Se quitan las marcas de palabra (\\w …|strong="…"\\w*, también \\+w dentro de otra marca), los encabezados (\\sp, \\qa) y se conserva «Selah».
Los títulos de los salmos (\\d) van al principio del versículo 1, como en la RV1909."""
import json, re, sys, glob, os, unicodedata, collections
W = '..'
SRC = sys.argv[1] if len(sys.argv) > 1 else f'{W}/bes_src'
kjv = json.load(open(f'{W}/kjv/en_kjv.json', encoding='utf-8-sig'))
CODES = ['GEN','EXO','LEV','NUM','DEU','JOS','JDG','RUT','1SA','2SA','1KI','2KI','1CH','2CH','EZR','NEH','EST','JOB','PSA','PRO','ECC','SNG','ISA','JER','LAM','EZK','DAN','HOS','JOL','AMO','OBA','JON','MIC','NAM','HAB','ZEP','HAG','ZEC','MAL',
         'MAT','MRK','LUK','JHN','ACT','ROM','1CO','2CO','GAL','EPH','PHP','COL','1TH','2TH','1TI','2TI','TIT','PHM','HEB','JAS','1PE','2PE','1JN','2JN','3JN','JUD','REV']
def clean(t):
    t = re.sub(r'\\\+?w\s+(.*?)\|[^\\]*?\\\+?w\*', r'\1', t)    # \w palabra|strong="H1234"\w* (o \+w … \+w* dentro de otra marca)
    t = re.sub(r'\\\+?w\*?', '', t)
    t = re.sub(r'\\qs\*?', '', t)                                  # \qs Selah\qs*
    t = re.sub(r'\\\+?[a-z]+\d*\*?', '', t)                       # cualquier otra marca que quede
    return re.sub(r'\s+', ' ', t).strip()
verses = {}
issues = collections.Counter()
for f in sorted(glob.glob(f'{SRC}/*.usfm')):
    txt = unicodedata.normalize('NFC', open(f, encoding='utf-8-sig').read())
    m = re.search(r'^\\id\s+(\S+)', txt, re.M)
    b = CODES.index(m.group(1))
    c = v = None; title = ''
    for line in txt.split('\n'):
        line = line.rstrip()
        mk = re.match(r'^\\(\S+)\s?(.*)$', line)
        if not mk:
            if line.strip() and v is not None: verses[(b, c, v)] += ' ' + line
            continue
        tag, rest = mk.group(1), mk.group(2)
        if tag == 'c': c = int(rest.split()[0]); v = None; title = ''; continue
        if tag in ('id', 'h', 'toc1', 'toc2', 'toc3', 'mt1', 'mt', 'sp', 'qa', 'ide', 'rem'): continue
        if tag == 'd': title = (title + ' ' + rest).strip(); continue
        if tag in ('p', 'q1', 'q2', 'q', 'm', 'pi', 'nb', 'b', 'li', 'li1', 'pmo', 'q3'):
            if rest.strip():
                mv = re.match(r'^\\v\s+(\d+)\s*(.*)$', rest)
                if mv: line = rest; tag, rest = 'v', mv.group(1) + ' ' + mv.group(2)
                elif v is not None: verses[(b, c, v)] += ' ' + rest; continue
                else: continue
            else: continue
        if tag == 'v':
            mv = re.match(r'^(\d+)\s*(.*)$', rest)
            v = int(mv.group(1)); body = mv.group(2)
            if v == 1 and title: body = title + ' ' + body; title = ''
            if (b, c, v) in verses: issues['repetido'] += 1
            verses[(b, c, v)] = body
            continue
        issues['marca ' + tag] += 1
out = []
missing = []
for b, bk in enumerate(kjv):
    for ci, ch in enumerate(bk['chapters']):
        for vi in range(len(ch)):
            t = clean(verses.pop((b, ci + 1, vi + 1), ''))
            if not t: missing.append(f'{CODES[b]} {ci + 1}:{vi + 1}')
            out.append(t)
print('versículos:', len(out), '| vacíos:', len(missing), missing[:20], '| sobrantes (no están en la KJV):', len(verses), list(verses)[:10])
print('avisos:', dict(issues))
assert len(out) == 31102
os.makedirs(f'{W}/build/data', exist_ok=True)
open(f'{W}/build/data/bes.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('caracteres:', sum(len(x) for x in out))
