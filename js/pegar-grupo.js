/* ---------- pegar un mensaje (WhatsApp, correo…) para armar un grupo de Memorizar ----------
   pasteParse(texto) → { g, items: [{ v, x, label, tx, nt, cv }], skip: [...] }
     g: el nombre del grupo que trae el mensaje ('' si no trae); tx: el texto del pasaje que venía escrito ('' si no venía);
     nt: la nota (de quién o de qué es); cv: la versión si venía junto a la cita («(NVI)»); skip: renglones que no se usaron.
   Se quitan los formatos de WhatsApp (*negrita*, _cursiva_, ~tachado~, ```mono```), los emojis, las viñetas, los números de
   una lista y los enlaces. Cada cita (con capítulo y versículo) es un pasaje; su texto es lo que va entre comillas (o el párrafo
   largo) junto a ella, antes o después; lo demás es nota o título. Los párrafos (renglón en blanco) dicen qué va con qué; sin ellos, el acomodo que más
   se repite. Un mismo pasaje dos veces (para dos edades) queda una vez, con las dos notas («A y B»).
   pasteResolve(items) → promesa: a cada uno le pone k (la versión de la app si el texto es el de ella) o c/cv (texto propio).
   pasteSave(g, items) → como mzAddText: { n, msg }. */
const PASTE_VER = /^(?:rvr\s*-?\s*(?:19)?60|rv\s*-?\s*(?:19)?60|rv\s*-?\s*1909|rvr\s*-?\s*(?:19)?95|rvc|rvr|rva|rv|nvi|ntv|dhh|tla|lbla|nbla|bes|pdt|blp|nbv|bla|jbs|rv[ar]?-?2015|nrv(?:-?(?:1990|2000))?|dhhs?-?94(?:i|pc)?|tlai|blph|nblh)$/i;
const PASTE_VERS = [/^\s*[([]?\s*(\p{L}{2,5}\s*-?\s*\d{2,4}\p{L}{0,2})(?![\p{L}\d])\s*[)\]]?/u, /^\s*[([]?\s*(\p{L}{2,5})(?![\p{L}\d])\s*[)\]]?/u];   /* «RVR 1960», «(NVI)» */
/* Las formas en que la gente escribe una cita: [número del libro] libro capítulo:versículo, y más versículos del mismo libro.
     número: «1», «1.», «1ª», «1.ª», «1a.», «1ra de», «I», «Primera de», «Primera carta a los», «Primer libro de»…
     libro: su nombre o abreviatura (resolveBook), quizá con «San», «S.», «Sn.», «Libro de», «Carta a los», «Evangelio según»;
     versículo: «3:16», «3.16», «3 v. 16», «capítulo 3, versículo 16», «3 del 16 al 18»; «16a» y «16ss» son el 16;
     lo que sigue: «, 18», «y 29», «al 10», «-17», «-4:2», «; 6:9-13».
   Los libros de un solo capítulo, también sin él: «Judas 24-25», «3 Juan 2». No son citas las horas («Jue 6:30 pm») ni las fechas
   («Juan 3:16, 25 de diciembre»). Se busca en el renglón en minúsculas y sin acentos (pasteLow). */
