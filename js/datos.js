'use strict';
const $ = (id) => document.getElementById(id);
const NF = new Intl.NumberFormat('es-MX');
const fmt = (n) => NF.format(n);
const plural = (n, one, many) => fmt(n) + ' ' + (n === 1 ? one : many);
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };

/* nombre, abreviatura, nombre en inglés (para enlaces), grupo, capítulos */
const BOOKS = [
['Génesis','Gn','Genesis',0,50],['Éxodo','Éx','Exodus',0,40],['Levítico','Lv','Leviticus',0,27],['Números','Nm','Numbers',0,36],['Deuteronomio','Dt','Deuteronomy',0,34],
['Josué','Jos','Joshua',1,24],['Jueces','Jue','Judges',1,21],['Rut','Rt','Ruth',1,4],['1 Samuel','1 S','1 Samuel',1,31],['2 Samuel','2 S','2 Samuel',1,24],['1 Reyes','1 R','1 Kings',1,22],['2 Reyes','2 R','2 Kings',1,25],['1 Crónicas','1 Cr','1 Chronicles',1,29],['2 Crónicas','2 Cr','2 Chronicles',1,36],['Esdras','Esd','Ezra',1,10],['Nehemías','Neh','Nehemiah',1,13],['Ester','Est','Esther',1,10],
['Job','Job','Job',2,42],['Salmos','Sal','Psalms',2,150],['Proverbios','Pr','Proverbs',2,31],['Eclesiastés','Ec','Ecclesiastes',2,12],['Cantares','Cnt','Song of Solomon',2,8],
['Isaías','Is','Isaiah',3,66],['Jeremías','Jer','Jeremiah',3,52],['Lamentaciones','Lm','Lamentations',3,5],['Ezequiel','Ez','Ezekiel',3,48],['Daniel','Dn','Daniel',3,12],['Oseas','Os','Hosea',3,14],['Joel','Jl','Joel',3,3],['Amós','Am','Amos',3,9],['Abdías','Abd','Obadiah',3,1],['Jonás','Jon','Jonah',3,4],['Miqueas','Miq','Micah',3,7],['Nahúm','Nah','Nahum',3,3],['Habacuc','Hab','Habakkuk',3,3],['Sofonías','Sof','Zephaniah',3,3],['Hageo','Hag','Haggai',3,2],['Zacarías','Zac','Zechariah',3,14],['Malaquías','Mal','Malachi',3,4],
['Mateo','Mt','Matthew',4,28],['Marcos','Mr','Mark',4,16],['Lucas','Lc','Luke',4,24],['Juan','Jn','John',4,21],['Hechos','Hch','Acts',4,28],
['Romanos','Ro','Romans',5,16],['1 Corintios','1 Co','1 Corinthians',5,16],['2 Corintios','2 Co','2 Corinthians',5,13],['Gálatas','Gá','Galatians',5,6],['Efesios','Ef','Ephesians',5,6],['Filipenses','Fil','Philippians',5,4],['Colosenses','Col','Colossians',5,4],['1 Tesalonicenses','1 Ts','1 Thessalonians',5,5],['2 Tesalonicenses','2 Ts','2 Thessalonians',5,3],['1 Timoteo','1 Ti','1 Timothy',5,6],['2 Timoteo','2 Ti','2 Timothy',5,4],['Tito','Tit','Titus',5,3],['Filemón','Flm','Philemon',5,1],['Hebreos','He','Hebrews',5,13],['Santiago','Stg','James',5,5],['1 Pedro','1 P','1 Peter',5,5],['2 Pedro','2 P','2 Peter',5,3],['1 Juan','1 Jn','1 John',5,5],['2 Juan','2 Jn','2 John',5,1],['3 Juan','3 Jn','3 John',5,1],['Judas','Jud','Jude',5,1],
['Apocalipsis','Ap','Revelation',6,22]
];
const NB = BOOKS.length, NCH = 1189, NT_FIRST = 39;
const GROUPS = ['Pentateuco','Históricos','Poéticos','Profetas','Evangelios y Hechos','Cartas','Apocalipsis'];
const TYPES = [
  { id: 0, name: 'AT ↔ NT', title: 'Entre el Antiguo y el Nuevo Testamento' },
  { id: 1, name: 'Dentro del AT', title: 'Entre capítulos del Antiguo Testamento' },
  { id: 2, name: 'Dentro del NT', title: 'Entre capítulos del Nuevo Testamento' }
];
const STEPS = [1, 2, 3, 4, 5, 6, 8, 10, 15, 20, 30, 50, 100];
const BIN_LO = [1, 3, 5, 8, 13, 21, 35, 61];
const BIN_LABELS = ['1–2', '3–4', '5–7', '8–12', '13–20', '21–34', '35–60', '61+'];
const binOf = (v) => { let k = 7; while (k > 0 && v < BIN_LO[k]) k--; return k; };
const RAMP = ['#cce3fd', '#9dc8f7', '#6aabf1', '#338ced', '#2370cd', '#1757ac', '#0f4a96', '#0e3d7e']; /* azul, pasos 100-700 */
const DEFAULTS = { minIdx: 2, mode: 'tipo', view: 'pasajes' };
const LIMIT = 10, TXT_MAX = 6, PRESS_MS = 500;   /* 20 referencias por versículo antes de «Ver las N»; en la vista compacta, hasta 6 versículos se ven con textos; medio segundo = mantener pulsado */
/* Filtro «Libros»: el libro del otro extremo de la conexión, por testamento, sección o libro */
const BGROUPS = [
  { id: 'at', name: 'Antiguo Testamento', en: 'el Antiguo Testamento', a: 0, z: 38 },
  { id: 'nt', name: 'Nuevo Testamento', en: 'el Nuevo Testamento', a: 39, z: 65 },
  { id: 'pent', name: 'Pentateuco', en: 'el Pentateuco', a: 0, z: 4 },
  { id: 'hist', name: 'Históricos', en: 'los libros históricos', a: 5, z: 16 },
  { id: 'poet', name: 'Poéticos', en: 'los libros poéticos', a: 17, z: 21 },
  { id: 'pmay', name: 'Profetas mayores', en: 'los profetas mayores', a: 22, z: 26 },
  { id: 'pmen', name: 'Profetas menores', en: 'los profetas menores', a: 27, z: 38 },
  { id: 'evan', name: 'Evangelios', en: 'los Evangelios', a: 39, z: 42 },
  { id: 'pablo', name: 'Cartas de Pablo', en: 'las cartas de Pablo', a: 44, z: 56 },
  { id: 'gen', name: 'Cartas generales', en: 'las cartas generales', a: 57, z: 64 },
  { id: 'apoc', name: 'Apocalipsis', en: 'Apocalipsis', a: 65, z: 65 }
];

