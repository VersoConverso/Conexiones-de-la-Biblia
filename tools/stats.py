import sys
from collections import defaultdict

# (código OSIS usado por OpenBible, nombre en español, número de capítulos)
OT = [("Gen","Génesis",50),("Exod","Éxodo",40),("Lev","Levítico",27),("Num","Números",36),
      ("Deut","Deuteronomio",34),("Josh","Josué",24),("Judg","Jueces",21),("Ruth","Rut",4),
      ("1Sam","1 Samuel",31),("2Sam","2 Samuel",24),("1Kgs","1 Reyes",22),("2Kgs","2 Reyes",25),
      ("1Chr","1 Crónicas",29),("2Chr","2 Crónicas",36),("Ezra","Esdras",10),("Neh","Nehemías",13),
      ("Esth","Ester",10),("Job","Job",42),("Ps","Salmos",150),("Prov","Proverbios",31),
      ("Eccl","Eclesiastés",12),("Song","Cantares",8),("Isa","Isaías",66),("Jer","Jeremías",52),
      ("Lam","Lamentaciones",5),("Ezek","Ezequiel",48),("Dan","Daniel",12),("Hos","Oseas",14),
      ("Joel","Joel",3),("Amos","Amós",9),("Obad","Abdías",1),("Jonah","Jonás",4),
      ("Mic","Miqueas",7),("Nah","Nahúm",3),("Hab","Habacuc",3),("Zeph","Sofonías",3),
      ("Hag","Hageo",2),("Zech","Zacarías",14),("Mal","Malaquías",4)]
NT = [("Matt","Mateo",28),("Mark","Marcos",16),("Luke","Lucas",24),("John","Juan",21),
      ("Acts","Hechos",28),("Rom","Romanos",16),("1Cor","1 Corintios",16),("2Cor","2 Corintios",13),
      ("Gal","Gálatas",6),("Eph","Efesios",6),("Phil","Filipenses",4),("Col","Colosenses",4),
      ("1Thess","1 Tesalonicenses",5),("2Thess","2 Tesalonicenses",3),("1Tim","1 Timoteo",6),
      ("2Tim","2 Timoteo",4),("Titus","Tito",3),("Phlm","Filemón",1),("Heb","Hebreos",13),
      ("Jas","Santiago",5),("1Pet","1 Pedro",5),("2Pet","2 Pedro",3),("1John","1 Juan",5),
      ("2John","2 Juan",1),("3John","3 Juan",1),("Jude","Judas",1),("Rev","Apocalipsis",22)]

assert sum(c for _, _, c in OT) == 929
assert sum(c for _, _, c in NT) == 260
assert sum(c for _, _, c in OT + NT) == 1189

ES = {code: name for code, name, _ in OT + NT}
NCH = {code: n for code, _, n in OT + NT}
TEST = {code: "AT" for code, _, _ in OT}
TEST.update({code: "NT" for code, _, _ in NT})


def parse(ref):
    first = ref.split("-")[0]
    book, ch, _verse = first.split(".")
    return book, int(ch)


def main(path):
    rows = 0
    nonpos = 0
    same_chapter = 0
    unknown = set()
    bad_chapter = 0
    edges = []  # (nodeA, nodeB, votes)
    with open(path, encoding="utf-8") as f:
        next(f)  # encabezado
        for line in f:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            parts = line.split("\t")
            a, b, v = parts[0], parts[1], int(parts[2])
            na, nb = parse(a), parse(b)
            rows += 1
            if v <= 0:
                nonpos += 1
            ok = True
            for bk, ch in (na, nb):
                if bk not in ES:
                    unknown.add(bk)
                    ok = False
                elif not 1 <= ch <= NCH[bk]:
                    bad_chapter += 1
                    ok = False
            if not ok:
                continue
            if na == nb:
                same_chapter += 1
                continue
            edges.append((na, nb, v))

    print(f"filas verso->verso: {rows}")
    print(f"votos <= 0: {nonpos}")
    print(f"dentro del mismo capitulo (se omiten): {same_chapter}")
    print(f"codigos de libro desconocidos: {sorted(unknown) or 'ninguno'}")
    print(f"capitulos fuera de rango: {bad_chapter}")

    for label, t in (("todos", None), ("votos>=1", 1), ("votos>=5", 5), ("votos>=10", 10)):
        pairs = set()
        for na, nb, v in edges:
            if t is not None and v < t:
                continue
            pairs.add((na, nb) if na <= nb else (nb, na))
        nodes = {n for p in pairs for n in p}
        cross = sum(1 for a, b in pairs if TEST[a[0]] != TEST[b[0]])
        print(f"[{label}] pares unicos de capitulos: {len(pairs)} | "
              f"capitulos conectados: {len(nodes)}/1189 | cruzan AT-NT: {cross} ({100*cross/len(pairs):.0f}%)")

    # capitulos mas conectados (vecinos distintos) con votos>=5
    nb = defaultdict(set)
    for na, nbk, v in edges:
        if v >= 5:
            nb[na].add(nbk)
            nb[nbk].add(na)
    top = sorted(nb.items(), key=lambda kv: -len(kv[1]))[:8]
    print("top capitulos por vecinos distintos (votos>=5):")
    for (bk, ch), vec in top:
        print(f"  {ES[bk]} {ch}: {len(vec)}")


if __name__ == "__main__":
    main(sys.argv[1])