const PASTE_DE = String.raw`(?:del?\s+(?:apostol\s+)?(?:san\s+)?pablo\s+)?(?:(?:del?|a|segun)\s+(?:l[oa]s\s+)?(?:(?:apostol|profeta)\s+)?)?`;
const PASTE_NUM = String.raw`(?:[123]|i{1,3}(?=[\s.ªº°])|(?:primer|tercer)[ao]?\b|segund[ao]\b)\.?\s?(?:[ªº°]|(?:ra|era|da|ro|ero|er|do|a|o)\b)?\.?\s*(?:(?:carta|epistola|libro)\s+)?${PASTE_DE}`;
const PASTE_PRE = String.raw`(?:carta|epistola|libro|evangelio)\s+${PASTE_DE}`;
const PASTE_LIB = String.raw`(?:(?:san|sn|s)(?:\.\s*|\s+)(?=(?:juan|jn|mat|mt|mar|mr|mc|luc|lc|ped|jud))|cantar\s+de\s+(?:los\s+)?(?=cantares))?[a-z]+(?:\s+de\s+los\s+apostoles)?`;
const PASTE_HORA = String.raw`\s*(?:a(?:\.\s?)?m\b(?!\.?\s*\d)|p(?:\.\s?)?m\b|h(?:rs?|oras?)\b|h\b(?!\.\s*[a-z]))`;
const PASTE_DIA = String.raw`\/\d|\s*(?:del?\s+)?(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|sep?tiembre|octubre|noviembre|diciembre|ene|feb|abr|may|jun|jul|ago|sept?|oct|nov|dic)\b|\s*(?:vez|veces|dias?|semanas?|mes(?:es)?|anos?|min(?:uto)?s?|personas?|preguntas?|puntos?|capitulos?)\b`;
const PASTE_VS = String.raw`v(?:ersiculos?|ersos?|ers|rs|v|s)?\.?\s*`;
const PASTE_SEP = String.raw`\s*(?:[:.]|,?\s*(?:${PASTE_VS}(?:del\s+)?|del\s+(?=\d{1,3}\s+al\s+\d{1,3}(?!\d|${PASTE_DIA}))))\s*`;
const PASTE_SUF = String.raw`[abcs](?![a-z0-9])|\s?(?:y\s+)?(?:ss|sigs?|siguientes?)(?![a-z0-9])\.?`;
const PASTE_CITE = new RegExp(String.raw`(?<![a-z0-9])(${PASTE_NUM}|${PASTE_PRE})?(${PASTE_LIB})\.?\s*(?:,?\s*cap(?:itulo)?\.?\s*)?(\d{1,3})(?!\d)(?:(${PASTE_SEP})(\d{1,3})(?!\d)(${PASTE_SUF})?)?`, 'g');
const PASTE_HERE = new RegExp(PASTE_CITE.source, 'y');
const PASTE_NEXT = new RegExp(String.raw`(${PASTE_NUM})(${PASTE_LIB})\.?\s*(\d{1,3})?`, 'y');
const PASTE_MORE = new RegExp(String.raw`(\s*(?:[-‐‑‒–—―−,;]|(?:al?|y|hasta(?:\s+el)?)(?![a-z]))\s*(?:${PASTE_VS})?)(\d{1,3})(?!\d)(?:(?:\s*:\s*|\.)(\d{1,3})(?!\d)|(?!\s*:\s*\d))(?:${PASTE_SUF})?`, 'y');
const PASTE_AMPM = new RegExp(PASTE_HORA, 'y'), PASTE_WHEN = new RegExp(PASTE_HORA + '|' + PASTE_DIA, 'y');
const PASTE_LIST = /\b(?:dia|semana|leccion|sesion|tema|clase|parte|punto|paso|nivel|etapa|reto|pregunta|grupo)\s+$/;   /* «Día 1 Juan 3:16»: el 1 es del día */
const PASTE_NOT = /^(?:de|la|es|este)$/;                       /* «de 5:15 a 6:00», «a la 1:15»: no son Deuteronomio ni Lamentaciones */
const PASTE_ABBR = { __proto__: null, ruth: 'rut', sm: 'sam', slm: 'sal', prv: 'prov', qo: 'ecl', ct: 'cant', ag: 'hag', ageo: 'hageo', ml: 'mal', tm: 'tim', tt: 'tit', snt: 'stg', jds: 'jud' };   /* las que el buscador no conoce */
const PASTE_QUOTE = [['«', '»'], ['“', '”'], ['"', '"'], ['„', '“']];
const pasteWords = (s) => (s.match(/[\p{L}\p{N}]+/gu) || []).length;
function pasteClean(t, keepNum) {
  return String(t || '').normalize('NFC').replace(/\r\n?|[\v\f\u2028\u2029]/g, '\n')
    .replace(/[\u00ad\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff]/g, '').replace(/[^\S\n]+/g, ' ')           /* signos que no se ven (los traen los textos copiados de otras apps) y espacios */
    .replace(keepNum ? /(?!)/ : /\bhttps?:\/\/\S+|\bwww\.\S+/gi, ' ')                                          /* enlaces (en un bosquejo se quedan en la nota) */
    .replace(/\ufe0f(?=\u20e3)/g, '').replace(/\p{Extended_Pictographic}|[\u{1F1E6}-\u{1F1FF}\u{1F3FB}-\u{1F3FF}\ufe0e\ufe0f]/gu, ' ')   /* emojis */
    .replace(/```|`/g, '').replace(/[*_~]/g, '')                                                               /* formato de WhatsApp */
    .replace(/^[ \t]*((?:\d\u20e3)+)[ \t]*/gm, (_, n) => n.replace(/\D/g, '') + '. ').replace(/\u20e3/g, '')   /* 1️⃣ → «1. » */
    .replace(/^[ \t]*(?:(?:>|[•●▪▫◦‣∙·►▶➤➢→⇒-])[ \t]*)+/gm, '')                                               /* citas y viñetas */
    .replace(keepNum ? /(?!)/                                                                                  /* números de lista: «1.», «1)», «1.-», «1- » (keepNum: se quedan); en «1. Corintios 13:4» es del libro */
      : /^\d{1,2}(?:\.-|-(?=\s+[^\s\d])|[.)](?=\s)(?!\s+(?:s|r|p|sm|re|pe|c[or]|t[eims]|(?:sam|rey|cor|cr[oó]|tes|tim|ped)\p{L}*)\.?\s*\d))[ \t]*/gimu, '')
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
        const plain = (x, bef) => {                            /* bef: va antes de una cita; ahí no cuentan los números de lista ni las palabras sueltas («2.», «en») */
          x = x.replace(/^[\s,;:|.\-–—)\]]+|[\s,;:|\-–—([]+$/g, '').replace(/^\((.*)\)$/, '$1').trim();
          if (x && /[\p{L}\p{N}]/u.test(x) && !(bef ? /^(?:y|o|u|al|en|del?|el|l[ao]s?|(?:[a-h]|\d{1,2})[.)]?)$/i : /^(?:y|e|o|u)$/i).test(x)) units.push({ t: 'P', s: x, p: pi, l: li, w: pasteWords(x) });
        };
        for (const m of pasteFind(part)) {
          plain(part.slice(last, m.i), true);
          units.push({ t: 'C', b: m.b, q: m.q, cv: m.cv, p: pi, l: li });
          last = m.e;
        }
        plain(part.slice(last));
      }
    }
  });
  return units;
}
/* en minúsculas y sin acentos, letra por letra: los lugares son los mismos que en el original */
const pasteLow = (s) => s.replace(/[^\x00-\x7f]/g, (c) => c.normalize('NFD').toLowerCase()[0]).toLowerCase();
const pasteAt = (re, s, k) => { re.lastIndex = k; return re.exec(s); };
const pasteWord = (s) => s.replace(/^(?:san|sn|s)(?:\.\s*|\s+)|^cantar\s+de\s+(?:los\s+)?|\s+de\s+los\s+apostoles$/g, '');
const pasteNo = (s) => (/^[123]/.test(s) ? +s[0] : /^i/.test(s) ? /^i+/.exec(s)[0].length : { p: 1, s: 2, t: 3 }[s[0]] || '');
const pasteLib = (n, w) => resolveBook(n + (PASTE_ABBR[w] || w));
const pasteHas = (b, c, v) => b >= 0 && c >= 1 && c <= BOOKS[b][4] && v >= 1 && v <= chapVerses[bookFirst[b] + c - 1];
/* de qué libro es una cita, y cuántas letras de su principio no son de ella: el número puede ser de una lista («2. Romanos 8:28»).
   list: ese número, de seguro, es de una lista; «Primero Juan 3:16» (sin «de») tampoco es 1 Juan */