/* ---------- datos ---------- */
let TOTAL = 0, NT_CH = 0, nrefs = 0;
let qN = 0, qf = null, qt = null, qv = null, qr = null, capState = 'idle';   /* referencias dentro de un mismo capítulo: solo «Pasajes» y «Capítulo» */
let chapVerses, chapStart, chapBook, chapNum, bookFirst, verseChap;
let rf, rt, rv, rr, cf, ct;
let tk = new Uint8Array(0), qk = new Uint8Array(0), tipState = 'idle';   /* clase de cada conexión: 0 temática, 1 eco verbal, 2 paralelo, 3 cita */
let ready = false;

/* Cuántos versículos tiene cada capítulo (1189 bytes, en base64): con esto se arma lo demás al abrir, sin esperar a las
   conexiones (unos 3 MB que solo usa Estudio) */
const CHV = 'HxkYGiAWGBYdICAUEhgVEBshJhIiGBRDIiMuFiMrNyAUHx0rJB4XFzkmIiIcIh8WIRoWGRYfFx4ZICMdCjMWHxskEBsZGiQfIRIoJRUrLiYSIxcjIyYdHysmERARIxMeJiQYFC8IOzkhIhAeJRsYISwXNy4iNiIzMR8bWRoXJCMQIS0pMg0gFh0jKR4ZEkEXHygQNio4HSINLiUdMSEZGhQdFiAgEh0XFhQWFRQXHhkWExMaRB0UHjQdDBIYERgPGxojGysXGCEPPwoSHDMJLSIQISQXHxgfKBkjORIoDxkUFB8NHx4wGRYXEhYcJBUWDBURFhsbDxkXNCMXOh4YKg8XHRYsGQwZCx8NGyAnDBkXHRINExsfJyElFx0hKxoWMycZNS4cIhImM0IcHSshIh8iIhguFSsdNRIZGywbIRQdJSQVFRkdJhQpJSUVGhQlFB42NxgrGlEoKCwOLygOER0rGxETCB4TIB8fICIVHhESERYOKhYSHxMXEBYPEw4TIgslFAwVGxwXCRskGxUhGSEbFwtGDRgRFhwkDywLFCAXExNJEiYnJC8fFhcPEQ4OChEgAxYNGhUbHhUWIxYUGRwWIxYQFR0dIh4RGQYOFxwZHygWISUQIRgpHhgiEQYMCAgMChEJFBIHCAYHBQsPMg4JDR8GChYMDgkLDBgLFhYcDCgWDRENCwUaEQsJDhQXEwkGBxcNCwsRDAgMCwoNFAcjJAUYFBwXCgwUSA0TEAgSDA0RBxI0ERAPBRcLDQwJCQUIHBYjLTArDR8HCgoJCBITAh2wBwgJBAgFBgUGCAgDEgMDFRoJCBgNCgcMDxUKFA4JBiEWIxsXIxskEiAfHBkjISEcGB0eHx0jIhwcGxwbIR8SGhYQFAwdERIUCg4REQsQEA0NDh8WGgYeDRkWFSIQBhYgCQ4OBxkGERkSFwwVDR0YIQkUGBEKFiYWCB8dGRwcGQ0PFhoLFw8MEQ0MFQ4VFgsMEwwZGBMlGR8fHiIWGhkXERsWFRUbFw8SDh4oCiYYFhEgGCgsGhYTIBUcEhASFg0eBRwHLycuQCIWFkIWFhwKGxERDhsSCxYZHBcXCD8YIA4xIB8xGxEVJBoVGhIgIR8PJhwXHTEaFBsfGRgXIxUxHiUfHBwbGxUtDQsXBRMPCxAOEQ8MDhAJFCAVDxAPDRsOEQ4PFREKCgsQDQwNDxAUDw0TERQTEg8UDxcVDQoOCw8OFxEMEQ4JFQ4REgYZFxEZMCIdIiYqHjI6JCccGyMeIi4uJzMuS0IULRwjKSs4JSYyNCEsJUgvFFA0JiwnMTI4Pio2OyMjIB8lKzAvJkc4NTMZJDYvRzU7KSo5MiYfGyEaKCofGRovGiUqDzwoKzAeGTQcKSgiHCkmKB4jGxsgLB8gHR8ZFRcZJyEVJBUOFyEbHxAXFQ0UKA0bISIfDSg6GBgREhIVEhAYDxIhFQ4YFR0fGhIXFhUgIRgeHhUXHRcZEgoUDRIcDBESFA8QEBkVEhoRFhAPDxkOEhMQDhQcDRwnKB0ZGxoSERQZGRYTDhUWEgodGBUVDQ4ZFB0WCw4REQ0VCxMREhQIFRIYFQ8bFQ==';
function buildStructure() {
  const bin = atob(CHV);
  if (bin.length !== NCH) throw new Error('Capítulos inconsistentes');
  chapVerses = new Uint8Array(NCH);
  for (let c = 0; c < NCH; c++) chapVerses[c] = bin.charCodeAt(c);
  chapStart = new Uint32Array(NCH + 1);
  for (let c = 0; c < NCH; c++) chapStart[c + 1] = chapStart[c] + chapVerses[c];
  TOTAL = chapStart[NCH];
  verseChap = new Uint16Array(TOTAL);
  for (let c = 0; c < NCH; c++) verseChap.fill(c, chapStart[c], chapStart[c + 1]);
  chapBook = new Uint8Array(NCH); chapNum = new Uint8Array(NCH); bookFirst = new Uint16Array(NB + 1);
  let c = 0;
  for (let b = 0; b < NB; b++) {
    bookFirst[b] = c;
    for (let k = 1; k <= BOOKS[b][4]; k++) { chapBook[c] = b; chapNum[c] = k; c++; }
  }
  bookFirst[NB] = c;
  if (c !== NCH) throw new Error('Capítulos inconsistentes');
  NT_CH = bookFirst[NT_FIRST];
}
/* Las conexiones (data/refs.b64.txt; las de un mismo capítulo y la clase de cada una, en archivos aparte) se bajan cuando
   hacen falta: al estudiar un pasaje o al abrir la hoja de un versículo; y, sin ahorro de datos, en segundo plano después
   del texto. refsState: 'idle', 'loading', 'ready' o 'error' (se reintenta al volver a pedirlas). */
