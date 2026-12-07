"""Lee la Biblia en Español Sencillo (USFM de eBible.org) y la compara con la numeración de la King James que usa la página."""
import re, json, glob, sys, collections, unicodedata
SRC = sys.argv[1]
W = '..'
kjv = json.load(open(f'{W}/kjv/en_kjv.json', encoding='utf-8-sig'))
files = sorted(glob.glob(SRC + '/*.usfm'))
assert len(files) == 66, len(files)
books = []
for f in files:
    raw = open(f, encoding='utf-8').read()
    chs = collections.OrderedDict()
    c = None
    for m in re.finditer(r'\\c (\d+)|\\v (\d+)', raw):
        if m.group(1): c = int(m.group(1)); chs[c] = []
        else: chs[c].append(int(m.group(2)))
    books.append((f.split('/')[-1][:6], chs))
diff = []
for bi, (name, chs) in enumerate(books):
    kch = kjv[bi]['chapters']
    if len(chs) != len(kch): diff.append((name, 'capítulos', len(chs), len(kch)))
    for ci, (c, vs) in enumerate(chs.items()):
        if ci < len(kch):
            if vs != list(range(1, len(kch[ci]) + 1)): diff.append((name, c, len(vs), len(kch[ci]), vs[:3], vs[-3:]))
print('diferencias:', len(diff))
for d in diff[:60]: print(d)