function pasteBook(num, lib, c, v, list) {
  const w = pasteWord(lib), one = PASTE_NOT.test(w) ? -1 : pasteLib('', w), two = num ? pasteLib(pasteNo(num), w) : -1;
  if ((list || /^(?:primero|segundo|tercero)\s+$/.test(num)) && pasteHas(one, c, v)) return [one, num.length];
  if (pasteHas(two, c, v)) return [two, 0];
  if (two >= 0 && !/^(?:\d|i+)\.\s*$/.test(num)) return [-1, 0];                                               /* «1 Juan 4:30» no existe, y no es Juan 4:30 */
  return pasteHas(one, c, v) ? [one, num.length] : [-1, 0];
}
/* ¿ahí empieza la cita de un libro con número? («… y 1 Jn 4:19», «…, 2 Corintios 5») */
function pasteNext(low, k) {
  const m = pasteAt(PASTE_NEXT, low, k), w = m && pasteWord(m[2]), b = m ? pasteLib(pasteNo(m[1]), w) : -1;
  return b >= 0 && (m[3] ? +m[3] <= BOOKS[b][4] : w.length > 2);
}
/* ¿el número que acaba ahí es el de una lista? («Juan 3:16, 2. Romanos 8:28») */
function pasteItem(low, k) {
  const s = /^[.)]\s+/.exec(low.slice(k, k + 9)), m = s && pasteAt(PASTE_HERE, low, k + s[0].length);
  return !!m && !!m[5] && pasteBook(m[1] || '', m[2], +m[3], +m[5])[0] >= 0;
}
/* la versión, si viene junto a la cita: [cuál, cuántas letras ocupa] */
function pasteVer(s) {
  for (const re of PASTE_VERS) { const m = re.exec(s), v = m && m[1].replace(/\s+/g, ''); if (m && PASTE_VER.test(v)) return [v.toUpperCase(), m[0].length]; }
  return ['', 0];
}
/* las citas de un renglón: [{ b: pasajes, q: como se escribió, cv: versión, i: dónde empieza, e: dónde acaba }];
   ini: el renglón puede empezar con el número de una lista («1. Juan 3:16» es Juan 3:16) */