let refsState = 'idle', refsP = null;
const RF_HI = { priority: 'high' }, RF_LO = { priority: 'low' };   /* lo que se espera, primero; lo de segundo plano, después */
function loadRefs(hi) {
  if (!refsP) {
    refsState = 'loading';
    const o = hi ? RF_HI : RF_LO, get = (u) => fetch(u, o).then((r) => (r.ok ? r.text() : null)).catch(() => null);
    const capText = get('data/refs-cap.b64.txt'), tipText = get('data/refs-clase.b64.txt');
    refsP = fetch('data/refs.b64.txt', o)
      .then((r) => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.text(); })
      .then(async (t) => {
        parseRefs(t);
        parseSameChapter(await capText);
        parseClase(await tipText);
        refsState = 'ready';
        if (ready) renderLegend();                      /* el filtro por clase (cita, paralelo, eco) ya se puede usar */
      })
      .catch((e) => { refsState = 'error'; refsP = null; throw e; });
  }
  return refsP;
}
function parseRefs(text) {
  const bin = atob(text.trim());                        /* binario compacto en base64 */
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  const buf = bytes.buffer;
  const dv = new DataView(buf);
  if (dv.getUint32(0, true) !== 0x46455258) throw new Error('Formato inesperado');
  const n = dv.getUint32(8, true);
  for (let c = 0; c < NCH; c++) if (bytes[12 + c] !== chapVerses[c]) throw new Error('Capítulos inconsistentes');
  let off = 12 + NCH; off += (4 - off % 4) % 4;
  rf = new Uint16Array(buf, off, n); off += 2 * n;
  rt = new Uint16Array(buf, off, n); off += 2 * n;
  rv = new Uint16Array(buf, off, n); off += 2 * n;
  rr = new Uint8Array(buf, off, n);
  cf = new Uint16Array(n); ct = new Uint16Array(n); tk = new Uint8Array(n);
  for (let i = 0; i < n; i++) { cf[i] = verseChap[rf[i]]; ct[i] = verseChap[rt[i]]; }
  nrefs = n;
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
    qf = f; qt = t; qv = v; qr = r; qN = n; qk = new Uint8Array(n); capState = 'ready';
  } catch (_) { qN = 0; capState = 'error'; }
}

