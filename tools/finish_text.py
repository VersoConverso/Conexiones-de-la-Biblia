"""Acabado del texto RV1909 alineado: quita subscripciones de epistolas y normaliza las mayusculas iniciales.

Uso: python3 -I finish_text.py <rv1909_aligned.txt> <en_kjv.json> <salida.txt>
"""
import collections, json, re, sys

in_path, kjv_path, out_path = sys.argv[1:4]
lines = open(in_path, encoding='utf-8').read().split('\n')
assert len(lines) == 31102
kj = json.load(open(kjv_path, encoding='utf-8-sig'))
names = [b.get('name') or b.get('abbrev') for b in kj]

# ---- indices por libro/capitulo
first_of_book, last_of_book = [], []
pos = 0
chap_of_idx = []          # (libro, capitulo) por indice
book_of_idx = []
for b, book in enumerate(kj):
    first_of_book.append(pos)
    for c, ch in enumerate(book['chapters'], 1):
        for _ in ch:
            book_of_idx.append(b)
            pos += 1
    last_of_book.append(pos - 1)

# ---- 1) subscripciones al final de los libros
sub_re = re.compile(r'(escrit[ao]|enviad[ao])', re.I)
removed = []
for b in range(len(kj)):
    li = last_of_book[b]
    # el ultimo versiculo con texto del libro
    j = li
    while j > first_of_book[b] and not lines[j]:
        j -= 1
    t = lines[j]
    k = t.rfind('Amén.')
    if k != -1:
        rest = t[k + len('Amén.'):].strip()
        if len(rest) >= 15 and sub_re.search(rest):
            lines[j] = t[:k + len('Amén.')]
            removed.append((names[b], rest[:110]))
    else:
        m = re.search(r'\s((?:La (?:primera|segunda|tercera)? ?[Ee]pístola|Fué escrita|Escrita)[^.]*\.)\s*$', t)
        if m and sub_re.search(m.group(1)):
            lines[j] = t[:m.start()].rstrip()
            removed.append((names[b], m.group(1)[:110]))
print('Subscripciones retiradas: %d' % len(removed))
for nm, r in removed:
    print('   %-14s %s' % (nm, r))

# ---- 2) vocabulario para decidir mayusculas de nombres propios (palabras a mitad de oracion)
WORD = re.compile(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+")
cap_form, low_form = collections.Counter(), collections.Counter()
for t in lines:
    prev_end = True
    for tok in t.split(' '):
        core = WORD.findall(tok)
        if core:
            w = core[0]
            if not prev_end and len(w) > 1:
                if w[0].isupper() and w[1:].islower():
                    cap_form[w.lower()] += 1
                elif w.islower():
                    low_form[w.lower()] += 1
        prev_end = bool(re.search(r'[.:?!;]["»)]*$', tok))


def is_caps(core):
    letters = [ch for ch in core if ch.isalpha()]
    return len(letters) >= 2 and all(ch.isupper() for ch in letters)


def lower_word(w, first):
    l = w.lower()
    if first or cap_form[l] > low_form[l]:
        return l[:1].upper() + l[1:]
    return l


def fix_run(tokens, start, first_cap=True):
    """convierte la racha de palabras en mayusculas que empieza en tokens[start]"""
    k = start
    first = first_cap
    changed = False
    while k < len(tokens):
        tok = tokens[k]
        m = re.match(r'^([^A-Za-zÁÉÍÓÚÜÑáéíóúüñ]*)([A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+)(.*)$', tok)
        if not m:
            break
        pre, core, post = m.groups()
        if is_caps(core):
            tokens[k] = pre + lower_word(core, first) + post
            changed = True
        elif len(core) == 1 and core.isupper() and k == start and first_cap and k + 1 < len(tokens):
            # "Y VIENDO": la Y inicial se queda; seguimos con la siguiente palabra
            pass
        else:
            break
        first = False
        k += 1
    return changed


changed_verses, samples = 0, []
for i, t in enumerate(lines):
    if not t:
        continue
    toks = t.split(' ')
    ch = False
    # (a) racha inicial
    first_core = WORD.findall(toks[0])
    if first_core:
        c0 = first_core[0]
        if is_caps(c0):
            ch = fix_run(toks, 0, True)
        elif len(c0) == 1 and c0.isupper() and len(toks) > 1 and is_caps(''.join(WORD.findall(toks[1])[:1])):
            ch = fix_run(toks, 1, False)
    # (b) tras el titulo de un salmo / oracion (Salmos y Habacuc): "Salmo de David. JEHOVÁ, ..."
    if kj[book_of_idx[i]].get('name', names[book_of_idx[i]]) in ('Psalms', 'Habakkuk', 'Isaiah') or names[book_of_idx[i]] in ('Psalms', 'Habakkuk', 'Isaiah'):
        for k in range(1, len(toks)):
            if re.search(r'[.:]["»)]*$', toks[k - 1]):
                cc = WORD.findall(toks[k])
                first_after = cc[0] if cc else ''
                if first_after and is_caps(first_after):
                    ch = fix_run(toks, k, True) or ch
                elif first_after and len(first_after) == 1 and first_after.isupper() and k + 1 < len(toks):
                    c2 = WORD.findall(toks[k + 1])
                    if c2 and is_caps(c2[0]):
                        ch = fix_run(toks, k + 1, False) or ch
                if ch:
                    break
    if ch:
        new = ' '.join(toks)
        assert new.lower() == t.lower(), (t, new)       # solo cambian mayusculas
        lines[i] = new
        changed_verses += 1
        if len(samples) < 14 and (changed_verses % 90 == 1):
            samples.append((t[:70], new[:70]))
print('Versiculos con mayusculas iniciales normalizadas: %d' % changed_verses)
for a, b in samples:
    print('   ', a, '\n   ->', b)

# ---- revision: rachas en mayusculas que quedan
left = [(i, t) for i, t in enumerate(lines) if t and re.match(r'^[¿¡"«(]*(?:[A-ZÁÉÍÓÚÜÑ]\s+)?[A-ZÁÉÍÓÚÜÑ]{2,}\b', t)]
print('Versiculos que aun empiezan con mayusculas sostenidas: %d' % len(left))
for i, t in left[:8]:
    print('    ', names[book_of_idx[i]], t[:90])

with open(out_path, 'w', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join(lines))
print('Escrito', out_path, '| bytes:', len('\n'.join(lines).encode('utf-8')))