function pasteFind(part, ini) {
  const cs = [], low = pasteLow(part).replace(/\b(?:https?:\/\/|www\.)\S+/g, (u) => ' '.repeat(u.length));
  let at = 0, prev = 0, m;
  while ((m = pasteAt(PASTE_CITE, low, at))) {
    const all = m.index + m[0].length, num = m[1] || '';
    at = all - m.slice(3).join('').length;                     /* el capítulo; si no es una cita, se sigue buscando desde ahí («Día 1: 1 Juan 4:19») */
    const p1 = at + m[3].length, solo = !m[5] || (/^\s*\.\s/.test(m[4]) && !!(pasteNext(low, p1 + m[4].length) || pasteAt(PASTE_WHEN, low, all)));   /* solo: sin versículo; en «Salmo 23. 1 Juan 4:19», el 1 no lo es */
    const end = solo ? p1 : all, c = solo ? 1 : +m[3], v = +(solo ? m[3] : m[5]);
    const list = (ini && !m.index && /^(?:\d|i+)\.\s*$/.test(num)) || PASTE_LIST.test(low.slice(Math.max(0, m.index - 12), m.index));
    const [b, extra] = pasteBook(num, m[2], c, v, list);
    if (b < 0) continue;
    if (solo) {                                                /* solo es una cita si el libro es de un capítulo */
      const r = low.slice(end, end + 24), more = /^\s*(?:[-‐‑‒–—―−,;]|al?\b|y\b)\s*\d/.test(r);
      if (BOOKS[b][4] !== 1 || /^(?:\s*:\s*|\.)\d/.test(r) || pasteNext(low, at) || pasteAt(PASTE_WHEN, low, end)) continue;
      if (!more && (v === 1 || (!num && /^\s*\p{Ll}/u.test(part.slice(end, end + 24)) && !pasteVer(part.slice(end))[1]))) continue;   /* «Judas 1» es el capítulo; «Judas 3 veces» no es cita */
    } else if (pasteAt(PASTE_AMPM, low, end) || (m[2] === 'am' && /\d\s*$/.test(low.slice(prev, m.index)))) continue;   /* «Jue 6:30 pm»; «8:00 am 9:15» no es Amós */
    const T = [[c, v, c, v]];                                  /* tramos: capítulo y versículo donde empieza y donde acaba */
    let e = end, x;
    while ((x = pasteAt(PASTE_MORE, low, e))) {
      const u = T[T.length - 1], n = +x[2], w = x[3] ? +x[3] : 0, fin = e + x[0].length;
      const has = (d) => pasteHas(b, w ? n : u[2], (w || n) - d || 1), far = !has(0), out = far && !has(3);   /* far: ese versículo no existe; hasta 3 de más («3 Juan 5-15»), se recorta al último */
      if (!n || (x[3] && !w) || pasteAt(PASTE_WHEN, low, fin) || (!w && (pasteNext(low, e + x[1].length) || (n <= u[3] && pasteItem(low, fin))))) break;
      if (/[,;y]/.test(x[1])) {                                /* otro versículo («, 18») o de otro capítulo («; 6:9») */
        if (far) break;
        T.push(w ? [n, w, n, w] : [u[2], n, u[2], n]);
      } else if (w) {                                          /* hasta otro capítulo: «-4:2» */
        if (out || n < u[2]) break;
        u[2] = n; u[3] = w;
      } else {                                                 /* hasta otro versículo: «-17», «al 10» */
        if (/a/.test(x[1]) ? out || n <= u[3] : out && /\s/.test(x[1])) break;
        u[3] = n;
      }
      e = fin;
    }
    const r = pasteCite(BOOKS[b][0] + ' ' + T.map(([c1, v1, c2, v2]) => c1 + ':' + v1 + (c2 > c1 ? '-' + c2 + ':' + v2 : v2 !== v1 ? '-' + v2 : '')).join('; '));
    if (!r) continue;
    const [cv, len] = pasteVer(part.slice(e)), i = m.index + extra;
    cs.push({ b: r, q: part.slice(i, e), cv, i, e: e + len });
    prev = at = e + len;
  }
  return cs;
}
/* una cita ya con su forma completa → los pasajes ([{ v0, v1, label }]); los versículos seguidos («16 y 17») son uno solo */
function pasteCite(q) {
  const r = parsePassages(q);
  if (r.errors.length || !r.blocks.length) return null;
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