/* Clase de cada conexión (archivo aparte y pequeño: 2 bits por conexión, primero las de capítulos distintos y luego las del
   mismo capítulo, en el orden de refs y refs-cap). Si no llega, la lista funciona sin etiquetas y lo avisa. */
function parseClase(text) {
  try {
    if (text == null) throw new Error('sin datos');
    const bin = atob(text.trim()), n = bin.length, bytes = new Uint8Array(n);
    for (let i = 0; i < n; i++) bytes[i] = bin.charCodeAt(i);
    const dv = new DataView(bytes.buffer);
    if (n < 16 || dv.getUint32(0, true) !== 0x534c4358 || dv.getUint16(4, true) !== 1) throw new Error('formato');   /* "XCLS" v1 */
    const n1 = dv.getUint32(8, true), n2 = dv.getUint32(12, true);
    if (n1 !== nrefs || n !== 16 + Math.ceil((n1 + n2) / 4) || (capState === 'ready' && n2 !== qN)) throw new Error('tamaño');
    const get = (j) => (bytes[16 + (j >> 2)] >> (2 * (j & 3))) & 3;
    for (let i = 0; i < n1; i++) tk[i] = get(i);
    if (capState === 'ready') for (let i = 0; i < n2; i++) qk[i] = get(n1 + i);
    tipState = 'ready';
  } catch (_) { tk.fill(0); qk.fill(0); tipState = 'error'; }
}

const typeOf = (a, b) => { const ta = a < NT_CH ? 0 : 1, tb = b < NT_CH ? 0 : 1; return ta !== tb ? 0 : (ta === 0 ? 1 : 2); };

