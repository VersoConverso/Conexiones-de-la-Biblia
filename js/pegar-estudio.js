/* ---------- pegar un bosquejo para armar un estudio (Temas) ----------
   studyParse(texto) → { ti, de, G: [{ q, ps: [{ v, x, label, n }] }], skip }
     ti: el nombre del estudio (el primer renglón, si no es cita ni subtítulo); de: lo que va antes de la primera cita sin
     subtítulo (descripción); G: los títulos (subtítulos o preguntas del bosquejo) con sus citas y la nota de cada una.
   Un subtítulo es: un renglón numerado («1.», «IV.», «a)»), uno que empieza con «Introducción», «Conclusión», «Texto central»…
   (solo, o con su cita: «Texto central — Juan 14:1-3»), uno todo en negritas o en mayúsculas, o uno corto sin punto final
   seguido de una cita. Los números se quitan (la app numera los títulos).
   Nota de una cita: lo que dice su renglón además de la cita, lo que venía antes de ella bajo el mismo subtítulo y los
   renglones que la siguen hasta la próxima cita o subtítulo. Si un renglón trae dos citas («Fil 3:20-21 y 1 Co 15:51-53.»),
   las dos van con ese título y la nota que sigue, con la última.
   studySave(r) → el estudio nuevo (guardado). */
