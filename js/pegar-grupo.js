/* ---------- pegar un mensaje (WhatsApp, correo…) para armar un grupo de Memorizar ----------
   pasteParse(texto) → { g, items: [{ v, x, label, tx, nt, cv }], skip: [...] }
     g: el nombre del grupo que trae el mensaje ('' si no trae); tx: el texto del pasaje que venía escrito ('' si no venía);
     nt: la nota (de quién o de qué es); cv: la versión si venía junto a la cita («(NVI)»); skip: renglones que no se usaron.
   Se quitan los formatos de WhatsApp (*negrita*, _cursiva_, ~tachado~, ```mono```), los emojis y las viñetas. Cada cita
   (con capítulo y versículo) es un pasaje; su texto es lo que va entre comillas (o el párrafo largo) junto a ella, antes o
   después; lo demás es nota o título. Los párrafos (renglón en blanco) dicen qué va con qué; sin ellos, el acomodo que más
   se repite. Un mismo pasaje dos veces (para dos edades) queda una vez, con las dos notas («A y B»).
   pasteResolve(items) → promesa: a cada uno le pone k (la versión de la app si el texto es el de ella) o c/cv (texto propio).
   pasteSave(g, items) → como mzAddText: { n, msg }. */
const PASTE_VER = /^(?:rvr\s*-?\s*(?:19)?60|rv\s*-?\s*(?:19)?60|rv\s*-?\s*1909|rvr\s*-?\s*(?:19)?95|rvc|rvr|rva|rv|nvi|ntv|dhh|tla|lbla|nbla|bes|pdt|blp|nbv|bla|jbs|rv2015)$/i;
const PASTE_CITE = /(?:(?<![\p{L}\p{N}])(?:[1-3]|i{1,3})\s*(?:ra|era|a|o|ro|er|º|°)?\.?\s*|(?<![\p{L}\p{N}]))(?:(?:san|s)\.?\s+)?\p{L}[\p{L}]*\.?(?:\s+de\s+los\s+cantares)?\s*\d{1,3}\s*[:.]\s*\d{1,3}(?:\s*(?:[-–—]|al|a|y|,|;)\s*\d{1,3}(?:\s*[:.]\s*\d{1,3})?(?!\d)(?!\s*\.?\s*\p{L}{3,}\.?\s*\d))*(?:\s*[([]?\s*(\p{L}{2,5}\s*-?\s*\d{0,4})\s*[)\]]?)?/giu;
const PASTE_QUOTE = [['«', '»'], ['“', '”'], ['"', '"'], ['„', '“']];
const pasteWords = (s) => (s.match(/[\p{L}\p{N}]+/gu) || []).length;
function pasteClean(t, keepNum) {
  return String(t || '').replace(/\r\n?/g, '\n').replace(/[\u00a0\u2007\u202f]/g, ' ')
    .replace(/[\u200b-\u200f\u2060\ufeff]/g, '')
    .replace(/\p{Extended_Pictographic}|[\u{1F1E6}-\u{1F1FF}\u{1F3FB}-\u{1F3FF}\ufe0e\ufe0f\u20e3]/gu, ' ')   /* emojis */
    .replace(/```|`/g, '').replace(/[*_~]/g, '')                                                               /* formato de WhatsApp */
    .replace(keepNum ? /^[ \t]*(?:>|[•●▪▫◦‣∙·►▶➤➢→⇒-])[ \t]*/gm : /^[ \t]*(?:>|[•●▪▫◦‣∙·►▶➤➢→⇒-]|\d{1,2}[.)](?=\s))[ \t]*/gm, '')   /* citas y viñetas (keepNum: los «1.» se quedan) */
    .replace(/[ \t]+/g, ' ').replace(/ *\n */g, '\n');
}
/* el texto en trozos: Q (entre comillas), C (cita) y P (lo demás), cada uno con su párrafo */
function pasteUnits(t) {
  const units = [], qs = [];
  /* 1. lo que va entre comillas (puede ocupar varios renglones; con 3 palabras o más, si no, son comillas de la nota) */
  let s = t;
  for (const [o, c] of PASTE_QUOTE) {
    let from = 0;
    for (;;) {
      const i = s.indexOf(o, from); if (i < 0) break;
      let j = s.indexOf(c, i + 1);
      if (o === '«') { let d = 1, k = i + 1; for (; k < s.length; k++) { if (s[k] === '«') d++; else if (s[k] === '»' && !--d) break; } j = k < s.length ? k : -1; }
      if (j < 0) { const nb = s.indexOf('\n\n', i); j = nb < 0 ? s.length : nb; }   /* sin cerrar: hasta el fin del párrafo */
      const inner = s.slice(i + 1, j);
      if (pasteWords(inner) < 3 || inner.includes('\n\n')) { from = i + 1; continue; }
      qs.push(inner); const tag = '\u0001' + (qs.length - 1) + '\u0002';
      s = s.slice(0, i) + tag + s.slice(Math.min(s.length, j + 1)); from = i + tag.length;
    }
  }
  /* 2. por párrafos y renglones; en cada renglón, las citas */
  let li = 0;
  s.split(/\n{2,}/).forEach((para, pi) => {
    for (const line of para.split('\n')) {
      li++;
      const parts = line.split(/(\u0001\d+\u0002)/);
      for (const part of parts) {
        const qm = /^\u0001(\d+)\u0002$/.exec(part);
        if (qm) { units.push({ t: 'Q', s: qs[+qm[1]].replace(/\s+/g, ' ').trim(), p: pi, l: li }); continue; }
        let last = 0;
        const plain = (x) => {
          x = x.replace(/^[\s,;:|.\-–—)\]]+|[\s,;:|\-–—([]+$/g, '').replace(/^\((.*)\)$/, '$1').trim();
          if (x && /[\p{L}\p{N}]/u.test(x) && !/^(?:y|e|o|u)$/i.test(x)) units.push({ t: 'P', s: x, p: pi, l: li, w: pasteWords(x) });
        };
        for (const m of pasteFind(part)) {
          plain(part.slice(last, m.i));
          units.push({ t: 'C', b: m.b, q: m.q, cv: m.cv, p: pi, l: li });
          last = m.e;
        }
        plain(part.slice(last));
      }
    }
  });
  return units;
}
/* las citas de un renglón: [{ b: pasajes, q: como se escribió, cv: versión, i: dónde empieza, e: dónde acaba }] */
function pasteFind(part) {
  const out = [];
  for (const m of part.matchAll(PASTE_CITE)) {
    let q = m[0], ver = '';
    if (m[1]) {                                              /* ¿lo de al final es una versión («(NVI)») o otra palabra? */
      if (PASTE_VER.test(m[1].replace(/\s+/g, ''))) ver = m[1].replace(/\s+/g, '').toUpperCase();
      else q = q.slice(0, q.length - m[0].length + m[0].lastIndexOf(m[1])).replace(/[\s([]+$/, '');
    }
    const r = pasteCite(ver ? q.replace(/[\s([]*\p{L}{2,5}\s*-?\s*\d{0,4}\s*[)\]]?$/u, '') : q);
    if (!r) continue;                                        /* no es un libro de la Biblia («Semana 13, 19» no es cita) */
    const lead = q.length - q.trimStart().length;
    out.push({ b: r, q: q.trim(), cv: ver, i: m.index + lead, e: m.index + q.trimEnd().length });
  }
  return out;
}
/* una cita escrita → los pasajes ([{ v0, v1, label }]); los versículos seguidos («16 y 17») son uno solo */
function pasteCite(q) {
  const r = parsePassages(q.replace(/\s+(?:al|a)\s+(?=\d)/gi, '-').replace(/(\d)\s*\.\s*(?=\d)/g, '$1:'));
  if (r.errors.length || !r.blocks.length || r.blocks.some((b) => b.whole)) return null;
  const out = [];
  for (const b of r.blocks) {
    const p = out[out.length - 1];
    if (p && b.v0 <= p.v1 + 1 && b.v1 >= p.v0) { p.v1 = Math.max(p.v1, b.v1); p.label = refText(p.v0, p.v1 - p.v0); }
    else out.push({ v0: b.v0, v1: b.v1, label: b.label });
  }
  return out;
}
const pasteCap = (s) => (/\p{Ll}/u.test(s) || !/\p{Lu}{2}/u.test(s) ? s : s.charAt(0) + s.slice(1).toLowerCase());   /* «PARA MEMORIZAR» → «Para memorizar» */
function pasteParse(text) {
  const U = pasteUnits(pasteClean(text)), cites = [];
  U.forEach((u, i) => { if (u.t === 'C') { u.i = i; cites.push(u); } });
  const out = { g: '', items: [], skip: [] };
  if (!cites.length) { out.skip = U.map((u) => u.s); return out; }
  const free = (j) => j >= 0 && j < U.length && !U[j].used && U[j].t !== 'C';
  /* el texto de cada cita: lo que va entre comillas junto a ella; si el mensaje no trae comillas, un párrafo largo (8 palabras o más) */
  const anyQ = U.some((u) => u.t === 'Q');
  const isTx = (j) => free(j) && (anyQ ? U[j].t === 'Q' : U[j].w >= 8);
  let bef = 0, aft = 0;
  for (const c of cites) { if (isTx(c.i - 1) && U[c.i - 1].p === c.p) bef++; if (isTx(c.i + 1) && U[c.i + 1].p === c.p) aft++; }
  if (!bef && !aft) for (const c of cites) { if (isTx(c.i - 1)) bef++; if (isTx(c.i + 1)) aft++; }
  const txSide = aft > bef ? 1 : -1;
  for (const c of cites) {
    for (const d of [txSide, -txSide]) { const j = c.i + d; if (isTx(j) && (U[j].p === c.p || !cites.some((o) => o !== c && o.p === U[j].p))) { U[j].used = true; c.tx = U[j]; break; } }
  }
  /* la nota: los trozos sueltos entre una cita y la siguiente van con la del mismo párrafo; si no se sabe, con la que diga el acomodo
     que más se repite (antes o después del pasaje) */
  const core = (c) => [c.i, c.tx ? U.indexOf(c.tx) : c.i];
  const lo = (c) => Math.min(...core(c)), hi = (c) => Math.max(...core(c));
  const runs = [];                                             /* [cita anterior, cita siguiente, trozos] */
  for (let k = 0; k <= cites.length; k++) {
    const a = k ? cites[k - 1] : null, b = cites[k] || null, run = [];
    for (let j = a ? hi(a) + 1 : 0; j < (b ? lo(b) : U.length); j++) if (free(j)) run.push(U[j]);
    runs.push([a, b, run]);
  }
  /* con quién va un trozo: con la cita de su mismo renglón; si no, con la de su mismo párrafo (0: no se sabe) */
  const inL = (c, u) => c && (u.l === c.l || (c.tx && c.tx.l === u.l)), inP = (c, u) => c && u.p === c.p;
  const by = (f) => (a, b, u) => (f(a, u) && !f(b, u) ? 'a' : f(b, u) && !f(a, u) ? 'b' : '');
  let near = by(inL), nB = 0, nA = 0;                         /* si alguna nota va en el renglón de su cita, eso manda; si no, los párrafos */
  const count = () => { nA = nB = 0; for (const [a, b, run] of runs) for (const u of run) { const n = near(a, b, u); if (n === 'b') nB++; else if (n === 'a') nA++; } };
  count();
  if (!nA && !nB) { near = new Set(cites.map((c) => c.p)).size === cites.length ? by(inP) : () => ''; count(); }   /* los párrafos, solo si cada cita va en el suyo */
  const side = nA > nB ? 'a' : 'b';
  const notes = new Map(cites.map((c) => [c, []])), head = [];
  for (const [a, b, run] of runs) {
    const toA = [], toB = [], mid = [];
    for (const u of run) { const n = near(a, b, u); if (n === 'a') toA.push(u); else if (n === 'b') toB.push(u); else mid.push(u); }
    if (!a) {                                                  /* antes de la primera cita: el título y, quizá, su nota */
      if (side === 'b' && !toB.length && mid.length) {
        const others = runs.slice(1, -1).some((r) => r[2].length);   /* las demás traen nota: el último renglón es la nota de esta */
        const ps = new Set(mid.map((u) => u.p)), lastP = mid[mid.length - 1].p;
        if (others || (ps.size > 1 && mid.filter((u) => u.p === lastP).length < mid.length)) {
          const cut = ps.size > 1 ? mid.findIndex((u) => u.p === lastP) : mid.length - 1;
          head.push(...mid.slice(0, cut)); toB.push(...mid.slice(cut));
        } else head.push(...mid);
      } else head.push(...mid);
    } else if (!b) { if (side === 'a') toA.push(...mid); else out.skip.push(...mid.map((u) => u.s)); }   /* al final: nota de la última o despedida */
    else if (side === 'a') toA.push(...mid); else toB.push(...mid);
    if (a) notes.get(a).push(...toA);
    if (b) notes.get(b).push(...toB);
  }
  /* varias citas seguidas en un renglón («Jóvenes: Ez 36:26 y Éx 14:14») comparten la nota */
  for (let k = 1; k < cites.length; k++) {
    const a = cites[k - 1], c = cites[k];
    if (a.l !== c.l || a.tx || c.tx || U.slice(a.i + 1, c.i).length) continue;
    const na = notes.get(a), nc = notes.get(c);
    if (na.length && !nc.length) nc.push(...na); else if (nc.length && !na.length) na.push(...nc);
  }
  /* el nombre: el primer renglón del principio (el resto, si lo hay, no se usa) */
  const hs = head.filter((u) => u.t === 'P' || u.t === 'Q');
  if (hs.length) { out.g = pasteCap(hs[0].s).slice(0, MZ_GMAX).trim(); out.skip.push(...hs.slice(1).map((u) => u.s)); }
  /* los pasajes; el mismo dos veces = uno, con las dos notas */
  for (const c of cites) {
    const nt = notes.get(c).map((u) => pasteCap(u.s)).join(' · ');
    const tx = c.tx ? c.tx.s.replace(/^[«“"„]+|[»”"]+$/g, '').trim() : '';
    c.b.forEach((b) => {
      const x = b.v1 - b.v0, old = out.items.find((it) => it.v === b.v0 && it.x === x);
      const t1 = c.b.length === 1 ? tx : '';                   /* «Juan 3:16, 18» con un solo texto: no se sabe cuál es cuál */
      if (old) { if (nt && !old.nts.includes(nt)) old.nts.push(nt); if (!old.tx && t1) old.tx = t1; return; }
      out.items.push({ v: b.v0, x, label: b.label, tx: t1, nts: nt ? [nt] : [], cv: c.cv });
    });
  }
  for (const it of out.items) {
    const n = it.nts; it.nt = (n.length > 1 ? n.slice(0, -1).join(', ') + ' y ' + n[n.length - 1] : n[0] || '').slice(0, MZ_NMAX); delete it.nts;
  }
  return out;
}
/* ¿el texto que venía es el de una versión de la app? (90 % de las palabras, en orden) */
const pasteNorm = (s) => strip(String(s).toLowerCase()).match(/[a-z0-9ñ]+/g) || [];
function pasteSim(a, b) {
  const A = pasteNorm(a), B = pasteNorm(b); if (!A.length || !B.length) return 0;
  let prev = new Array(B.length + 1).fill(0);
  for (let i = 1; i <= A.length; i++) {
    const cur = [0];
    for (let j = 1; j <= B.length; j++) cur[j] = A[i - 1] === B[j - 1] ? prev[j - 1] + 1 : Math.max(prev[j], cur[j - 1]);
    prev = cur;
  }
  return prev[B.length] / Math.max(A.length, B.length);
}
function pasteResolve(items) {
  const main = mainVer(), ks = [main, ...Object.keys(VERS).filter((k) => k !== main)];
  const need = items.filter((it) => it.tx);
  const bs = [...new Set(need.flatMap((it) => booksOf(it.v, it.v + it.x)))];
  const load = need.length ? Promise.all(ks.map((k) => loadBooks(k, bs).catch(() => null))) : Promise.resolve();
  return load.then(() => {
    for (const it of items) {
      delete it.c; delete it.k;
      if (!it.tx) { it.k = main; continue; }
      const k = ks.find((kk) => hasBooks(kk, booksOf(it.v, it.v + it.x)) && pasteSim(it.tx, mzOrigText({ v: it.v, x: it.x, k: kk })) >= 0.9);
      if (k) it.k = k;
      else { it.k = main; it.c = it.tx.slice(0, MZ_MAXC); }
    }
    return items;
  });
}
/* un nombre que no tenga otro grupo: «Grupo del 19 de diciembre», «… (2)» */
function pasteName(g) {
  let base = mzTxt(g, MZ_GMAX);
  if (!base) { let f = ''; try { f = new Date().toLocaleDateString('es-MX', { day: 'numeric', month: 'long' }); } catch (_) { f = ''; } base = f ? 'Grupo del ' + f : 'Grupo nuevo'; }
  const has = new Set(mzGroups().map((G) => G.g));
  if (!has.has(base)) return base;
  for (let n = 2; ; n++) { const s = base.slice(0, MZ_GMAX - 4) + ' (' + n + ')'; if (!has.has(s)) return s; }
}
function pasteSave(g, items) {
  const added = [], had = [], long = [], t0 = Date.now();
  let full = false, n = 0, seq = 0;
  for (const p of items) {
    if (p.x >= MZ_MAXV) { long.push(p.label); continue; }
    const k = p.k || mainVer(), nt = mzTxt(p.nt, MZ_NMAX), c = p.c ? String(p.c).replace(/\r\n?/g, '\n').trim().slice(0, MZ_MAXC) : '', cv = c ? mzTxt(p.cv, 24) : '';
    let it = mzFind(p.v, p.x, k), isNew = false;
    if (!it) { [it] = mzAdd(p.v, p.x, k, g); if (!it) { full = true; continue; } isNew = true; }
    it.g = g; it.gt = t0 + seq++;
    if (nt) it.nt = nt;
    if (c && isNew) { it.c = c; it.cv = cv; }               /* uno que ya estaba conserva su texto (y su avance) */
    (isNew ? added : had).push(mzLabel(it)); n++;
  }
  if (n) mzStore();
  const parts = [];
  if (added.length) parts.push('Se ' + (added.length === 1 ? 'agregó ' : 'agregaron ') + added.join('; ') + ' a «' + g + '».');
  if (had.length) parts.push((had.length === 1 ? 'Ya estaba ' : 'Ya estaban ') + had.join('; ') + (had.length === 1 ? '; ahora está' : '; ahora están') + ' en «' + g + '».');
  if (long.length) parts.push('Para memorizar, elige hasta ' + MZ_MAXV + ' versículos (' + long.join('; ') + (long.length === 1 ? ' tiene más).' : ' tienen más).'));
  if (full) parts.push('Ya tienes ' + MZ_MAXN + ' versículos de memoria; quita alguno para agregar otro.');
  return { n, msg: parts.join(' ') || 'No se encontró ningún pasaje en el texto.' };
}