/* ---------- estado ---------- */
const state = { sel: -1, hover: -1, minIdx: DEFAULTS.minIdx, types: [true, true, true], kinds: [true, true, true, true], mode: DEFAULTS.mode, view: DEFAULTS.view };
const minVotes = () => STEPS[state.minIdx];

/* ---------- utilidades de pasajes ---------- */
const chapLabel = (c) => BOOKS[chapBook[c]][0] + ' ' + chapNum[c];
const verseNo = (v) => v - chapStart[verseChap[v]] + 1;
function refText(v, extra) {
  const c = verseChap[v]; let s = chapLabel(c) + ':' + verseNo(v);
  if (extra > 0) {
    const e = Math.min(TOTAL - 1, v + extra), c2 = verseChap[e];
    s += c2 === c ? '-' + verseNo(e) : '-' + chapNum[c2] + ':' + verseNo(e);
  }
  return s;
}
function bgUrl(c, v, extra) {
  const b = chapBook[c]; let q = BOOKS[b][2] + ' ' + chapNum[c];
  if (v != null) {
    q += ':' + verseNo(v);
    if (extra > 0) {
      const e = Math.min(TOTAL - 1, v + extra), c2 = verseChap[e];
      q += c2 === c ? '-' + verseNo(e) : '-' + chapNum[c2] + ':' + verseNo(e);
    }
  }
  return 'https://www.biblegateway.com/passage/?search=' + encodeURIComponent(q) + '&version=RVR1960';
}
const strip = (s) => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9 ]/g, ' ').replace(/\s+/g, ' ').trim();
const bookKeys = BOOKS.map((b, i) => ({ i, name: strip(b[0]).replace(/ /g, ''), abbr: strip(b[1]).replace(/ /g, '') }));
function findBook(q) {
  let h = bookKeys.find((k) => k.abbr === q || k.name === q);
  if (!h) h = bookKeys.find((k) => k.name.startsWith(q));
  if (!h) h = bookKeys.find((k) => k.abbr.startsWith(q));
  return h ? h.i : -1;
}
const slug = (c) => strip(BOOKS[chapBook[c]][0]).replace(/ /g, '-') + '-' + chapNum[c];

/* ---------- consulta de pasajes: «Juan 1:1-5, Hechos 5:14 y Ap. 21:10» ----------
   Cada trozo (separado por coma, punto y coma, «y» o «e») puede traer libro o heredar el anterior:
   «Juan 3:16-18, 36» = Juan 3:16-18 y Juan 3:36; «Mt 5:3-12; 6:9-13» = dos pasajes de Mateo; «Judas 3» = Judas 1:3. */
const PAS_MAX = 300;
const BOOK_ALIAS = { mc: 'Marcos', mrc: 'Marcos', flp: 'Filipenses', jc: 'Jueces', sl: 'Salmos', jr: 'Jeremías', jb: 'Job', rm: 'Romanos', gl: 'Gálatas', hb: 'Hebreos', stgo: 'Santiago' };
const PAS_SPLIT = /\s*(?:[;,]|\by\b|\be\b)\s*/i;
const SEG_RE = /^(?:((?:[1-3]\s*(?:ra|era|a|o|ro|er)?|i{1,3}\s)\s*[a-z]+|[a-z]+)\s*)?(.*)$/;
const NUM_RE = /^(\d{1,3})(?::(\d{1,3}))?(?:-(\d{1,3})(?::(\d{1,3}))?)?$/;
function normQuery(t) {
  return t.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '')
    .replace(/cantar de los cantares/g, 'cantares').replace(/\b(?:san|s)\.?\s+(juan|mateo|marcos|lucas)\b/g, '$1')
    .replace(/[–—−]/g, '-').replace(/(\d)\s*\.\s*(\d)/g, '$1:$2')
    .replace(/[^a-z0-9:\-\s]/g, ' ').replace(/\s+/g, ' ').trim();
}
function resolveBook(t) {
  if (BOOK_ALIAS[t]) return BOOKS.findIndex((b) => b[0] === BOOK_ALIAS[t]);
  if (t.replace(/^\d/, '').length < 2 && !bookKeys.some((k) => k.abbr === t)) return -1;
  return findBook(t);
}
/* junta los pasajes que se tocan o se enciman («Mateo 2:5; 2:6-8; 2:9» = «Mateo 2:5-9», también entre capítulos);
   cada grupo queda en el lugar del primero que se escribió */
