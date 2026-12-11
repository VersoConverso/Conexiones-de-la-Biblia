"""v113, parte 6: subtítulos de sección en Lectura (Berean Standard Bible, dominio público, traducidos al español).
Uso: python3 patch_v113_6.py index.html ../datos/subt.txt
subt.txt: un subtítulo por sección, separados por «|»: el salto desde el anterior (número de versículo en toda la
Biblia, base 36), «+» si es de segundo nivel o espacio si no, y el texto."""
import sys
F, D = sys.argv[1], sys.argv[2]
s = open(F, encoding='utf-8').read()
data = open(D, encoding='utf-8').read().strip()
assert '"' not in data and '\\' not in data and '\n' not in data
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: sys.exit(f'ERROR: se esperaban {n} y hay {c}: {old[:90]!r}')
    s = s.replace(old, new)

rep(".rd-ch { margin: 1em 0 0.3em; font: 600 0.8em/1.3 var(--font-body); color: var(--ink-2); }",
    ".rd-ch { margin: 1em 0 0.3em; font: 600 0.8em/1.3 var(--font-body); color: var(--ink-2); }\n"
    ".rd-sub { margin: 1.15em 0 0.35em; font: 600 0.84em/1.3 var(--font-body); color: var(--ink); letter-spacing: 0.005em; }   /* subtítulo de sección */\n"
    ".rd-sub.s2 { margin-top: 0.9em; font-weight: 500; color: var(--ink-2); }\n"
    ".rd-col > .rd-sub:first-child, .rd-lab + .rd-sub { margin-top: 0.2em; }")

rep("""const rd = { on: false, gen: 0, id: '', poem: null, titles: null,""",
    """/* subtítulos de sección (Berean Standard Bible, dominio público, traducidos): «salto+texto» o «salto texto», separados por «|» */
const RD_SUBT = "__SUBT__";
let rdSubM = null;
function rdSubs(v, e) {                               /* los subtítulos que empiezan en v…e: [[nivel 2?, texto], …] */
  if (!rdSubM) {
    rdSubM = new Map(); let i = 0;
    for (const x of RD_SUBT.split('|')) {
      const k = x.search(/[ +]/); i += parseInt(x.slice(0, k), 36);
      let a = rdSubM.get(i); if (!a) rdSubM.set(i, (a = []));
      a.push([x[k] === '+', x.slice(k + 1)]);
    }
  }
  let out = null;
  for (let k = v; k <= e; k++) { const a = rdSubM.get(k); if (a) out = (out || []).concat(a); }
  return out;
}
const rd = { on: false, gen: 0, id: '', poem: null, titles: null,""")
s = s.replace('"__SUBT__"', '"' + data + '"', 1)

rep("""    let text = t;
    const tl = start && !o.plain ? rd.titles.get(v) : null, tn = tl ? tl[k === 'bes' ? 1 : 0] : 0;""",
    """    const hs = o.plain ? null : rdSubs(v, e);
    if (hs) { para = null; poem = null; for (const [s2, tx] of hs) col.append(el('h5', 'rd-sub' + (s2 ? ' s2' : ''), tx)); }
    let text = t;
    const tl = start && !o.plain ? rd.titles.get(v) : null, tn = tl ? tl[k === 'bes' ? 1 : 0] : 0;""")

# en la página: de dónde vienen
rep("""    <p><b>Escuchar.</b> La lectura en voz alta""",
    """    <p><b>Subtítulos.</b> En Lectura, los subtítulos de cada sección («La creación», «El buen samaritano») vienen de la <a href="https://bereanbible.com" target="_blank" rel="noopener noreferrer">Berean Standard Bible</a> (BSB), dedicada al dominio público, tomados de los archivos USFM de <a href="https://github.com/usfm-bible/examples.bsb" target="_blank" rel="noopener noreferrer">usfm-bible/examples.bsb</a>, y traducidos al español para esta página. Van antes del versículo donde empieza cada sección; donde la RV1909 o la BES numeran distinto, pueden quedar un versículo antes o después.</p>
    <p><b>Escuchar.</b> La lectura en voz alta""")
rep("Texto: Reina-Valera 1909 y Biblia en Español Sencillo (dominio público) · <button", "Texto: Reina-Valera 1909 y Biblia en Español Sencillo (dominio público) · Subtítulos: Berean Standard Bible (dominio público), traducidos · <button")
open(F, 'w', encoding='utf-8').write(s)
print('ok parte 6')
