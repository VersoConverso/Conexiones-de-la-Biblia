"""Conexiones dentro de un mismo capítulo en «Pasajes» y «Capítulo» (archivo aparte; mapa, ranking y panel sin cambios)."""
import re
P = '../build/index.html'
s = open(P, encoding='utf-8').read()


def rep(old, new):
    global s
    n = s.count(old)
    assert n == 1, (n, old[:100])
    s = s.replace(old, new)


rep("let TOTAL = 0, NT_CH = 0, nrefs = 0;",
    "let TOTAL = 0, NT_CH = 0, nrefs = 0;\n"
    "let sN = 0, sf = null, st = null, sv = null, sr = null, capState = 'idle';   /* referencias dentro de un mismo capítulo: solo «Pasajes» y «Capítulo» */")

rep("""  pa = new Uint16Array(nrefs); pb = new Uint16Array(nrefs); pc = new Uint16Array(nrefs); pm = new Uint16Array(nrefs); pt = new Uint8Array(nrefs);
}
""", """  pa = new Uint16Array(nrefs); pb = new Uint16Array(nrefs); pc = new Uint16Array(nrefs); pm = new Uint16Array(nrefs); pt = new Uint8Array(nrefs);
}
/* Referencias dentro de un mismo capítulo: archivo aparte y pequeño (el mapa no las usa).
   Si no llega, «Pasajes» y «Capítulo» siguen funcionando con las demás y lo avisan. */
function parseSameChapter(text) {
  try {
    if (text == null) throw new Error('sin datos');
    const bin = atob(text.trim()), bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    const dv = new DataView(bytes.buffer);
    if (bytes.length < 12 || dv.getUint32(0, true) !== 0x43535258) throw new Error('formato');   /* "XRSC" */
    const n = dv.getUint32(8, true);
    if (bytes.length !== 12 + 7 * n) throw new Error('tamaño');
    let off = 12;
    const f = new Uint16Array(bytes.buffer, off, n); off += 2 * n;
    const t = new Uint16Array(bytes.buffer, off, n); off += 2 * n;
    const v = new Uint16Array(bytes.buffer, off, n); off += 2 * n;
    const r = new Uint8Array(bytes.buffer, off, n);
    for (let i = 0; i < n; i++) if (f[i] >= TOTAL || t[i] >= TOTAL || verseChap[f[i]] !== verseChap[t[i]]) throw new Error('datos');
    sf = f; st = t; sv = v; sr = r; sN = n; capState = 'ready';
  } catch (_) { sN = 0; capState = 'error'; }
}
""")

rep("""  try { await loadData(); } catch (err) {""",
    """  const capText = fetch('data/refs-cap.b64.txt').then((r) => (r.ok ? r.text() : null)).catch(() => null);   /* en paralelo */
  try { await loadData(); } catch (err) {""")
rep("""  readTokens();
  aggregate(minVotes());
  wireCites();""", """  parseSameChapter(await capText);
  readTokens();
  aggregate(minVotes());
  wireCites();""")

# --- «Capítulo»: cada conexión interna sale bajo sus dos versículos
rep("""    out.push({ mv: mine ? rf[i] : rt[i], mx: mine ? 0 : rr[i], ov, ox: mine ? rr[i] : 0, oc: verseChap[ov], votes: rv[i], type: ty });
  }
  return out;
}""", """    out.push({ mv: mine ? rf[i] : rt[i], mx: mine ? 0 : rr[i], ov, ox: mine ? rr[i] : 0, oc: verseChap[ov], votes: rv[i], type: ty });
  }
  /* dentro del mismo capítulo: la conexión aparece bajo sus dos versículos */
  for (let i = 0; i < sN; i++) {
    if (sv[i] < minV || verseChap[sf[i]] !== c) continue;
    const ty = typeOf(c, c);
    if (!state.types[ty]) continue;
    out.push({ mv: sf[i], mx: 0, ov: st[i], ox: sr[i], oc: c, votes: sv[i], type: ty, same: true });
    out.push({ mv: st[i], mx: sr[i], ov: sf[i], ox: 0, oc: c, votes: sv[i], type: ty, same: true });
  }
  return out;
}""")