function pasMerge(blocks) {
  const out = [];
  for (const b of blocks) {
    let m = { v0: b.v0, v1: b.v1 }, at = -1;
    const bk = chapBook[verseChap[b.v0]];                 /* (de un libro al siguiente no se juntan: Malaquías 4:6 y Mateo 1:1) */
    for (let i = 0; i < out.length; i++) {
      const k = out[i];
      if (chapBook[verseChap[k.v0]] === bk && m.v0 <= k.v1 + 1 && m.v1 >= k.v0 - 1) { m = { v0: Math.min(k.v0, m.v0), v1: Math.max(k.v1, m.v1) }; if (at < 0) at = i; out[i] = null; }
    }
    if (at < 0) out.push(m); else out[at] = m;
    for (let i = out.length - 1; i >= 0; i--) if (!out[i]) out.splice(i, 1);
  }
  return out.map((m) => {
    const src = blocks.find((b) => b.v0 === m.v0 && b.v1 === m.v1);
    if (src) return src;
    const c1 = verseChap[m.v0], c2 = verseChap[m.v1], b = chapBook[c1], name = BOOKS[b][0];
    const whole = m.v0 === chapStart[c1] && m.v1 === chapStart[c2] + chapVerses[c2] - 1 && chapBook[c2] === b;
    const label = !whole ? refText(m.v0, m.v1 - m.v0) : BOOKS[b][4] === 1 ? name : c1 === c2 ? chapLabel(c1) : name + ' ' + chapNum[c1] + '-' + chapNum[c2];
    return { v0: m.v0, v1: m.v1, label, whole };
  });
}
function parsePassages(text, merge) {
  const out = { blocks: [], errors: [], notes: [] };
  let ctx = null;
  for (const raw of String(text || '').split(PAS_SPLIT)) {
    const seg = raw.trim(), q = normQuery(seg);
    if (!q) continue;
    const m = SEG_RE.exec(q);
    let b = -1;
    if (m[1]) {
      const t = m[1].replace(/^(i{1,3})\s+/, (_, r) => String(r.length)).replace(/^([1-3])\s*(?:ra|era|a|o|ro|er)?\s*/, '$1').replace(/\s+/g, '');
      b = resolveBook(t);
      if (b < 0) { out.errors.push('No reconozco el libro en «' + seg + '».'); ctx = null; continue; }
    } else if (!ctx) { out.errors.push('Falta el libro en «' + seg + '».'); continue; }
    else b = ctx.b;
    /* dos números separados por espacio = capítulo y versículo («Juan 3 16» = Juan 3:16); «3 - 4» sigue siendo un rango de capítulos */
    const spec = (m[2] || '').trim().replace(/^(\d{1,3})\s+(\d{1,3})/, '$1:$2').replace(/\s+/g, ''), nCh = BOOKS[b][4], name = BOOKS[b][0];
    let c1, c2, v1 = 0, v2 = 0, verse = false;
    if (!spec) {
      if (nCh !== 1) { out.errors.push('Falta el capítulo en «' + seg + '» (por ejemplo, «' + name + ' 1»).'); continue; }
      c1 = c2 = 1;                                                     /* Abdías, Filemón, 2 y 3 Juan, Judas */
    } else {
      const k = NUM_RE.exec(spec);
      if (!k) { out.errors.push('No entendí «' + seg + '».'); continue; }
      const n1 = +k[1], n3 = k[3] ? +k[3] : 0;
      if (k[2]) { c1 = n1; v1 = +k[2]; verse = true; if (k[4]) { c2 = n3; v2 = +k[4]; } else if (k[3]) { c2 = c1; v2 = n3; } else { c2 = c1; v2 = v1; } }
      else if (k[4]) { c1 = n1; v1 = 1; c2 = n3; v2 = +k[4]; verse = true; }
      else if (!m[1] && ctx && ctx.verse) { c1 = c2 = ctx.c; v1 = n1; v2 = k[3] ? n3 : n1; verse = true; }   /* «…3:16, 18» */
      else if (nCh === 1) { c1 = c2 = 1; v1 = n1; v2 = k[3] ? n3 : n1; verse = true; }                   /* «Judas 3» */
      else { c1 = n1; c2 = k[3] ? n3 : n1; }                                                              /* capítulos */
    }
    if (c2 < c1 || (c2 === c1 && v2 < v1)) { [c1, c2] = [c2, c1]; [v1, v2] = [v2, v1]; }
    if (c1 < 1 || c1 > nCh) { out.errors.push('«' + seg + '» no existe: ' + name + ' tiene ' + plural(nCh, 'capítulo', 'capítulos') + '.'); continue; }
    if (c2 > nCh) { out.notes.push(name + ' tiene ' + plural(nCh, 'capítulo', 'capítulos') + '; se tomó hasta el ' + nCh + '.'); c2 = nCh; if (verse) v2 = chapVerses[bookFirst[b] + nCh - 1]; }
    const h1 = bookFirst[b] + c1 - 1, h2 = bookFirst[b] + c2 - 1;
    let a, z;
    if (verse) {
      if (v1 < 1 || v1 > chapVerses[h1]) { out.errors.push('«' + seg + '» no existe: ' + chapLabel(h1) + ' tiene ' + plural(chapVerses[h1], 'versículo', 'versículos') + '.'); continue; }
      if (v2 > chapVerses[h2]) { out.notes.push(chapLabel(h2) + ' tiene ' + plural(chapVerses[h2], 'versículo', 'versículos') + '; se tomó hasta el ' + chapVerses[h2] + '.'); v2 = chapVerses[h2]; }
      a = chapStart[h1] + v1 - 1; z = chapStart[h2] + v2 - 1;
    } else { a = chapStart[h1]; z = chapStart[h2] + chapVerses[h2] - 1; }
    const label = verse ? refText(a, z - a) : nCh === 1 ? name : c1 === c2 ? chapLabel(h1) : name + ' ' + c1 + '-' + c2;
    if (!out.blocks.some((x) => x.v0 === a && x.v1 === z)) out.blocks.push({ v0: a, v1: z, label, whole: !verse });
    ctx = { b, c: c2, verse };
  }
  if (merge) out.blocks = pasMerge(out.blocks);
  let total = 0; const kept = [];
  for (const blk of out.blocks) {
    const n = blk.v1 - blk.v0 + 1;
    if (total + n > PAS_MAX) {
      const left = PAS_MAX - total;
      if (left > 0) kept.push({ v0: blk.v0, v1: blk.v0 + left - 1, label: refText(blk.v0, left - 1), whole: false });
      out.notes.push('La consulta es muy larga: se analizan los primeros ' + PAS_MAX + ' versículos.');
      break;
    }
    kept.push(blk); total += n;
  }
  out.blocks = kept;
  return out;
}
const pasLabel = (blocks) => blocks.map((b) => b.label).join('; ');
/* enlace: #juan-1:1-5,hechos-5:14 o #isaias-53 (también se entienden #pasajes/… y #isaias-53/lista de enlaces anteriores) */
function pasHash(blocks) {
  return blocks.map((b) => {
    const name = BOOKS[chapBook[verseChap[b.v0]]][0], spec = b.label.length > name.length ? b.label.slice(name.length + 1) : '';
    return strip(name).replace(/ /g, '-') + (spec ? '-' + spec : '');
  }).join(',');
}
function pasHashText() {
  let t = (location.hash || '').replace(/^#/, '');
  if (!t || t === 'fuentes' || /^((estudio|memorizar|e|m)=|agregar-)/.test(t)) return null;   /* #estudio=…, #memorizar=… y #agregar-… los abre su propio código */
  try { t = decodeURIComponent(t); } catch (_) { /* se usa tal cual */ }
  if (/^buscar=/.test(t)) { const q = t.slice(7).trim(); return q ? '«' + q + '»' : null; }   /* búsqueda de palabras */
  if (/^palabra=/.test(t)) return wordQuery(t.slice(8));                                    /* concordancia: #palabra=H1121 */
  t = t.replace(/^pasajes\/?/, '').replace(/\/[a-z]+$/, '');
  if (!t) return null;
  return t.split(',').map((p) => { const k = /^([a-z0-9-]+?)(?:-(\d[\d:-]*))?$/.exec(p.trim()); return k ? k[1].replace(/-/g, ' ') + (k[2] ? ' ' + k[2] : '') : p.trim(); }).filter(Boolean).join('; ');
}