const ST_HEADW = /^(?:introducci[oó]n|conclusi[oó]n(?:\s+y\s+llamado)?|llamado(?:\s+final)?|reflexi[oó]n(?:\s+final)?|aplicaci[oó]n(?:\s+personal)?|desarrollo|resumen|oraci[oó]n(?:\s+final)?|texto\s+(?:central|clave|b[ií]blico|base|de\s+introducci[oó]n|para\s+memorizar))\b/i;
const ST_NUMH = /^(?:(?:\d{1,2}|[ivx]{1,5}|[a-h])\s*[.)]\s*-?|\d{1,2}-(?=\s+[^\s\d]))\s*(?=\S)/i;   /* «1.», «IV)», «1.-», «1- » */
/* de qué clase es el número de un renglón y cuál: «3.-» = ['1', 3]; «IV.» = ['i', 4]; «c)» = ['a', 3] */
function stNum(t) {
  const s = /[a-z]+|\d+/i.exec(t)[0].toLowerCase(), R = { i: 1, v: 5, x: 10 };
  if (/\d/.test(s)) return ['1', +s];
  return R[s[0]] ? ['i', [...s].reduce((n, l, k) => n + (R[l] < R[s[k + 1]] ? -R[l] : R[l]), 0)] : ['a', s.charCodeAt(0) - 96];
}
const stEnds = (s) => /[.!:;,…]$/.test(s.replace(/[»”")\]]+$/, ''));
function studyParse(text) {
  const raw = String(text || '').replace(/\r\n?|[\v\f\u2028\u2029]/g, '\n').split('\n');
  const L = raw.map((r) => {
    const bold = /^\s*\*[^*\n]+\*\s*[:.]?\s*$/.test(r);
    let s = pasteClean(r, true).trim(), c = s ? pasteFind(s, true) : [];
    const n = ST_NUMH.exec(s), k = n && c.length ? c[0].i - n[0].length : -1;
    if (k !== 0 && k !== 1) return { s, bold, c };
    s = s.slice(n[0].length);                                  /* una cita numerada («2. Juan 3:16»): sin su número */
    return { s, bold, c: pasteFind(s), nu: stNum(n[0]) };
  });
  const out = { ti: '', de: '', G: [], skip: [] }, de = [];
  let cur = null, lastP = null, pend = [];
  const words = (s) => pasteWords(s);
  const tidy = (s) => s.replace(/^[\s,;:|.\-–—(]+|[\s,;|\-–—(]+$/g, '').replace(/^\((.*)\)$/, '$1').replace(/\s+([.,;:])/g, '$1').trim();
  const restOf = (l) => {                                    /* el renglón sin sus citas (ni las «y» que las unían) */
    let s = '', at = 0;
    for (const m of l.c) { s += l.s.slice(at, m.i) + '\u0001'; at = m.e; }
    s += l.s.slice(at);
    return tidy(s.replace(/\(\s*\u0001\s*\)|\[\s*\u0001\s*\]/g, '\u0001').replace(/\u0001(?:\s*(?:[,;]|\by\b|\be\b)\s*\u0001)+/g, '\u0001').replace(/\s*\u0001\s*\.?/g, ' ').replace(/\s+/g, ' '));
  };
  const nextCite = (k) => { for (let j = k + 1; j < L.length; j++) if (L[j].s) return L[j].c.length > 0 && L[j].c[0].i < 3 && !(L[j].nu && L[j].nu[1] > 1); return false; };   /* (antes de «2. Juan 3:16», un renglón es nota de la cita 1, no título) */
  const head = (l, k) => {
    const s = l.s;
    if (!out.ti && !out.G.length && !cur && !l.c.length && !ST_NUMH.test(s) && !ST_HEADW.test(s)) return null;   /* el primer renglón: el nombre */
    if (ST_NUMH.test(s)) {                                   /* «1. …»: subtítulo, salvo que el número sea de una cita («1.ª Corintios 13:4», «I. Timoteo 4:12») */
      if (l.c.length && l.c[0].i === 0) return null;
      const t = s.replace(ST_NUMH, '');
      const c0 = l.c.find((m) => m.i >= s.length - t.length - 1);
      return { q: tidy(c0 ? s.slice(s.length - t.length, c0.i) : t), nu: stNum(s) };
    }
    if (ST_HEADW.test(s)) {
      const m = ST_HEADW.exec(s), after = s.slice(m[0].length);
      if (!l.c.length && (!after.trim() || /^\s*[:.]?\s*$/.test(after))) return { q: tidy(s) };
      if (l.c.length && /^[\s:—–\-]*$/.test(s.slice(m[0].length, l.c[0].i))) return { q: tidy(s.slice(0, l.c[0].i)) };
      return null;
    }
    if (l.c.length) return null;
    if (l.bold && words(s) <= 14) return { q: tidy(s) };
    if (words(s) >= 2 && words(s) <= 10 && !/\p{Ll}/u.test(s) && /\p{Lu}/u.test(s)) return { q: pasteCap(tidy(s)) };
    if (words(s) <= 10 && !stEnds(s) && nextCite(k) && (out.ti || cur)) return { q: tidy(s) };
    return null;
  };
  const flush = () => {                                      /* un subtítulo sin citas: su texto va como nota de la cita anterior (o a la descripción) */
    if (!cur || cur.ps.length) { if (pend.length) (lastP ? lastP.n : de).push(...pend); pend = []; return; }
    const lines = [cur.q, ...pend].filter(Boolean);
    out.G.pop(); cur = null;
    if (lastP) lastP.n.push(...lines); else de.push(...lines);
    pend = [];
  };
  L.forEach((l, k) => {
    if (!l.s) return;
    const h = head(l, k);
    if (h) {
      flush(); cur = { q: h.q.slice(0, ST_MAXQ), ps: [], nu: h.nu }; out.G.push(cur); lastP = null;
      if (!l.c.length) return;
    } else if (!l.c.length) {
      if (lastP) lastP.n.push(l.s);
      else if (cur) pend.push(l.s);
      else if (!out.ti && !out.G.length) out.ti = l.s.slice(0, 120);
      else de.push(l.s);
      return;
    }
    if (l.nu) {                                              /* cita numerada: sigue la cuenta de los títulos (y va aparte, sin nombre) o es de una lista bajo su título */
      const next = (a) => !!a && a[0] === l.nu[0] && a[1] + 1 === l.nu[1];
      if (!cur || (next(cur.nu) && !next(cur.li))) { flush(); cur = { q: '', ps: [], nu: l.nu }; out.G.push(cur); lastP = null; } else cur.li = l.nu;
    }
    if (!cur) { cur = { q: '', ps: [] }; out.G.push(cur); }
    const rest = h ? tidy(l.s.slice(l.c[l.c.length - 1].e).replace(/^[\s)\]»”"]+/, '')) : restOf(l);
    let p = null;
    for (const m of l.c) for (const b of m.b) {
      const x = b.v1 - b.v0;
      p = cur.ps.find((o) => o.v === b.v0 && o.x === x);
      if (!p) { p = { v: b.v0, x, label: b.label, n: [] }; cur.ps.push(p); }
    }
    p.n.push(...pend, ...(rest ? [rest] : [])); pend = [];
    lastP = p;
  });
  flush();
  const join = (a) => a.reduce((s, t) => (s ? s + (/:$/.test(s) ? ' ' : '\n') : '') + t, '').slice(0, ST_MAXN);
  out.de = join(de);
  let n = 0;
  out.G = out.G.filter((g) => g.ps.length).map((g) => ({ q: g.q, ps: g.ps.filter(() => n++ < ST_MAXP).map((p) => ({ v: p.v, x: p.x, label: p.label, n: join(p.n) })) })).filter((g) => g.ps.length);
  if (n > ST_MAXP) out.skip.push('Un estudio lleva hasta ' + ST_MAXP + ' citas: se tomaron las primeras.');
  return out;
}
function studySave(r) {
  const it = [];
  for (const g of r.G) g.ps.forEach((p, j) => it.push(j ? [p.v, p.x, p.n || '', '', 1] : [p.v, p.x, p.n || '', g.q || '']));
  const x = stClean({ id: stNewId(), t: Date.now(), ti: mzTxt(r.ti, 120), de: String(r.de || '').slice(0, ST_MAXN), it });
  if (!x || !x.it.length) return null;
  hintDone('st');
  stLoad().unshift(x); stStore();
  return x;
}