# --- «Pasajes»: misma regla que las demás (cada lado consultado la muestra)
rep("""    if (toHit) out.push({ g: nxt[b0], mv: b0, mx: rr[i], ov: a, ox: 0, oc: cf[i], votes: rv[i], type: ty });
  }
  return out;
}""", """    if (toHit) out.push({ g: nxt[b0], mv: b0, mx: rr[i], ov: a, ox: 0, oc: cf[i], votes: rv[i], type: ty });
  }
  for (let i = 0; i < sN; i++) {                        /* dentro de un mismo capítulo */
    if (sv[i] < minV) continue;
    const a = sf[i], b0 = st[i], e = Math.min(TOTAL - 1, b0 + sr[i]);
    const fromHit = mask[a] === 1, toHit = pre[e + 1] - pre[b0] > 0;
    if (!fromHit && !toHit) continue;
    const ch = verseChap[a], ty = typeOf(ch, ch);
    if (!state.types[ty]) continue;
    if (fromHit) out.push({ g: a, mv: a, mx: 0, ov: b0, ox: sr[i], oc: ch, votes: sv[i], type: ty, same: true });
    if (toHit) out.push({ g: nxt[b0], mv: b0, mx: sr[i], ov: a, ox: 0, oc: ch, votes: sv[i], type: ty, same: true });
  }
  return out;
}""")

# --- resumen: cuántas son dentro del mismo capítulo
rep("""  const inBook = ls.book >= 0 ? ' en ' + BOOKS[ls.book][0] : '';""",
    """  const inBook = ls.book >= 0 ? ' en ' + BOOKS[ls.book][0] : '';
  const nSame = items.reduce((k, it) => k + (it.same ? 1 : 0), 0), sameTxt = nSame ? ' (' + fmt(nSame) + ' dentro del mismo capítulo)' : '';""")
rep("""    $('lsSub').textContent = plural(items.length, 'referencia', 'referencias') + ' con ' + vtxt + ' o más' + inBook + ' · '
      + plural(nv, 'versículo', 'versículos') + (none ? ' (' + fmt(none) + ' sin conexiones)' : '');""",
    """    $('lsSub').textContent = plural(items.length, 'referencia', 'referencias') + ' con ' + vtxt + ' o más' + inBook + sameTxt + ' · '
      + plural(nv, 'versículo', 'versículos') + (none ? ' (' + fmt(none) + ' sin conexiones)' : '');""")
rep("""    $('lsSub').textContent = plural(items.length, 'referencia', 'referencias') + ' con ' + vtxt + ' o más' + inBook
      + ' · ' + fmt(keys.length) + ' de ' + plural(chapVerses[c], 'versículo', 'versículos') + ' con conexiones';""",
    """    $('lsSub').textContent = plural(items.length, 'referencia', 'referencias') + ' con ' + vtxt + ' o más' + inBook + sameTxt
      + ' · ' + fmt(keys.length) + ' de ' + plural(chapVerses[c], 'versículo', 'versículos') + ' con conexiones';""")
rep("""    $('lsMsg').textContent = vstate === 'error' ? 'No se pudo cargar el texto de los versículos; los enlaces siguen funcionando.' : '';""",
    """    $('lsMsg').textContent = [vstate === 'error' ? 'No se pudo cargar el texto de los versículos; los enlaces siguen funcionando.' : '',
      capState === 'error' ? 'No se pudieron cargar las conexiones dentro de un mismo capítulo; se muestran las demás.' : ''].filter(Boolean).join(' ');""")

# --- «Acerca de»
i = s.index('El archivo trae 343,609 filas;')
j = s.index('numeración.', i) + len('numeración.')
s = s[:i] + ('El archivo trae 343,609 filas. El mapa, el ranking y el panel usan 288,507 conexiones únicas entre versículos de '
             'capítulos distintos: se apartaron 15,078 dentro de un mismo capítulo, se unieron 40,023 repetidas en sentido inverso '
             'y se quitó 1 con un versículo que no existe en la numeración. «Pasajes» y «Capítulo» suman además 12,054 conexiones '
             'dentro de un mismo capítulo (sin las repetidas en sentido inverso ni 66 que apuntan a un rango que incluye al propio versículo).') + s[j:]

open(P, 'w', encoding='utf-8').write(s)
open('./page.js', 'w', encoding='utf-8').write(re.search(r'<script>\n(.*)</script>', s, re.S).group(1))
print('conexiones del mismo capítulo integradas')
